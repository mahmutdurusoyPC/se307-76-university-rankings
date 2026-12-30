"""Cleaning helpers for the THE, ARWU (Shanghai) and CWUR ranking files.

Every clean_* function returns the same columns, so the three systems can be
stacked into one table:
    system, year, university, university_key, country, rank, score
"""
import re
import unicodedata

import numpy as np
import pandas as pd

COMMON_COLUMNS = ["system", "year", "university", "university_key",
                  "country", "rank", "score"]

# Country spellings differ between the files (and timesData has typos).
COUNTRY_ALIASES = {
    "usa": "United States of America",
    "united states": "United States of America",
    "unisted states of america": "United States of America",
    "uk": "United Kingdom",
    "unted kingdom": "United Kingdom",
    "republic of ireland": "Ireland",
    "russian federation": "Russia",
    "korea, republic of": "South Korea",
    "republic of korea": "South Korea",
    "korea": "South Korea",
    "turkiye": "Turkey",
    "slovak republic": "Slovakia",
}

# Same university, different names in different systems.
# Keys and values are already in normalised form (see normalise_name).
UNIVERSITY_ALIASES = {
    "massachusetts institute of technology mit": "massachusetts institute of technology",
    "mit": "massachusetts institute of technology",
    "california institute of technology caltech": "california institute of technology",
    "caltech": "california institute of technology",
    "eth zurich swiss federal institute of technology zurich": "eth zurich",
    "swiss federal institute of technology zurich": "eth zurich",
    "university of california berkeley": "university of california berkeley",
    "uc berkeley": "university of california berkeley",
    "imperial college of science technology and medicine": "imperial college london",
    # ARWU names -> names used in school_and_country_table.csv
    "university of munich": "lmu munich",
    "technical university munich": "technical university of munich",
    "university of heidelberg": "heidelberg university",
    "moscow state university": "lomonosov moscow state university",
    "university of goettingen": "university of gottingen",
}

_STOP_PREFIXES = ("the ",)


def normalise_columns(df):
    """'World Rank ' -> 'world_rank'."""
    out = df.copy()
    out.columns = (out.columns.str.strip().str.lower()
                   .str.replace(r"[^a-z0-9]+", "_", regex=True).str.strip("_"))
    return out


def parse_rank(value):
    """'=12' -> 12, '201-250' -> 225.5, '-' or empty -> NaN."""
    if pd.isna(value):
        return np.nan
    text = str(value).strip().lstrip("=")
    if text in {"", "-"}:
        return np.nan
    text = text.replace("\u2013", "-")
    if "-" in text:
        low, high = text.split("-")[:2]
        return (float(low) + float(high)) / 2
    return float(text)


def to_number(series):
    """'1,234', '25%' and '-' -> 1234.0, 25.0, NaN."""
    cleaned = (series.astype(str).str.strip()
               .str.replace(",", "", regex=False)
               .str.replace("%", "", regex=False))
    cleaned = cleaned.replace({"-": np.nan, "": np.nan, "nan": np.nan})
    return pd.to_numeric(cleaned, errors="coerce")


def female_share(value):
    """'33 : 67' -> 0.33 (female share). Anything else -> NaN."""
    if pd.isna(value):
        return np.nan
    match = re.match(r"\s*(\d+)\s*:\s*(\d+)\s*$", str(value))
    if not match:
        return np.nan
    female, male = (int(g) for g in match.groups())
    return female / (female + male) if female + male else np.nan


def _strip_accents(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text)
                   if not unicodedata.combining(c))


def normalise_name(name):
    """Key used to match one university across systems.

    'The University of Oxford' -> 'university of oxford'
    'Massachusetts Institute of Technology (MIT)'
        -> 'massachusetts institute of technology'
    'Boğaziçi Üniversitesi' -> 'bogazici universitesi'
    """
    if pd.isna(name):
        return np.nan
    text = _strip_accents(str(name)).lower().replace("\u0131", "i")
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    for prefix in _STOP_PREFIXES:
        if text.startswith(prefix):
            text = text[len(prefix):]
    return UNIVERSITY_ALIASES.get(text, text)


def base_name(name):
    """Name without a campus part: 'University of Michigan - Ann Arbor'
    -> 'university of michigan'. Only used to look up a country, because
    'University of Wisconsin - Madison' and '- Milwaukee' are different."""
    if pd.isna(name):
        return np.nan
    return normalise_name(re.split(r"\s+-\s+", str(name))[0])


def normalise_country(country):
    if pd.isna(country):
        return np.nan
    text = str(country).strip()
    return COUNTRY_ALIASES.get(text.lower(), text)


def _finish(df, system, name_col, score_col):
    out = pd.DataFrame({
        "system": system,
        "year": pd.to_numeric(df["year"], errors="coerce").astype("Int64"),
        "university": df[name_col].astype(str).str.strip(),
        "country": df["country"].map(normalise_country)
        if "country" in df else np.nan,
        "rank": df["world_rank"].map(parse_rank),
        "score": to_number(df[score_col]) if score_col in df else np.nan,
    })
    out["university_key"] = out["university"].map(normalise_name)
    out = out.dropna(subset=["university_key", "year"])
    out = out.drop_duplicates(subset=["system", "year", "university_key"])
    return out[COMMON_COLUMNS].reset_index(drop=True)


def clean_times(raw):
    """timesData.csv (THE)."""
    df = normalise_columns(raw)
    for col in ["teaching", "international", "research", "citations",
                "income", "total_score", "num_students",
                "student_staff_ratio", "international_students"]:
        if col in df:
            df[col] = to_number(df[col])
    return _finish(df, "THE", "university_name", "total_score")


def clean_shanghai(raw, school_country=None):
    """shanghaiData.csv (ARWU). It has no country column, so pass
    school_and_country_table.csv as school_country to add one."""
    df = normalise_columns(raw)
    if school_country is not None:
        sc = normalise_columns(school_country)
        sc["key"] = sc["school_name"].map(normalise_name)
        lookup = sc.drop_duplicates("key").set_index("key")["country"]
        full = df["university_name"].map(normalise_name).map(lookup)
        base = df["university_name"].map(base_name).map(lookup)
        df["country"] = full.fillna(base)
    return _finish(df, "ARWU", "university_name", "total_score")


def clean_cwur(raw):
    """cwurData.csv (CWUR)."""
    df = normalise_columns(raw)
    return _finish(df, "CWUR", "institution", "score")


def combine(*frames):
    """Stack cleaned tables into one long table."""
    return pd.concat(frames, ignore_index=True)


def fill_missing_countries(long_df):
    """ARWU has no country column and its lookup table misses many schools.
    Fill a missing country from the same university in another system."""
    known = (long_df.dropna(subset=["country"])
             .groupby("university_key")["country"]
             .agg(lambda s: s.mode().iloc[0]))
    out = long_df.copy()
    missing = out["country"].isna()
    out.loc[missing, "country"] = out.loc[missing, "university_key"].map(known)
    return out


def wide_ranks(long_df, year):
    """One row per university, one rank column per system, for one year.
    Use it for Spearman correlations between systems."""
    one_year = long_df[long_df["year"] == year]
    return one_year.pivot_table(index="university_key", columns="system",
                                values="rank", aggfunc="min")
