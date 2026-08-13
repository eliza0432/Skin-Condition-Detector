import ast
import collections
import io

import pandas as pd
from google.cloud import storage

GCP_PROJECT = "dx-scin-public"
BUCKET_NAME = "dx-scin-public-data"
CASES_CSV = "dataset/scin_cases.csv"
LABELS_CSV = "dataset/scin_labels.csv"

# Final category list — these are the conditions relevant to a
# "skincare" framing rather than general dermatology/allergy/
# infectious disease. Melasma is merged into a combined
# "Hyperpigmentation" label together with Post-Inflammatory
# hyperpigmentation, since Melasma alone only had 4 face/head images
# in SCIN (too few to be a standalone class). Solar lentigines was
# dropped entirely (0 images in SCIN). Photodermatitis and
# Seborrheic Dermatitis were excluded as out of scope (require
# medical treatment, not a cosmetic/skincare concern).
TARGET_CONDITIONS = {
    "Acne",
    "Rosacea",
    "Post-Inflammatory hyperpigmentation",
    "Melasma",
    "Keratosis pilaris",
    "Perioral Dermatitis",
}

# Maps raw SCIN condition names to the final label used in this
# project. Post-Inflammatory hyperpigmentation and Melasma are
# combined into one "Hyperpigmentation" class.
CONDITION_LABEL_MAP = {
    "Acne": "Acne",
    "Rosacea": "Rosacea",
    "Perioral Dermatitis": "Perioral Dermatitis",
    "Keratosis pilaris": "Keratosis pilaris",
    "Post-Inflammatory hyperpigmentation": "Hyperpigmentation",
    "Melasma": "Hyperpigmentation",
}


def load_metadata(bucket):
    cases_df = pd.read_csv(
        io.BytesIO(bucket.blob(CASES_CSV).download_as_string()),
        dtype={"case_id": str},
    )
    labels_df = pd.read_csv(
        io.BytesIO(bucket.blob(LABELS_CSV).download_as_string()),
        dtype={"case_id": str},
    )
    return pd.merge(cases_df, labels_df, on="case_id")


def condition_matches(label_entry: str) -> bool:
    """dermatologist_skin_condition_on_label_name is stored as a
    stringified list, e.g. "['Acne']" or "['Eczema', 'Acne']"."""
    if pd.isna(label_entry):
        return False
    try:
        conditions = ast.literal_eval(label_entry)
    except (ValueError, SyntaxError):
        return False
    return any(c in TARGET_CONDITIONS for c in conditions)


def filter_face_skincare_cases(df: pd.DataFrame) -> pd.DataFrame:
    face_mask = df["body_parts_head_or_neck"] == "YES"
    condition_mask = df["dermatologist_skin_condition_on_label_name"].apply(
        condition_matches
    )
    return df[face_mask & condition_mask].copy()


def summarize(df: pd.DataFrame):
    print(f"\nTotal matching cases: {len(df)}")

    condition_ctr = collections.Counter()
    for entry in df["dermatologist_skin_condition_on_label_name"].dropna():
        conditions = ast.literal_eval(entry)
        mapped = {
            CONDITION_LABEL_MAP[c] for c in conditions if c in TARGET_CONDITIONS
        }
        condition_ctr.update(mapped)

    print("\nBreakdown by final label (Melasma merged into Hyperpigmentation):")
    for condition, count in condition_ctr.most_common():
        print(f"  {condition}: {count}")

    print("\nFitzpatrick skin type distribution (within this subset):")
    print(df["fitzpatrick_skin_type"].value_counts())

    # Image count (some cases have 2-3 images)
    total_images = (
        df["image_1_path"].count()
        + df["image_2_path"].count()
        + df["image_3_path"].count()
    )
    print(f"\nTotal images across these cases: {total_images}")


if __name__ == "__main__":
    client = storage.Client(GCP_PROJECT)
    bucket = client.bucket(BUCKET_NAME)

    print("Loading full SCIN metadata...")
    full_df = load_metadata(bucket)
    print(f"  {len(full_df)} total cases")

    print("\nFiltering to face/head + target skincare conditions...")
    filtered_df = filter_face_skincare_cases(full_df)

    summarize(filtered_df)

    filtered_df.to_csv("data/raw/scin_face_skincare_subset.csv", index=False)
    print("\nSaved filtered subset to data/raw/scin_face_skincare_subset.csv")