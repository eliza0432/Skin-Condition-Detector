# Data

Raw images are **not** committed to this repo (see `.gitignore`) — both to keep
the repo small and to respect dataset usage terms.

## Source dataset
- TBD: Fitzpatrick17k or SCIN (decision pending — see project notes)
- Once finalized, this section will document: download link, license terms,
  citation, and any preprocessing/filtering applied before annotation.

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
