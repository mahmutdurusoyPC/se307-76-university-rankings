"""Run the pipeline: load -> clean -> save (analysis and plots come next)."""
from rankings.load import PROCESSED_DIR, load_clean


def main():
    rankings = load_clean()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "rankings_long.csv"
    rankings.to_csv(out_path, index=False)

    print(f"Saved {len(rankings):,} rows to {out_path}")
    print(rankings.groupby("system")["year"].agg(["min", "max", "count"]))
    print("Rows with no country:",
          rankings["country"].isna().groupby(rankings["system"]).sum().to_dict())


if __name__ == "__main__":
    main()
