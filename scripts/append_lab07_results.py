"""
Stage Lab 07 completed DOCX under sourcecode/lab07_segmentation/ready/
(does NOT copy into documents/ or wire the web UI).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import win32com.client

ROOT = Path(__file__).resolve().parents[1]
SRC_DOCX = Path(r"c:\Users\Admin\Downloads\CSST106_Lab_Experiment_07_Segmetation.docx")
LAB_DIR = ROOT / "sourcecode" / "lab07_segmentation"
OUT = LAB_DIR / "outputs"
READY = LAB_DIR / "ready"
DEST = READY / "CSST106_Lab_Experiment_07_Segmentation.docx"


def main() -> None:
    READY.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC_DOCX, DEST)

    summary = (
        (OUT / "08_run_summary.txt").read_text(encoding="utf-8")
        if (OUT / "08_run_summary.txt").is_file()
        else ""
    )
    classes = (
        (OUT / "07_semantic_classes.txt").read_text(encoding="utf-8")
        if (OUT / "07_semantic_classes.txt").is_file()
        else ""
    )

    imgs = [
        ("Figure 1. Global Otsu thresholding", OUT / "01_thresholding_otsu.png"),
        ("Figure 2. Adaptive vs global threshold under uneven lighting", OUT / "02_thresholding_adaptive.png"),
        ("Figure 3. Region growing from seed points", OUT / "03_region_growing.png"),
        ("Figure 4. Watershed for touching objects", OUT / "04_watershed.png"),
        ("Figure 5. Edge-based segmentation (simple image)", OUT / "05_edge_simple.png"),
        ("Figure 6. Edge-based segmentation (touching objects)", OUT / "05_edge_coins.png"),
        ("Figure 7. Semantic segmentation with DeepLabV3", OUT / "06_semantic_deeplab.png"),
    ]
    for _, p in imgs:
        assert p.is_file(), p

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = word.Documents.Open(str(DEST.resolve()))
    try:
        if "Completed Laboratory Results (OpenCV / DeepLab)" in doc.Content.Text:
            print("RESULTS_ALREADY_PRESENT")
            return

        end = doc.Content.End - 1
        rng = doc.Range(end, end)
        rng.InsertBreak(7)

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Completed Laboratory Results (OpenCV / DeepLab)\r"
        rng.Font.Bold = True
        rng.Font.Size = 14

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "I finished Lab 7 offline. I compared four segmentation styles on sample images: "
            "thresholding (Otsu + adaptive), region-based (region growing + watershed), "
            "edge-based (Canny + contours), and semantic segmentation with a pretrained "
            "DeepLabV3-ResNet50 model from torchvision.\r"
        )
        rng.Font.Bold = False
        rng.Font.Size = 11

        if summary:
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "Run summary:\r" + summary.replace("\n", "\r") + "\r"
            rng.Font.Name = "Consolas"
            rng.Font.Size = 9

        if classes:
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Font.Name = "Calibri"
            rng.Text = "Semantic classes detected:\r" + classes.replace("\n", "\r") + "\r"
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
            "Explain the differences between thresholding, region-based, edge-based, and semantic "
            "segmentation techniques. Provide one advantage and one limitation for each method."
        )
        a = (
            "Thresholding splits pixels by intensity (global like Otsu, or adaptive locally). "
            "Advantage: simple and fast on high-contrast images. Limitation: fails when lighting "
            "varies a lot or objects have similar brightness to the background.\r\r"
            "Region-based methods grow or split areas from seeds / similarity (region growing, watershed). "
            "Advantage: can separate touching objects that share similar intensity. Limitation: seed choice "
            "matters, and watershed can over-segment into too many tiny regions.\r\r"
            "Edge-based methods first find boundaries (e.g. Canny) then use those edges/contours to outline objects. "
            "Advantage: good when object borders are clear. Limitation: sensitive to noise and broken edges, "
            "so contours may not close cleanly.\r\r"
            "Semantic segmentation labels every pixel with a class using a deep model (I used DeepLabV3). "
            "Advantage: understands complex scenes with many object types at once. Limitation: needs more "
            "compute/pretrained models and can still mislabel unusual lighting or rare classes."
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
            "From the experiments, thresholding is enough for simple high-contrast images, but adaptive "
            "thresholding is better under uneven light. Region growing and watershed helped with region "
            "formation and touching objects. Canny/contours were useful when edges were sharp. Semantic "
            "DeepLab gave the richest scene labels, which matches why deep models are used for real-world "
            "scene understanding. Overall, each method has a sweet spot — pick based on image complexity "
            "and whether you need class labels per pixel.\r"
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
