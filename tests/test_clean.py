import math

import pandas as pd

from rankings.clean import (clean_cwur, clean_shanghai, clean_times, combine,
                            female_share, normalise_columns, normalise_country,
                            normalise_name, parse_rank, to_number, wide_ranks)


def test_parse_rank():
    assert parse_rank("=12") == 12
    assert parse_rank("201-250") == 225.5
    assert parse_rank("201\u2013250") == 225.5
    assert parse_rank(7) == 7
    assert math.isnan(parse_rank("-"))
    assert math.isnan(parse_rank(None))


def test_to_number():
    result = to_number(pd.Series(["1,234", "25%", "-", ""]))
    assert result.iloc[0] == 1234
    assert result.iloc[1] == 25
    assert result.iloc[2:].isna().all()


def test_female_share():
    assert female_share("33 : 67") == 0.33
    assert math.isnan(female_share("-"))


def test_normalise_columns():
    df = pd.DataFrame(columns=[" World Rank ", "University Name"])
    assert list(normalise_columns(df).columns) == ["world_rank", "university_name"]


def test_normalise_name_matches_across_systems():
    assert normalise_name("The University of Oxford") == "university of oxford"
    assert normalise_name("University of Oxford") == "university of oxford"
    assert (normalise_name("Massachusetts Institute of Technology (MIT)")
            == normalise_name("Massachusetts Institute of Technology"))
    assert normalise_name("Boğaziçi Üniversitesi") == "bogazici universitesi"
    assert normalise_name("Texas A&M University") == "texas a and m university"


def test_normalise_country():
    assert normalise_country("USA") == "United States of America"
    assert normalise_country("Unted Kingdom") == "United Kingdom"
    assert normalise_country("Turkey") == "Turkey"


def _sample():
    times = pd.DataFrame({
        "world_rank": ["1", "=2", "201-250"],
        "university_name": ["Harvard University", "University of Oxford",
                            "Boğaziçi University"],
        "country": ["United States of America", "Unted Kingdom", "Turkey"],
        "total_score": ["96.1", "94.0", "-"],
        "num_students": ["20,152", "19,919", "11,000"],
        "year": [2016, 2016, 2016],
    })
    shanghai = pd.DataFrame({
        "world_rank": ["1", "7", "401-500"],
        "university_name": ["Harvard University", "University of Oxford",
                            "Bogazici University"],
        "total_score": ["100", "58.9", None],
        "year": [2015, 2015, 2015],
    })
    school_country = pd.DataFrame({
        "school_name": ["Harvard University", "University of Oxford",
                        "Bogazici University"],
        "country": ["United States of America", "United Kingdom", "Turkey"],
    })
    cwur = pd.DataFrame({
        "world_rank": [1, 5, 600],
        "institution": ["Harvard University", "University of Oxford",
                        "Boğaziçi University"],
        "country": ["USA", "United Kingdom", "Turkey"],
        "score": [100.0, 96.6, 44.1],
        "year": [2015, 2015, 2015],
    })
    return times, shanghai, school_country, cwur


def test_clean_functions_share_columns():
    times, shanghai, school_country, cwur = _sample()
    t = clean_times(times)
    s = clean_shanghai(shanghai, school_country)
    c = clean_cwur(cwur)
    assert list(t.columns) == list(s.columns) == list(c.columns)
    assert t.loc[1, "country"] == "United Kingdom"
    assert t.loc[2, "rank"] == 225.5
    assert math.isnan(t.loc[2, "score"])
    assert s.loc[2, "country"] == "Turkey"
    assert c.loc[0, "country"] == "United States of America"


def test_same_university_gets_one_key_in_all_systems():
    times, shanghai, school_country, cwur = _sample()
    long_df = combine(clean_times(times), clean_shanghai(shanghai, school_country),
                      clean_cwur(cwur))
    keys = long_df.groupby("university_key")["system"].nunique()
    assert keys["bogazici university"] == 3
    wide = wide_ranks(long_df, 2015)
    assert list(wide.columns) == ["ARWU", "CWUR"]
    assert wide.loc["university of oxford", "ARWU"] == 7
