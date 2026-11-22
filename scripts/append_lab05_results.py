"""Append Lab 05 PCA results + student answers into the library DOCX via Word COM."""

from __future__ import annotations

from pathlib import Path

import win32com.client

ROOT = Path(__file__).resolve().parents[1]
DOCX = ROOT / "documents" / "CSST106_Lab_Experiment_05_PCA_in_CV.docx"
OUT = ROOT / "sourcecode" / "lab05_pca" / "outputs"


def main() -> None:
    docx = DOCX.resolve()
    report = (OUT / "04_classification_report.txt").read_text(encoding="utf-8")
    summary = (OUT / "06_run_summary.txt").read_text(encoding="utf-8")
    n90 = next(
        ln.split("=", 1)[1]
        for ln in summary.splitlines()
        if "components_for_90pct" in ln
    )

    imgs = [
        ("Figure 1. Sample faces from LFW (min 70 images/person)", OUT / "00_sample_faces.png"),
        ("Figure 2. First 12 eigenfaces (top variance components)", OUT / "01_eigenfaces_top12.png"),
        ("Figure 3. Last 3 eigenfaces in the 150-component set", OUT / "02_eigenfaces_last3.png"),
        ("Figure 4. Cumulative explained variance (90% threshold)", OUT / "03_cumulative_variance.png"),
        ("Figure 5. Misclassified test faces (true vs predicted)", OUT / "05_misclassified_examples.png"),
    ]
    for _, path in imgs:
        assert path.is_file(), path

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = word.Documents.Open(str(docx))
    try:
        if "Completed Laboratory Results (scikit-learn / PCA)" in doc.Content.Text:
            print("RESULTS_ALREADY_PRESENT")
            return

        end = doc.Content.End - 1
        rng = doc.Range(end, end)
        rng.InsertBreak(7)

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Completed Laboratory Results (scikit-learn / PCA)\r"
        rng.Font.Bold = True
        rng.Font.Size = 14

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "I finished Lab 5 using scikit-learn. I loaded the LFW people dataset "
            "(people with at least 70 photos), flattened the faces, split 80/20, "
            "ran PCA with n_components=150, svd_solver=randomized, and whiten=True, "
            "plotted eigenfaces + cumulative variance, then trained an RBF SVM on the "
            "PCA features. Overall test accuracy was about 84%.\r"
        )
        rng.Font.Bold = False
        rng.Font.Size = 11

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = "Run summary:\r" + summary.replace("\n", "\r") + "\r"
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
        rng.Text = "Classification report (SVM on PCA features):\r"
        rng.Font.Bold = True
        rng.Font.Size = 11
        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = report.replace("\n", "\r") + "\r"
        rng.Font.Name = "Consolas"
        rng.Font.Size = 9

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Font.Name = "Calibri"
        rng.Text = "Answers to Questions\r"
        rng.Font.Bold = True
        rng.Font.Size = 13

        qa = [
            (
                "Dimensionality vs. Variance: How many components are required to retain 90% of the variance?",
                f"From my cumulative variance plot, I needed about {n90} components to keep ~90% of the variance. "
                "So even though I used 150 components for recognition, a lot of the useful variance is already covered before that.",
            ),
            (
                "Visual Interpretation: What do the first 3 eigenfaces capture vs the last 3?",
                "The first eigenfaces look like broad face structure and lighting patterns — kind of ghostly average-face "
                "shapes, eyes/mouth placement, overall shading. The last ones in the 150-set look noisier and more speckled, "
                "like tiny detail leftover instead of clear facial structure.",
            ),
            (
                "The Importance of Whitening: What does whitening do, and why help SVM?",
                "Whitening scales the PCA axes so their variances are more equal (and usually unit variance). That helps SVM "
                "because otherwise the classifier can get dominated by a few high-variance components. With whitening, each "
                "PCA feature contributes more fairly.",
            ),
            (
                "Failure Analysis: Why did some predictions fail?",
                "Looking at the wrong predictions, a few faces have harder lighting, weird angles, or expressions that make "
                "them look less like that person's usual photos. Accessories/glasses or side lighting can also shift the PCA "
                "weights, so the SVM picks a different person who is closer in that reduced space.",
            ),
            (
                "Why is dimensionality reduction important in computer vision?",
                "Raw images have tons of pixels, so models get slow and overfit easily. Reducing dimensions keeps the main "
                "patterns with fewer numbers, which is faster and usually more stable.",
            ),
            (
                "What is the difference between the first principal component and the second?",
                "PC1 is the direction with the biggest variance in the data. PC2 is the next biggest direction that is "
                "orthogonal (uncorrelated) to PC1 — so it explains leftover variation that PC1 did not already cover.",
            ),
            (
                "If PCA reduces 1,000 features to 100 components, what information might be lost?",
                "You mostly lose the smaller variations that were not strong principal directions — fine details, rare "
                "textures, or subtle identity cues that did not explain much overall variance.",
            ),
            (
                "How can PCA be applied to face recognition?",
                "You build eigenfaces from training faces, project each face into those weights, then classify the weight "
                "vector (I used SVM). Recognition happens in that smaller space instead of raw pixels.",
            ),
            (
                "Why should image features generally be centered before applying PCA?",
                "PCA looks for variance around the mean. If you skip centering, the first component can just point toward "
                "the average brightness/offset instead of real facial differences.",
            ),
        ]
        for question, answer in qa:
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "Q: " + question + "\r"
            rng.Font.Bold = True
            rng.Font.Size = 11
            rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
            rng.Text = "A: " + answer + "\r\r"
            rng.Font.Bold = False
            rng.Font.Size = 11

        rng = doc.Range(doc.Content.End - 1, doc.Content.End - 1)
        rng.Text = (
            "Conclusion:\r"
            "This lab showed me how PCA turns high-dim face pixels into eigenfaces and a smaller "
            f"feature space. With about {n90} components I already keep ~90% variance, and "
            "an SVM on 150 whitened PCA features reached roughly 84% accuracy on LFW. Looking at "
            "misclassified faces also made it clear that lighting/pose still break a pure Eigenface approach.\r"
        )
        doc.Save()
        print("RESULTS_APPENDED")
    finally:
        doc.Close(False)
        word.Quit()
    print("size", docx.stat().st_size)


if __name__ == "__main__":
    main()
