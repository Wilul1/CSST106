# VisionLab

Computer Vision Laboratory web application for CSST106 (LSPU · Computer Science).

VisionLab separates two concerns:

- **Laboratory Activities** — dynamic document library for uploaded `.docx` files
- **Interactive Experiments** — modular workspaces for computer vision algorithms

## Features

- Monochrome professional dashboard UI
- Persistent sidebar navigation
- Dynamic document upload, listing, search, and sort
- Persistent local storage in `documents/`
- Interactive experiments for Labs 1–7 (image, edges, histogram, SURF, PCA, YOLO, segmentation)
- Input Sandbox for image/video upload and preview
- About page with project overview and technology stack

## Project structure

```text
CSST106/
├── app.py
├── requirements.txt
├── .streamlit/config.toml
├── components/          # Reusable UI
├── views/               # Page layouts
├── modules/             # Experiments + document_manager
├── sourcecode/          # Per-activity OpenCV source (Lab 01–07)
├── utils/               # Helpers
├── assets/
├── documents/           # Uploaded laboratory .docx files
└── outputs/
```

## Setup

```powershell
cd d:\CSST106
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
cd d:\CSST106
streamlit run app.py
```

## Document library

Upload `.docx` files from Laboratory Activities (or the dashboard library section).  
The library lists only files that exist in `documents/` — there is no hardcoded filename list.

## Notes

- Labs 1–7 are implemented in `modules/` with matching scripts under `sourcecode/`.
- Uploading a document does not implement its experiment module.
- Input Sandbox previews are independent from experiment modules.
