# Skin Condition Detection & Segmentation

A computer vision project that detects and segments visible skin conditions
(e.g., Acne, Rosacea, Perioral Dermatitis, Keratosis pilaris, and Post-Inflammatory hyperpigmentation) in facial images using a fine-tuned
YOLO11 segmentation model — producing pixel-level masks rather than a single
whole-face classification.

## Status
🚧 In progress — currently in the dataset selection / annotation phase.

## Motivation
Most consumer skincare CV demos do whole-image classification ("this face has
acne: yes/no"), which is a weak signal for anything practically useful.
Localizing *where* a condition appears, and at what severity, is a more
faithful representation of the problem and opens the door to downstream use
(tracking change over time, targeting analysis to specific regions).

## Approach
1. **Dataset**: [SCIN](https://github.com/google-research-datasets/scin)
   (Skin Condition Image Network), filtered to a face/head-relevant, skincare-focused subset (Acne, Rosacea, Perioral Dermatitis, Keratosis
   pilaris, Post-Inflammatory hyperpigmentation) — see `data/README.md`
   for full sourcing and citation details.
2. **Annotation**: Polygon segmentation masks created via Roboflow, exported
   in YOLO-seg format.
3. **Model**: YOLO11 segmentation (`yolo11n-seg.pt` as baseline), fine-tuned
   on the annotated subset.
4. **Evaluation**: mAP@0.5 (mask), per-class IoU, and — importantly — a stratified breakdown of performance across Fitzpatrick skin type to check for the bias issues well-documented in dermatology AI (SCIN includes
   both self-reported and dermatologist-assessed Fitzpatrick labels).

## Project structure
```
skin-condition-detector/
├── data/          # dataset (gitignored) + README documenting source/repro steps
├── notebooks/      # exploration, annotation review, evaluation notebooks
├── src/           # training / inference / data-prep scripts
├── models/        # trained weights (gitignored)
├── results/       # example predictions, metrics, figures (small files tracked)
├── requirements.txt
└── README.md
```

## Setup
```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## License
This project uses [Ultralytics YOLO11](https://github.com/ultralytics/ultralytics),
licensed under AGPL-3.0. This repository is published openly in compliance
with that license, for educational/portfolio purposes.

## Known limitations
(To be filled in as the project develops — expect this section to include
dataset size constraints, annotation subjectivity, and skin-tone
representation gaps.)
