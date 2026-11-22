"""
CSST106 · Laboratory Exercise No. 6 — YOLOv11 Object Detection

Standalone activity source for VisionLab (offline / not wired to web yet).
Follows the lab guide parts:
  1) Pretrained YOLOv11n inference on sample images
  2) Custom YOLO-format dataset layout + data.yaml
  3) Short fine-tune on the mini dataset
  4) Validate + run inference with best.pt

Webcam real-time mode (optional):

    python sourcecode/lab06_yolov8/lab06_yolov8.py --webcam

Default offline run:

    python sourcecode/lab06_yolov8/lab06_yolov8.py
"""

from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path

import cv2
import numpy as np
import requests
from ultralytics import YOLO

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
DATASET_DIR = LAB_DIR / "dataset"
WEIGHTS_DIR = LAB_DIR / "weights"
RUNS_DIR = LAB_DIR / "runs"
SAMPLES_DIR = LAB_DIR / "samples"

# COCO class names used when auto-labeling our mini dataset from pretrained preds
KEEP_CLASSES = {
    0: "person",
    2: "car",
    39: "bottle",
}


def ensure_dirs() -> None:
    for path in (
        OUTPUT_DIR,
        WEIGHTS_DIR,
        SAMPLES_DIR,
        DATASET_DIR / "images" / "train",
        DATASET_DIR / "images" / "val",
        DATASET_DIR / "labels" / "train",
        DATASET_DIR / "labels" / "val",
    ):
        path.mkdir(parents=True, exist_ok=True)


def download_file(url: str, dest: Path) -> Path:
    if dest.is_file() and dest.stat().st_size > 1000:
        return dest
    print(f"Downloading {dest.name} ...")
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    return dest


def get_pretrained_path() -> Path:
    local = WEIGHTS_DIR / "yolo11n.pt"
    if local.is_file():
        return local
    # Ultralytics will download if we pass the name; also cache into weights/
    model = YOLO("yolo11n.pt")
    src = Path(model.ckpt_path) if hasattr(model, "ckpt_path") else Path("yolo11n.pt")
    if src.is_file():
        shutil.copy2(src, local)
    return local if local.is_file() else Path("yolo11n.pt")


def fetch_sample_images() -> list[Path]:
    """Grab a few public sample photos for Part 1 + custom dataset seed."""
    urls = {
        "bus.jpg": "https://ultralytics.com/images/bus.jpg",
        "zidane.jpg": "https://ultralytics.com/images/zidane.jpg",
    }
    paths = []
    for name, url in urls.items():
        paths.append(download_file(url, SAMPLES_DIR / name))

    # Extra synthetic-ish indoor stills via picsum (stable seeds) for bottle/person variety
    for i, seed in enumerate((1011, 1025, 1033, 1043), start=1):
        dest = SAMPLES_DIR / f"scene_{i}.jpg"
        if not dest.is_file():
            try:
                download_file(f"https://picsum.photos/seed/{seed}/640/480.jpg", dest)
            except Exception as exc:  # noqa: BLE001
                print(f"Optional scene image skipped ({exc})")
                continue
        if dest.is_file():
            paths.append(dest)
    return paths


def run_pretrained_inference(model: YOLO, images: list[Path]) -> list[Path]:
    print("\n=== Part 1 · Pretrained YOLOv11n inference ===")
    saved = []
    for img_path in images[:4]:
        t0 = time.time()
        results = model.predict(source=str(img_path), conf=0.25, verbose=False)
        elapsed = time.time() - t0
        r0 = results[0]
        out_path = OUTPUT_DIR / f"01_pretrained_{img_path.stem}.jpg"
        plotted = r0.plot()
        cv2.imwrite(str(out_path), plotted)
        n = 0 if r0.boxes is None else len(r0.boxes)
        print(f"  {img_path.name}: {n} detections in {elapsed:.2f}s -> {out_path.name}")
        saved.append(out_path)
    return saved


def xyxy_to_yolo(x1, y1, x2, y2, w, h) -> tuple[float, float, float, float]:
    bw = max(0.0, x2 - x1)
    bh = max(0.0, y2 - y1)
    cx = x1 + bw / 2.0
    cy = y1 + bh / 2.0
    return cx / w, cy / h, bw / w, bh / h


