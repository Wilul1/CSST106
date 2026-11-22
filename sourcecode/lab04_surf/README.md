# Lab 04 — SURF Feature Detection

**Course:** CSST106 · Computer Vision and Perception  
**Topic:** SURF feature detection (with SIFT/ORB comparison)  
**Web UI module:** `modules/surf.py`  
**Guide DOCX:** `documents/CSST106_Lab_Experiment_04_SURF_Feature_Detection.docx`

## Important note

Classic **SURF is patented** and disabled in many OpenCV wheels unless built with
`OPENCV_ENABLE_NONFREE`. The lab guide already says to use **ORB** if SURF is
unavailable. This activity:

1. Tries SURF
2. Falls back to **SIFT + ORB**
3. Does **feature matching** between two images
4. Shows an upright-style detector option

## Run (standalone)

```powershell
cd d:\CSST106
python sourcecode\lab04_surf\lab04_surf.py
```

## Run in VisionLab

**Interactive Experiments → 04 · SURF Feature Detection**
