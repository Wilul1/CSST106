# Source Code — Laboratory Activities

This folder holds the **per-activity OpenCV / computer vision source code** for CSST106 VisionLab.

The Streamlit Web UI lives in the project root (`app.py`, `modules/`, `views/`).  
Put each lab’s standalone scripts, notebooks, and sample outputs here so the repository stays organized for review and hard-copy reporting.

## Layout

```text
sourcecode/
├── README.md
├── lab01_image_manipulation/
│   ├── lab01_image_manipulation.py
│   ├── README.md
│   └── outputs/
├── lab02_edge_detection/
├── lab03_histogram/
├── lab04_surf/
├── lab05_pca/
├── lab06_yolov8/
└── lab07_segmentation/
```

## Mapping to VisionLab modules

| Folder | Laboratory topic | Web UI module |
|---|---|---|
| `lab01_image_manipulation` | Image Manipulation | `modules/image_processing.py` |
| `lab02_edge_detection` | Edge Detection | `modules/edge_detection.py` |
| `lab03_histogram` | Histogram | `modules/histogram.py` |
| `lab04_surf` | SURF | `modules/surf.py` |
| `lab05_pca` | PCA | `modules/pca.py` |
| `lab06_yolov8` | YOLOv8 | `modules/yolov8.py` |
| `lab07_segmentation` | Segmentation | `modules/segmentation.py` |

## Conventions

1. One folder per laboratory activity.
2. Keep the main runnable script named `labXX_<topic>.py`.
3. Save generated images / screenshots under that lab’s `outputs/` folder.
4. Do not store secrets or large raw datasets in this tree.
5. The Web UI should continue to call the corresponding module in `modules/`; this folder is the reviewable activity source archive.
