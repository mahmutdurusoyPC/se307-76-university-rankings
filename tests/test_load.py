import pandas as pd
import pytest

from rankings.load import FILES, load_clean, load_raw


def _write_sample(raw_dir):
    pd.DataFrame({
        "world_rank": ["1"], "university_name": ["Harvard University"],
        "country": ["United States of America"], "total_score": ["96.1"],
        "year": [2016],
    }).to_csv(raw_dir / FILES["times"], index=False)
    pd.DataFrame({
        "world_rank": ["1"], "university_name": ["Harvard University"],
        "total_score": ["100"], "year": [2015],
    }).to_csv(raw_dir / FILES["shanghai"], index=False)
    pd.DataFrame({
        "world_rank": [1], "institution": ["Harvard University"],
        "country": ["USA"], "score": [100.0], "year": [2015],
    }).to_csv(raw_dir / FILES["cwur"], index=False)
    pd.DataFrame({
        "school_name": ["Harvard University"],
        "country": ["United States of America"],
    }).to_csv(raw_dir / FILES["school_country"], index=False)


def test_missing_files_give_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="data/raw"):
        load_raw(tmp_path)


def test_load_clean_combines_three_systems(tmp_path):
    _write_sample(tmp_path)
    rankings = load_clean(tmp_path)
    assert sorted(rankings["system"].unique()) == ["ARWU", "CWUR", "THE"]
    assert rankings["university_key"].nunique() == 1
    assert (rankings["country"] == "United States of America").all()
