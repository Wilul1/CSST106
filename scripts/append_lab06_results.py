"""
Stage Lab 06 completed DOCX under sourcecode/lab06_yolov8/ready/
(does NOT copy into documents/ or wire the web UI).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import win32com.client

ROOT = Path(__file__).resolve().parents[1]
SRC_DOCX = Path(r"c:\Users\Admin\Downloads\CSST106_Lab_Experiment_06_YOLOV8_Object_Detection.docx")
LAB_DIR = ROOT / "sourcecode" / "lab06_yolov8"
OUT = LAB_DIR / "outputs"
READY = LAB_DIR / "ready"
DEST = READY / "CSST106_Lab_Experiment_06_YOLOV8_Object_Detection.docx"


def main() -> None:
    READY.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC_DOCX, DEST)

    metrics = (OUT / "04_val_metrics.txt").read_text(encoding="utf-8") if (OUT / "04_val_metrics.txt").is_file() else ""
    summary = (OUT / "06_run_summary.txt").read_text(encoding="utf-8") if (OUT / "06_run_summary.txt").is_file() else ""

    imgs = []
    for path in sorted(OUT.glob("01_pretrained_*.jpg")):
        imgs.append((f"Figure. Pretrained YOLOv11n detection — {path.stem.replace('01_pretrained_', '')}", path))
    for name, label in (
        ("03_train_train_batch0.jpg", "Figure. Training batch sample"),
        ("03_train_results.png", "Figure. Training results / loss curves"),
        ("03_train_confusion_matrix.png", "Figure. Confusion matrix"),
        ("03_train_val_batch0_pred.jpg", "Figure. Validation batch predictions"),
    ):
        p = OUT / name
        if p.is_file():
            imgs.append((label, p))
    for path in sorted(OUT.glob("05_custom_*.jpg"))[:3]:
        imgs.append((f"Figure. Custom-trained model inference — {path.stem.replace('05_custom_', '')}", path))

    for _, p in imgs:
        assert p.is_file(), p

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = word.Documents.Open(str(DEST.resolve()))
    try:
        if "Completed Laboratory Results (YOLOv11 / Ultralytics)" in doc.Content.Text:
            print("RESULTS_ALREADY_PRESENT")
            return

        end = doc.Content.End - 1
        rng = doc.Range(end, end)
        rng.InsertBreak(7)

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Completed Laboratory Results (YOLOv11 / Ultralytics)\r"
        rng.Font.Bold = True
        rng.Font.Size = 14

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "I finished Lab 6 offline using Ultralytics YOLOv11n (the guide body says YOLOv11 even though "
            "the filename says YOLOv8). Part 1: pretrained inference on sample images with boxes + confidence. "
            "Part 2: I prepared a YOLO-format dataset (images/train|val + labels/train|val + data.yaml) for "
            "person/car/bottle. Part 3: short fine-tune (15 epochs on CPU instead of the full 100, just to "
            "complete the workflow locally). Part 4: validated best.pt and ran inference on new images.\r"
        )
        rng.Font.Bold = False
        rng.Font.Size = 11

        if summary:
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "Run summary:\r" + summary.replace("\n", "\r") + "\r"
            rng.Font.Name = "Consolas"
            rng.Font.Size = 9

        if metrics:
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Font.Name = "Calibri"
            rng.Text = "Validation metrics:\r" + metrics.replace("\n", "\r") + "\r"
            rng.Font.Name = "Consolas"
            rng.Font.Size = 9

        for label, path in imgs:
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Font.Name = "Calibri"
            rng.Text = label + "\r"
            rng.Font.Italic = True
            rng.Font.Size = 10
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.InlineShapes.AddPicture(str(path.resolve()))
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "\r"

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Font.Name = "Calibri"
        rng.Text = "Answers to Questions\r"
        rng.Font.Bold = True
        rng.Font.Size = 13

        q = (
            "What is object detection in computer vision, and how does it differ from image classification? "
            "Explain your answer using a real-world example."
        )
        a = (
            "Object detection finds objects in an image and also tells where they are by drawing bounding boxes "
            "(and usually a class label + confidence). Image classification only answers what the whole image is "
            "about — one label for the entire picture, no locations. "
            "Example: in a street photo, classification might just say “street scene,” but detection can mark each "
            "person, car, and traffic light with its own box. That matters for things like self-driving or CCTV, "
            "where you need both the class and the position."
        )
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Q: " + q + "\r"
        rng.Font.Bold = True
        rng.Font.Size = 11
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "A: " + a + "\r\r"
        rng.Font.Bold = False
        rng.Font.Size = 11

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "Conclusion:\r"
            "This lab showed the full YOLO workflow: pretrained detection, YOLO-format dataset prep, training, "
            "and evaluation. Pretrained YOLOv11n already worked well on common objects. Fine-tuning on my tiny "
            "custom set taught me how data.yaml + train/val folders connect to training. For a real project I would "
            "annotate more images (LabelImg/Roboflow) and train closer to 100 epochs.\r"
        )
        doc.Save()
        print("RESULTS_APPENDED")
    finally:
        doc.Close(False)
        word.Quit()
    print("staged", DEST, "size", DEST.stat().st_size)
    print("NOTE: not copied to documents/ and web module left as placeholder")


if __name__ == "__main__":
    main()
