# University Rankings Analysis (SE307-76)

SE307 Programming with Python term project (individual).
Author: Mahmut Durusoy

## Goal
Explore how world university rankings differ by country, by ranking system
and by the metrics behind the total score, with a focus on Turkish universities.

## Questions
1. Which countries dominate the top 100 and top 200, and how has that changed?
2. Which metrics are most correlated with the total score?
3. Where do Turkish universities rank, and how have they moved?
4. (Extra) How consistent are THE, ARWU and CWUR with each other?

## Data
- Source: Kaggle, "World University Rankings" (mylesoneill/world-university-rankings),
  which collects the Times Higher Education (THE), Academic Ranking of World
  Universities (ARWU, Shanghai) and Center for World University Rankings (CWUR) tables.
- Licence on Kaggle: "Data files © Original Authors". The raw files are therefore
  not included in this repository.
- To run the project, download the dataset from Kaggle and unzip it into `data/raw/`
  (timesData.csv, shanghaiData.csv, cwurData.csv, school_and_country_table.csv).

## How to run
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python main.py                 # writes data/processed/rankings_long.csv
    pytest

## Project structure
- `src/rankings/load.py` – reads the raw CSV files
- `src/rankings/clean.py` – rank and number parsing, name and country matching
- `src/rankings/explore.py` – helpers for the exploration notebook
- `src/rankings/analyze.py` – comparisons by country and by year
- `src/rankings/plots.py` – charts (saved to `reports/figures/`)
- `tests/` – unit tests for loading and cleaning
- `notebooks/01_exploration.ipynb` – first look at the data: coverage by year, missing values
- `notebooks/02_country_and_year.ipynb` – top-100 places by country and year, median rank by country, biggest risers and fallers
- `reports/figures/` – generated charts

## Findings
_To be added._

## Limitations
_To be added._
