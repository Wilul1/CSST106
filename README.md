# VisionLab

Computer Vision Laboratory web application for CSST106 (LSPU · Computer Science).

VisionLab separates two concerns:

- **Laboratory Activities** — a document library for the laboratory guides
- **Interactive Experiments** — modular workspaces for computer vision algorithms

## Features

- Monochrome professional dashboard UI
- Persistent sidebar navigation
- Laboratory document listing, search, sorting, and DOCX upload
- Bundled laboratory guides for Labs 1–7
- Interactive experiments for Labs 1–7 (image processing, edge detection, histogram, SURF, PCA, YOLO, and segmentation)
- Input Sandbox for image/video upload and preview
- About page with project overview and technology stack

## Technology stack

- Python
- Streamlit
- OpenCV (headless contrib build)
- NumPy, Pillow, Matplotlib
- scikit-learn and scikit-image
- Ultralytics YOLO
- PyMuPDF

## Project structure

```text
CSST106/
├── app.py
├── requirements.txt
├── .streamlit/config.toml
├── components/          # Reusable UI
├── views/               # Page layouts
├── modules/             # Experiments + document manager and preview
├── sourcecode/          # Per-activity OpenCV source (Lab 01–07)
├── utils/               # Helpers
├── assets/
├── documents/           # Bundled and uploaded laboratory .docx files
├── outputs/             # Generated previews and experiment outputs
└── tests/
```

## Local installation

Requires Python and Git.

```powershell
git clone https://github.com/Wilul1/CSST106.git
cd CSST106
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On macOS/Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Run locally

Run the following command from the repository root:

```bash
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

VisionLab is a Streamlit application. Deploy it with **Streamlit Community Cloud**, not GitHub Pages. GitHub Pages serves static websites and does not run this Python/Streamlit application.

1. Push the project to a GitHub repository accessible to your Streamlit account.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Sign in with GitHub and select **Create app**.
4. Choose this repository: `Wilul1/CSST106`.
5. Select the branch you intend to deploy (for the current deployment-preparation work, use `deploy/streamlit-cloud-prep` after it has been reviewed and pushed).
6. Set **Main file path** to `app.py`.
7. In **Advanced settings**, select a Python version compatible with the dependencies in `requirements.txt`.
8. Deploy and wait for the build logs to finish. Test the public app URL, including each lab.

Community Cloud reads Python dependencies from the root `requirements.txt`. The Windows-only `pywin32` dependency is guarded by an environment marker and is not installed on Linux.

## Cloud deployment considerations

- **Runtime uploads:** DOCX files uploaded through the app are written to the app's local `documents/` directory. Community Cloud local storage is not a durable file store; uploaded files and generated previews may be lost when the app restarts or is redeployed. The laboratory guides committed to the repository remain available.
- **Generated outputs:** Files created under `outputs/` are runtime artifacts and should not be treated as permanently stored.
- **YOLO model:** Lab 6 uses Ultralytics YOLOv11n. The pretrained `yolo11n.pt` weights may need to be downloaded on first use. This can increase startup or first-inference time and uses CPU/memory resources.
- **Resource limits:** Computer-vision workloads, especially YOLO inference, may be slower or exceed the resources available to a free cloud instance. Test Lab 6 separately after deployment.
- **No secrets required:** The current application does not require deployment secrets based on the repository configuration reviewed for this setup.

## Document library

The repository includes the laboratory DOCX guides. The Laboratory Activities page can also accept additional `.docx` uploads. Uploaded files are stored locally by the running app; see the cloud storage note above.

## Project notes

- Labs 1–7 have interactive modules under `modules/` and corresponding source materials under `sourcecode/`.
- Uploading a document does not itself implement an experiment module.
- Input Sandbox previews are independent from experiment modules.
- The app should be launched from the repository root so relative project paths resolve consistently.
