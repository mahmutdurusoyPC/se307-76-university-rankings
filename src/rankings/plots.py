"""Charts. matplotlib is imported inside each function, so the rest of the
package works without it."""
from pathlib import Path

FIGURES_DIR = Path(__file__).resolve().parents[2] / "reports" / "figures"


def _save(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return path


def plot_country_trend(counts, title, path):
    """Line per country: universities in the top N per year."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for country in counts.columns:
        ax.plot(counts.index, counts[country], marker="o", label=country)
    ax.set_title(title)
    ax.set_xlabel("Year")
    ax.set_ylabel("Universities in the top 100")
    ax.set_xticks(counts.index)
    ax.grid(alpha=0.3)
    ax.legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)
    path = _save(fig, path)
    plt.close(fig)
    return path


def plot_country_bars(series, title, xlabel, path):
    """Horizontal bars, largest at the top."""
    import matplotlib.pyplot as plt

    series = series.sort_values()
    fig, ax = plt.subplots(figsize=(7, 0.35 * len(series) + 1.2))
    ax.barh(series.index, series.values)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", alpha=0.3)
    for y, value in enumerate(series.values):
        ax.text(value, y, f" {value:g}", va="center", fontsize=8)
    path = _save(fig, path)
    plt.close(fig)
    return path
