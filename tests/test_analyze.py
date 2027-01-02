import pandas as pd

from rankings.analyze import (country_counts_by_year, country_share_by_year,
                              drop_incomplete_years, leading_countries,
                              median_rank_by_country, rank_change)


def _long():
    return pd.DataFrame({
        "system": ["THE"] * 6 + ["ARWU"] * 2,
        "year": [2015, 2015, 2015, 2016, 2016, 2016, 2012, 2014],
        "university": ["A", "B", "C", "A", "B", "C", "A", "A"],
        "university_key": ["a", "b", "c", "a", "b", "c", "a", "a"],
        "country": ["US", "US", "TR", "US", "TR", "TR", "US", "US"],
        "rank": [1, 50, 150, 3, 20, 90, 1, 1],
        "score": [90, 60, None, 88, 70, 50, None, 100],
    })


def test_drop_incomplete_years():
    out = drop_incomplete_years(_long())
    assert not ((out["system"] == "ARWU") & (out["year"] == 2012)).any()
    assert ((out["system"] == "ARWU") & (out["year"] == 2014)).any()


def test_country_counts_by_year():
    counts = country_counts_by_year(_long(), "THE", top=100)
    assert counts.loc[2015, "US"] == 2
    assert counts.loc[2015, "TR"] == 0
    assert counts.loc[2016, "TR"] == 2


def test_leading_countries_and_share():
    counts = country_counts_by_year(_long(), "THE", top=100)
    assert list(leading_countries(counts, n=1).columns) == ["US"]
    share = country_share_by_year(_long(), "THE", top=100)
    assert share.loc[2016, "TR"] == 66.7


def test_median_rank_by_country():
    table = median_rank_by_country(_long(), "THE", 2016, min_universities=2)
    assert list(table.index) == ["TR"]
    assert table.loc["TR", "median_rank"] == 55


def test_rank_change():
    moves = rank_change(_long(), "THE", 2015, 2016)
    assert moves.loc[0, "university"] == "C"
    assert moves.loc[0, "change"] == 60
    assert moves.set_index("university").loc["A", "change"] == -2
