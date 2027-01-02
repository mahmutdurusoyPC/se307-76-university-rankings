"""Comparisons by country and by year (core requirement of SE307-76)."""
import pandas as pd

# ARWU always lists 500 universities, but the Kaggle file has only 284 rows
# for 2012 and 98 for 2013 (see notebooks/01_exploration.ipynb).
INCOMPLETE_YEARS = {("ARWU", 2012), ("ARWU", 2013)}


def drop_incomplete_years(long_df):
    """Remove system-years whose file is known to be incomplete."""
    keys = list(zip(long_df["system"], long_df["year"]))
    keep = [k not in INCOMPLETE_YEARS for k in keys]
    return long_df[keep].reset_index(drop=True)


def country_counts_by_year(long_df, system, top=100):
    """Rows = year, columns = country, values = universities in the top N."""
    df = long_df[(long_df["system"] == system) & (long_df["rank"] <= top)]
    df = df.dropna(subset=["country"])
    return (df.groupby(["year", "country"]).size()
            .unstack("country").fillna(0).astype(int).sort_index())


def leading_countries(counts, n=6):
    """The n countries with the most top-N places over all years."""
    order = counts.sum().sort_values(ascending=False).index[:n]
    return counts[order]


def country_share_by_year(long_df, system, top=100):
    """Same as country_counts_by_year, as a percentage of each year's top N."""
    counts = country_counts_by_year(long_df, system, top)
    return counts.div(counts.sum(axis=1), axis=0).mul(100).round(1)


def median_rank_by_country(long_df, system, year, min_universities=5):
    """Median rank of each country's ranked universities in one year,
    for countries with at least `min_universities` of them."""
    df = long_df[(long_df["system"] == system) & (long_df["year"] == year)]
    grouped = df.dropna(subset=["country"]).groupby("country")["rank"]
    table = pd.DataFrame({"universities": grouped.size(),
                          "median_rank": grouped.median()})
    table = table[table["universities"] >= min_universities]
    return table.sort_values("median_rank")


def rank_change(long_df, system, first_year, last_year):
    """Universities ranked in both years, with how many places they moved.
    Positive `change` = moved up (smaller rank number)."""
    df = long_df[long_df["system"] == system]
    first = df[df["year"] == first_year].set_index("university_key")
    last = df[df["year"] == last_year].set_index("university_key")
    both = first.index.intersection(last.index)
    out = pd.DataFrame({
        "university": last.loc[both, "university"],
        "country": last.loc[both, "country"],
        f"rank_{first_year}": first.loc[both, "rank"],
        f"rank_{last_year}": last.loc[both, "rank"],
    })
    out["change"] = out[f"rank_{first_year}"] - out[f"rank_{last_year}"]
    return out.sort_values("change", ascending=False).reset_index(drop=True)
