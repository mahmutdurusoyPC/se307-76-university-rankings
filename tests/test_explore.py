import pandas as pd

from rankings.explore import (country_counts, missing_report, rows_per_year,
                              thin_years)


def _long():
    rows = []
    for year, n in [(2011, 10), (2012, 10), (2013, 3)]:
        for i in range(n):
            rows.append({"system": "ARWU", "year": year, "rank": i + 1,
                         "country": "Turkey" if i == 0 else "Japan"})
    return pd.DataFrame(rows)


def test_missing_report_counts_empty_and_dash():
    raw = pd.DataFrame({"a": ["1", "-", None, "4"], "b": ["x", "y", "z", "w"]})
    report = missing_report(raw)
    assert report.loc["a", "empty"] == 1
    assert report.loc["a", "dash"] == 1
    assert report.loc["a", "missing_pct"] == 50.0
    assert report.loc["b", "missing_pct"] == 0.0


def test_rows_per_year():
    counts = rows_per_year(_long())
    assert counts.loc[2013, "ARWU"] == 3


def test_thin_years_flags_incomplete_year():
    flagged = thin_years(_long())
    assert flagged["year"].tolist() == [2013]


def test_country_counts_top_n():
    counts = country_counts(_long(), top=1, year=2011)
    assert counts["Turkey"] == 1
    assert "Japan" not in counts
