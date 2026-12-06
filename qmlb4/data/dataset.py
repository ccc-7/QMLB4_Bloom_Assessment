"""Strict structural checks do not establish semantic correctness or gold labels."""
import csv
import hashlib
from pathlib import Path
import pandas as pd
from qmlb4.contracts import Bloom, Alignment

COLUMNS = ("Question ID", "Course", "Source", "Question", "Question Context",
           "Bloom Label", "Evidence", "Rationale", "Reference Answer", "Answer Bloom",
           "Answer Evidence", "Alignment", "Split", "Group ID")
COURSES = ("DSA", "COA", "OS", "CN")
SPLITS = ("train", "dev", "test")
DEFAULT_DATASET = Path(__file__).resolve().parents[2] / "data/source/QMLB4_Integrated_Dataset_Candidate_1000.csv"
SOURCE_SHA256 = "53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2"

class DatasetValidationError(ValueError):
    """Invalid schema, values, identifiers or split isolation."""

def sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_dataset(df: pd.DataFrame, expected_rows: int | None = None) -> None:
    errors = []
    if tuple(df.columns) != COLUMNS:
        raise DatasetValidationError("Expected exactly 14 columns in the prescribed order")
    if expected_rows is not None and len(df) != expected_rows:
        errors.append(f"Expected {expected_rows} rows, found {len(df)}")
    if df.empty:
        errors.append("Dataset is empty")
    for column in COLUMNS:
        if not df[column].map(lambda value: isinstance(value, str)).all():
            errors.append(f"{column}: values must be strings; preserve blanks as empty strings")
    if errors:
        raise DatasetValidationError("; ".join(errors))
    for column in ("Question ID", "Question", "Source", "Group ID"):
        if df[column].str.strip().eq("").any():
            errors.append(f"{column}: blank required value")
    if df["Question ID"].duplicated().any():
        errors.append("Duplicate Question ID")
    for column in ("Question ID", "Group ID"):
        if df[column].ne(df[column].str.strip()).any():
            errors.append(f"{column}: surrounding whitespace is forbidden")
    for column, allowed in {
        "Course": COURSES, "Bloom Label": tuple(Bloom), "Split": SPLITS,
        "Answer Bloom": (*Bloom, ""), "Alignment": (*Alignment, ""),
    }.items():
        bad = sorted(set(df[column]) - set(allowed))
        if bad:
            errors.append(f"{column}: invalid values {bad}")
    # Match a provenance marker, including marker-prefixed source descriptions.
    ai_generated = df["Source"].str.contains(r"(?i)\bAI-generated\b", regex=True)
    if (ai_generated & df["Split"].ne("train")).any():
        errors.append("AI-generated records must be train-only")
    leaking = df.groupby("Group ID")["Split"].nunique()
    if (leaking > 1).any():
        errors.append(f"Group leakage: {list(leaking[leaking > 1].index)}")
    if errors:
        raise DatasetValidationError("; ".join(errors))

def load_dataset(path: str | Path = DEFAULT_DATASET, *,
                 expected_rows: int | None = None) -> pd.DataFrame:
    # csv.reader detects short rows as well as extra fields; pandas alone pads short rows.
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if tuple(next(reader, ())) != COLUMNS:
            raise DatasetValidationError("Expected exactly 14 columns in the prescribed order")
        rows = list(reader)
    if any(len(row) != len(COLUMNS) for row in rows):
        raise DatasetValidationError("Every CSV record must have exactly 14 fields")
    df = pd.DataFrame(rows, columns=COLUMNS, dtype=str)
    validate_dataset(df, expected_rows)
    return df

def dataset_statistics(df: pd.DataFrame) -> dict:
    validate_dataset(df)
    return {
        "label_status": "candidate; not human gold",
        "rows": len(df), "columns": len(df.columns),
        "groups": int(df["Group ID"].nunique()),
        "counts": {c: df[c].value_counts().to_dict() for c in
                   ("Course", "Bloom Label", "Split", "Alignment")},
        "missing": {c: int(df[c].str.strip().eq("").sum()) for c in COLUMNS},
        "group_leakage": False,
    }
