# Data

Raw images are **not** committed to this repo (see `.gitignore`) — both to keep
the repo small and to respect dataset usage terms.

## Source dataset
- [SCIN (Skin Condition Image Network)](https://github.com/google-research-datasets/scin),
  Google/Stanford. Licensed under CC BY 4.0 — attribution required, no
  non-commercial restriction. Full license text:
  https://github.com/google-research-datasets/scin/blob/main/LICENSE
- Filtered locally to a face/head-relevant, skincare-focused subset via
  `src/filter_face_skincare.py` (87 cases, 200 images, spanning Acne, Rosacea, Perioral Dermatitis, Keratosis pilaris, and Post-Inflammatory hyperpigmentation).

## Reproducing the dataset locally
1. Run `src/download_data.py` (to be added) to fetch the raw dataset.
2. Annotated subset (polygon masks) will be prepared via Roboflow and exported
   in YOLO segmentation format into `data/processed/`.

## Structure (once populated)
```
data/
├── raw/            # original downloaded images (gitignored)
├── annotated/       # Roboflow export, YOLO-seg format (gitignored)
└── README.md        # this file (tracked)
```
