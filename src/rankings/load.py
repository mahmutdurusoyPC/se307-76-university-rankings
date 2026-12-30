"""Read the raw Kaggle files and build one cleaned long table."""
from pathlib import Path

import pandas as pd

from .clean import (clean_cwur, clean_shanghai, clean_times, combine,
                    fill_missing_countries)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

FILES = {
    "times": "timesData.csv",
    "shanghai": "shanghaiData.csv",
    "cwur": "cwurData.csv",
    "school_country": "school_and_country_table.csv",
}


def read_csv(path):
    """Read a CSV; fall back to latin-1 if the file is not valid UTF-8."""
    try:
        return pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="latin-1")


def load_raw(raw_dir=RAW_DIR):
    """Return a dict of raw DataFrames, keyed as in FILES."""
    raw_dir = Path(raw_dir)
    missing = [f for f in FILES.values() if not (raw_dir / f).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing in {raw_dir}: {', '.join(missing)}. "
            "Download the Kaggle dataset and unzip it into data/raw/.")
    return {key: read_csv(raw_dir / name) for key, name in FILES.items()}


def load_clean(raw_dir=RAW_DIR):
    """One long table: system, year, university, university_key,
    country, rank, score."""
    raw = load_raw(raw_dir)
    rankings = combine(
        clean_times(raw["times"]),
        clean_shanghai(raw["shanghai"], raw["school_country"]),
        clean_cwur(raw["cwur"]),
    )
    return fill_missing_countries(rankings)
