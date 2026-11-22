"""Re-append Labs 03–04 results if library DOCX was overwritten with the blank guide."""

from __future__ import annotations

from pathlib import Path

import win32com.client

ROOT = Path(__file__).resolve().parents[1]


def append_if_missing(docx: Path, marker: str, build) -> None:
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = word.Documents.Open(str(docx.resolve()))
    try:
        if marker in doc.Content.Text:
            print(f"{docx.name}: ALREADY_PRESENT")
            return
        build(doc)
        doc.Save()
        print(f"{docx.name}: RESULTS_APPENDED size={docx.stat().st_size}")
    finally:
        doc.Close(False)
        word.Quit()


def restore_lab03() -> None:
    docx = ROOT / "documents" / "CSST106_Lab_Experiment_03_Histogram.docx"
    out = ROOT / "sourcecode" / "lab03_histogram" / "outputs"
    imgs = [
        ("Figure 1. Original grayscale (low contrast)", out / "01_original_gray.png"),
        ("Figure 2. equalizeHist", out / "02_equalizeHist.png"),
        ("Figure 3. Contrast stretch", out / "03_contrast_stretch.png"),
        ("Figure 4. CLAHE", out / "04_CLAHE.png"),
        ("Figure 5. Side-by-side comparison", out / "05_comparison_orig_eq_stretch_clahe.png"),
        ("Figure 6. Histograms", out / "06_histograms.png"),
    ]
    answers = [
        (
            "What is histogram equalization?",
            "Histogram equalization is a method that redistributes the brightness values of an image so they cover more of the 0 to 255 range. In simple terms, it spreads out the pixel intensities to make the picture have better contrast.",
        ),
        (
            "Why do we need histogram equalization?",
            "We need it when an image looks too dark, too bright, or just flat, because the details get hard to see. Equalization helps bring out those details so the image is clearer for us and for later computer vision steps.",
        ),
        (
            "How does histogram equalization work?",
            "First it counts how many pixels fall on each intensity (the histogram). Then it builds a cumulative distribution from that and uses it as a mapping to remap each pixel. After remapping, the intensities are more evenly spread out instead of being stuck in a small range.",
        ),
        (
            "How does CLAHE work?",
            "CLAHE divides the image into small tiles and equalizes each tile separately. It also clips histogram peaks so noise does not get over-amplified. After that, the tiles are blended together so the result does not look blocky. That is why local details usually look better than with plain global equalization.",
        ),
        (
            "What is the possible real-world application for histogram equalization?",
            "It is useful in medical imaging like X-rays, low-light or night photos, satellite images, and scanned documents — basically any case where contrast is weak but important details need to show up.",
        ),
    ]

    def build(doc):
        end = doc.Content.End - 1
        rng = doc.Range(end, end)
        rng.InsertBreak(7)
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Completed Laboratory Results (OpenCV)\r"
        rng.Font.Bold = True
        rng.Font.Size = 14
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "I ran the activity using OpenCV on a low-contrast demo image. "
            "I computed the histogram, applied equalizeHist, did a simple contrast stretch, "
            "and also tried CLAHE with clipLimit=2.0 and an 8x8 tile grid.\r"
        )
        rng.Font.Bold = False
        rng.Font.Size = 11
        for label, path in imgs:
            assert path.is_file(), path
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = label + "\r"
            rng.Font.Italic = True
            rng.Font.Size = 10
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.InlineShapes.AddPicture(str(path.resolve()))
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "\r"
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Answers to Questions\r"
        rng.Font.Bold = True
        rng.Font.Size = 13
        for q, a in answers:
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
            "From what I observed, histogram equalization really does improve contrast on dull images. "
            "Global equalizeHist is strong but can raise noise, while CLAHE keeps local detail better. "
            "Contrast stretching also helps when values are bunched together. Overall this lab showed why "
            "checking the histogram matters before and after enhancement.\r"
        )

    append_if_missing(docx, "Completed Laboratory Results (OpenCV)", build)


def restore_lab04() -> None:
    docx = ROOT / "documents" / "CSST106_Lab_Experiment_04_SURF_Feature_Detection.docx"
    out = ROOT / "sourcecode" / "lab04_surf" / "outputs"
    imgs = [
        ("Figure 1. Image A (grayscale)", out / "01_image_a.png"),
        ("Figure 2. Image B (transformed for matching)", out / "02_image_b.png"),
        ("Figure 3. SIFT keypoints (more sensitive)", out / "04_sift_more_keypoints.png"),
        ("Figure 4. SIFT keypoints (stricter)", out / "05_sift_fewer_keypoints.png"),
        ("Figure 5. ORB keypoints", out / "06_orb_keypoints.png"),
        ("Figure 6. Upright-style ORB keypoints", out / "07_upright_style_orb.png"),
        ("Figure 7. ORB feature matching between A and B", out / "08_feature_matching_orb.png"),
    ]
    qa = [
        (
            "What effect does changing the Hessian threshold have on the number of detected keypoints?",
            "If I increase the Hessian threshold, only the stronger blob responses stay, so I get fewer keypoints. If I lower it, weaker points also get accepted, so the count goes up. In my SIFT/ORB fallback I used a similar strictness control and saw the same idea: stricter settings = fewer points.",
        ),
        (
            "What are the descriptors in SURF used for, and why are they important?",
            "Descriptors are like a fingerprint for each keypoint. They are important because matching between images compares those descriptor vectors. Without them, I only know where interesting points are, but I cannot reliably tell which point in image A matches which point in image B.",
        ),
        (
            "How does SURF compare to SIFT and ORB in feature detection and speed?",
            "From what we discussed in class/notes, SURF was made to be faster than SIFT while still being fairly robust. ORB is free and usually the fastest of the three, though sometimes less distinctive. In this activity SURF itself was unavailable, so I compared SIFT and ORB directly and used ORB for the matching demo.",
        ),
    ]

    def build(doc):
        end = doc.Content.End - 1
        rng = doc.Range(end, end)
        rng.InsertBreak(7)
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Completed Laboratory Results (OpenCV)\r"
        rng.Font.Bold = True
        rng.Font.Size = 14
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "I tried to run SURF with cv2.xfeatures2d.SURF_create(), but this OpenCV build "
            "blocks it because SURF is patented (NONFREE). The lab notes already say ORB is "
            "okay as a free alternative, so I continued with SIFT + ORB, compared them on the "
            "same image, tested upright-style detection, and matched features between two images.\r"
        )
        rng.Font.Bold = False
        rng.Font.Size = 11
        for label, path in imgs:
            assert path.is_file(), path
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = label + "\r"
            rng.Font.Italic = True
            rng.Font.Size = 10
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.InlineShapes.AddPicture(str(path.resolve()))
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "\r"
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Answers to Questions\r"
        rng.Font.Bold = True
        rng.Font.Size = 13
        for q, a in qa:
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
            "This lab helped me understand keypoints and descriptors. Even though SURF could not run "
            "in this OpenCV build, I still completed the activity goals using SIFT/ORB: detecting features, "
            "comparing detectors, and matching two images. I also saw that raising the strictness setting "
            "reduces the number of keypoints, which matches the Hessian-threshold idea from SURF.\r"
        )

    append_if_missing(docx, "Completed Laboratory Results (OpenCV)", build)


if __name__ == "__main__":
    restore_lab03()
    restore_lab04()
