"""Small helpers used by the exploration notebook."""
import pandas as pd

MISSING_MARKERS = ("-", "")


def missing_report(raw):
    """Per column: empty cells, cells that hold '-' and the share of both."""
    text = raw.astype(str).apply(lambda s: s.str.strip())
    empty = raw.isna().sum()
    dash = (text.isin(MISSING_MARKERS) & raw.notna()).sum()
    report = pd.DataFrame({"empty": empty, "dash": dash})
    report["missing_pct"] = ((report["empty"] + report["dash"])
                             / len(raw) * 100).round(1)
    return report.sort_values("missing_pct", ascending=False)


def rows_per_year(long_df):
    """Rows per year (index) and system (columns)."""
    return (long_df.groupby(["year", "system"]).size()
            .unstack("system").fillna(0).astype(int))


def thin_years(long_df, share=0.5):
    """Years where a system has fewer than `share` x its usual (median)
    number of rows: a sign that the file is incomplete for that year."""
    counts = rows_per_year(long_df)
    flagged = []
    for system in counts.columns:
        col = counts[system][counts[system] > 0]
        limit = col.median() * share
        for year, n in col[col < limit].items():
            flagged.append({"system": system, "year": int(year),
                            "rows": int(n), "usual": int(col.median())})
    return pd.DataFrame(flagged, columns=["system", "year", "rows", "usual"])


def country_counts(long_df, top=100, system=None, year=None):
    """Number of universities per country ranked in the top `top`."""
    df = long_df[long_df["rank"] <= top]
    if system is not None:
        df = df[df["system"] == system]
    if year is not None:
        df = df[df["year"] == year]
    return df["country"].value_counts(dropna=False)