def build_custom_dataset(model: YOLO, images: list[Path]) -> Path:
    """
    Part 2 — prepare a tiny custom dataset in YOLO layout.
    We auto-label with the pretrained model for person/car/bottle so the folder
    structure matches the lab (LabelImg/Roboflow would produce the same format).
    """
    print("\n=== Part 2 · Custom dataset (YOLO format) ===")
    class_names = ["person", "car", "bottle"]
    name_to_id = {n: i for i, n in enumerate(class_names)}

    # Clear previous labels/images copies (keep folders)
    for split in ("train", "val"):
        for folder in (DATASET_DIR / "images" / split, DATASET_DIR / "labels" / split):
            for old in folder.glob("*"):
                old.unlink()

    usable = []
    for img_path in images:
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        h, w = img.shape[:2]
        results = model.predict(source=str(img_path), conf=0.35, verbose=False)[0]
        lines = []
        if results.boxes is not None:
            for box in results.boxes:
                cls_coco = int(box.cls.item())
                if cls_coco not in KEEP_CLASSES:
                    continue
                local_name = KEEP_CLASSES[cls_coco]
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                cx, cy, bw, bh = xyxy_to_yolo(x1, y1, x2, y2, w, h)
                lines.append(
                    f"{name_to_id[local_name]} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}"
                )
        if not lines:
            continue
        usable.append((img_path, img, "\n".join(lines) + "\n"))

    # Always add a few synthetic labeled frames so the custom set is large enough to train.
    print("  Adding synthetic labeled demo images (person + bottle boxes).")
    rng = np.random.default_rng(7)
    for i in range(10):
        canvas = np.full((480, 640, 3), 40, dtype=np.uint8)
        canvas[:] = (30 + i * 5, 40, 50)
        x1, y1, x2, y2 = 200 + i, 70 + (i % 5), 360 + i, 420
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (180, 160, 140), -1)
        bx1, by1, bx2, by2 = 40 + i * 8, 300, 90 + i * 8, 420
        cv2.rectangle(canvas, (bx1, by1), (bx2, by2), (80, 180, 220), -1)
        noise = rng.normal(0, 8, canvas.shape).astype(np.int16)
        canvas = np.clip(canvas.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        stem = f"synth_{i}"
        img_path = SAMPLES_DIR / f"{stem}.jpg"
        cv2.imwrite(str(img_path), canvas)
        h, w = canvas.shape[:2]
        lines = [
            f"0 {((x1 + x2) / 2) / w:.6f} {((y1 + y2) / 2) / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}",
            f"2 {((bx1 + bx2) / 2) / w:.6f} {((by1 + by2) / 2) / h:.6f} {(bx2 - bx1) / w:.6f} {(by2 - by1) / h:.6f}",
        ]
        usable.append((img_path, canvas, "\n".join(lines) + "\n"))

    # 80/20 split
    split_at = max(1, int(len(usable) * 0.8))
    for idx, (img_path, img, label_text) in enumerate(usable):
        split = "train" if idx < split_at else "val"
        if split == "val" and idx == split_at and split_at == len(usable):
            split = "val"
        dest_img = DATASET_DIR / "images" / split / f"{img_path.stem}.jpg"
        dest_lbl = DATASET_DIR / "labels" / split / f"{img_path.stem}.txt"
        if not dest_img.is_file():
            cv2.imwrite(str(dest_img), img)
        dest_lbl.write_text(label_text, encoding="utf-8")

    # Ensure val is not empty
    train_imgs = list((DATASET_DIR / "images" / "train").glob("*.jpg"))
    val_imgs = list((DATASET_DIR / "images" / "val").glob("*.jpg"))
    if not val_imgs and train_imgs:
        src = train_imgs[0]
        shutil.copy2(src, DATASET_DIR / "images" / "val" / src.name)
        lbl = DATASET_DIR / "labels" / "train" / f"{src.stem}.txt"
        if lbl.is_file():
            shutil.copy2(lbl, DATASET_DIR / "labels" / "val" / f"{src.stem}.txt")

    yaml_path = DATASET_DIR / "data.yaml"
    yaml_path.write_text(
        "\n".join(
            [
                f"path: {DATASET_DIR.as_posix()}",
                "train: images/train",
                "val: images/val",
                f"nc: {len(class_names)}",
                f"names: {class_names}",
                "",
            ]
        ),
        encoding="utf-8",
    )
    n_train = len(list((DATASET_DIR / "images" / "train").glob("*.jpg")))
    n_val = len(list((DATASET_DIR / "images" / "val").glob("*.jpg")))
    print(f"  Dataset ready: train={n_train}, val={n_val}, classes={class_names}")
    print(f"  data.yaml -> {yaml_path}")
    return yaml_path


def train_custom(weights: Path, data_yaml: Path, epochs: int = 15) -> Path:
    print(f"\n=== Part 3 · Train YOLOv11n ({epochs} epochs) ===")
    print("  Note: lab guide suggests 100 epochs; short run here for a complete local demo.")
    model = YOLO(str(weights))
    model.train(
        data=str(data_yaml),
        epochs=epochs,
        imgsz=640,
        project=str(RUNS_DIR / "detect"),
        name="train",
        exist_ok=True,
        verbose=True,
        plots=True,
    )
    best = RUNS_DIR / "detect" / "train" / "weights" / "best.pt"
    last = RUNS_DIR / "detect" / "train" / "weights" / "last.pt"
    chosen = best if best.is_file() else last
    print(f"  Weights: {chosen}")
    return chosen


def evaluate_and_infer(best_weights: Path, data_yaml: Path, sample_images: list[Path]) -> None:
    print("\n=== Part 4 · Validate + inference with trained weights ===")
    model = YOLO(str(best_weights))
    metrics = model.val(data=str(data_yaml), project=str(RUNS_DIR / "detect"), name="val", exist_ok=True)
    summary_lines = [
        f"best_weights={best_weights}",
        f"map50={getattr(metrics.box, 'map50', None)}",
        f"map50_95={getattr(metrics.box, 'map', None)}",
        f"precision={getattr(metrics.box, 'mp', None)}",
        f"recall={getattr(metrics.box, 'mr', None)}",
    ]
    (OUTPUT_DIR / "04_val_metrics.txt").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    print("  " + " | ".join(summary_lines))

    for img_path in sample_images[:3]:
        results = model.predict(source=str(img_path), conf=0.25, verbose=False)
        out_path = OUTPUT_DIR / f"05_custom_{img_path.stem}.jpg"
        cv2.imwrite(str(out_path), results[0].plot())
        print(f"  Custom inference -> {out_path.name}")

    # Copy useful training plots into outputs/ for the Word report
    train_dir = RUNS_DIR / "detect" / "train"
    for name in (
        "results.png",
        "confusion_matrix.png",
        "labels.jpg",
        "train_batch0.jpg",
        "val_batch0_pred.jpg",
    ):
        src = train_dir / name
        if src.is_file():
            dest = OUTPUT_DIR / f"03_train_{name}"
            shutil.copy2(src, dest)
            print(f"  Copied {name}")


def run_webcam(weights: Path) -> None:
    print("\n=== Webcam real-time detection (press Q to quit) ===")
    model = YOLO(str(weights))
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Webcam not available on this machine.")
        return
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        results = model.predict(source=frame, conf=0.35, verbose=False)
        annotated = results[0].plot()
        cv2.imshow("YOLOv11n · Lab 06", annotated)
        if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q"), 27):
            break
    cap.release()
    cv2.destroyAllWindows()


def write_run_summary(epochs: int, best: Path) -> None:
    text = (
        f"model=yolo11n\n"
        f"epochs={epochs}\n"
        f"best_weights={best}\n"
        f"dataset={DATASET_DIR / 'data.yaml'}\n"
        f"note=Lab filename says YOLOv8; guide body uses YOLOv11 — used yolo11n.pt\n"
    )
    (OUTPUT_DIR / "06_run_summary.txt").write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="CSST106 Lab 06 YOLOv11")
    parser.add_argument("--webcam", action="store_true", help="Run real-time webcam detection only")
    parser.add_argument("--epochs", type=int, default=15, help="Training epochs (lab suggests 100)")
    args = parser.parse_args()

    ensure_dirs()
    weights = get_pretrained_path()
    print(f"Pretrained weights: {weights}")

    if args.webcam:
        run_webcam(weights)
        return

    print("=== Lab 06 · YOLOv11 Object Detection ===")
    images = fetch_sample_images()
    model = YOLO(str(weights))
    run_pretrained_inference(model, images)
    data_yaml = build_custom_dataset(model, images)
    best = train_custom(weights, data_yaml, epochs=args.epochs)
    evaluate_and_infer(best, data_yaml, images)
    write_run_summary(args.epochs, best)
    print(f"\nOutputs saved under {OUTPUT_DIR}")
    print("Web UI is NOT wired yet — completed DOCX will be staged under ready/.")


if __name__ == "__main__":
    main()
