# Lab 05 — PCA / Eigenfaces



**Status:** Implemented  

**Web UI module:** `modules/pca.py`  

**Guide DOCX:** `documents/CSST106_Lab_Experiment_05_PCA_in_CV.docx`



## Standalone run



```powershell

cd d:\CSST106

python sourcecode\lab05_pca\lab05_pca.py

```



Outputs are written to `sourcecode/lab05_pca/outputs/`.



Uses scikit-learn LFW people (`min_faces_per_person=70`) when available, with a synthetic fallback if download fails.


