"""
Check exact counts (face/head-filtered) for candidate skin condition
categories being considered for the project, before finalizing the
class list for annotation.

Run from the project root:
    python src/check_candidate_conditions.py
"""

import ast
import collections
import io

import pandas as pd
from google.cloud import storage

GCP_PROJECT = "dx-scin-public"
BUCKET_NAME = "dx-scin-public-data"
CASES_CSV = "dataset/scin_cases.csv"
LABELS_CSV = "dataset/scin_labels.csv"

# Candidates under consideration, pending a final decision
CANDIDATE_CONDITIONS = {
    "Melasma",
    "Solar lentigines",
    "Seborrheic Dermatitis",
    "Photodermatitis",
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


def condition_list(label_entry: str):
    if pd.isna(label_entry):
        return []
    try:
        return ast.literal_eval(label_entry)
    except (ValueError, SyntaxError):
        return []


if __name__ == "__main__":
    client = storage.Client(GCP_PROJECT)
    bucket = client.bucket(BUCKET_NAME)

    print("Loading full SCIN metadata...")
    df = load_metadata(bucket)
    print(f"  {len(df)} total cases\n")

    # Counts across the WHOLE dataset (any body part)
    all_ctr = collections.Counter()
    for entry in df["dermatologist_skin_condition_on_label_name"].dropna():
        all_ctr.update(condition_list(entry))

    # Counts restricted to head/neck (face-relevant) cases
    face_df = df[df["body_parts_head_or_neck"] == "YES"]
    face_ctr = collections.Counter()
    for entry in face_df["dermatologist_skin_condition_on_label_name"].dropna():
        face_ctr.update(condition_list(entry))

    print("Candidate condition counts (whole dataset vs. face/head-only):")
    for condition in sorted(CANDIDATE_CONDITIONS):
        total = all_ctr.get(condition, 0)
        face = face_ctr.get(condition, 0)
        print(f"  {condition}: {total} total, {face} face/head-only")
