# PaedCHD-13

Code and data splits for **PaedCHD-13**: refined segmentation masks with 13 labelled cardiac structures
for 95 paediatric congenital heart disease (CHD) cases from the ImageCHD cardiac CT dataset.

- **Paper:** PaedCHD-13: A Clinician-Reviewed Dataset for Multi-Structure Cardiac CT Segmentation for Paediatric
  Congenital Heart Disease (under review; citation will be added on publication)
- **Masks and diagnosis labels (Zenodo):** https://doi.org/10.5281/zenodo.20745579
- **CT images (ImageCHD, not redistributed here):** https://www.kaggle.com/datasets/xiaoweixumedicalai/imagechd

<p align="center">
  <img src="figures/paedchd13_labelling_standard.png" alt="PaedCHD-13 labelling standard" width="800">
</p>
<p align="center"><em>The 13 labelled structures and the endpoints used for each (see Table 2 of the paper for the full labelling standard).</em></p>

## Contents

```
code/
  fix_spacing.py            aligns the ImageCHD CT images with the PaedCHD-13 masks
splits/
  case_splits.csv           train/test split and cross-validation folds (one row per case)
  splits_final.json         nnU-Net fold file used in the paper (copy into nnUNet_preprocessed/<dataset>/)
  nnunet_case_mapping.csv   nnU-Net case names (CHD_000, ...) -> case IDs
```

## Getting started

1. Download the masks from Zenodo (`PaedCHD13_XXXX_label.mha`, where `XXXX` is the ImageCHD case number).
2. Download the CT images from ImageCHD.
3. Some ImageCHD CT files have incorrect voxel spacing in their headers. Copy the correct geometry from
   the masks onto the CT images (requires `pip install SimpleITK`):

   ```bash
   python code/fix_spacing.py --ct_dir <ImageCHD CT folder> --mask_dir <PaedCHD-13 mask folder> --out_dir <output folder>
   ```

   This writes `ImageCHD_<ID>_image.mha` for each case, aligned with `PaedCHD13_<ID>_label.mha`.

## Labels

| Value | Structure | | Value | Structure |
|---|---|---|---|---|
| 0 | Background | | 7 | Superior vena cava (SVC) |
| 1 | Aorta (Ao) | | 8 | Inferior vena cava (IVC) |
| 2 | Pulmonary artery (PA) | | 9 | Left superior pulmonary vein (LSPV) |
| 3 | Left ventricle (LV) | | 10 | Left inferior pulmonary vein (LIPV) |
| 4 | Right ventricle (RV) | | 11 | Right superior pulmonary vein (RSPV) |
| 5 | Left atrium (LA) | | 12 | Right inferior pulmonary vein (RIPV) |
| 6 | Right atrium (RA) | | 13 | Myocardium (Myo) |

The labelling standard and case-specific labelling exceptions are described in the paper (Table 2) and
its Supplementary Materials.

## Train/test split

19 held-out test cases and 76 training cases, divided into four cross-validation folds of 19 cases.
All models in the paper used this split.

- `case_splits.csv`: one row per case (case ID, train/test, cross-validation fold in which the case is
  used for validation, PLSVC/APVC). Fold *k* is trained on all training cases whose `cv_fold` is not *k*.
- `splits_final.json` + `nnunet_case_mapping.csv`: the nnU-Net fold file and the mapping from its case
  names to case IDs, to reproduce the nnU-Net setup exactly.

**Test cases:** 1001, 1002, 1003, 1019, 1020, 1021, 1024, 1025, 1029, 1030, 1032, 1041, 1046, 1047,
1052, 1109, 1120, 1145, 1150.

To compare a method with the benchmark in the paper, train on the 76 training cases, report results on
the 19 test cases, and compute distance metrics in millimetres using the true voxel spacing.

## Citation

Please cite both the PaedCHD-13 paper (citation will be added on publication) and ImageCHD:

> Xu X, Wang T, Zhuang J, et al. ImageCHD: A 3D Computed Tomography Image Dataset for Classification of
> Congenital Heart Disease. MICCAI 2020, pp. 77–87. https://doi.org/10.1007/978-3-030-59719-1_8

## Licence

Code: MIT (see `LICENSE`). Masks, diagnosis labels and split files: CC BY-NC 4.0, consistent with the
source ImageCHD dataset. Use of the ImageCHD CT images is subject to the ImageCHD terms of use.
