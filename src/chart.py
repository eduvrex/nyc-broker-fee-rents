"""The memo's one chart: yearly rent growth in New York and in the nearby cities."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent.parent / "output"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
NYC, NEARBY = "#257de0", "#f47230"
START = "2023-06"


def draw():
    with open(OUT / "monthly_gap.csv") as f:
        rows = [r for r in csv.DictReader(f) if r["month"] >= START]
    months = [r["month"] for r in rows]
    x = range(len(months))
    nyc, near = [float(r["nyc"]) for r in rows], [float(r["nearby"]) for r in rows]
    plt.rcParams["font.family"] = ["Helvetica", "Arial", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(7.6, 3.9), dpi=200)
    fig.subplots_adjust(left=0.06, right=0.84, top=0.80, bottom=0.17)

    law, clean = months.index("2025-06"), months.index("2025-09")
    ax.axvspan(law - 0.5, clean - 0.5, color="#f2f2f2", lw=0, zorder=0)
    ax.text(law - 0.8, 7.35, "Law starts\nJune 11, 2025", ha="right", va="top", fontsize=8.5, color=MUTED)
    ax.axvline(law - 0.5, color=MUTED, lw=1.2, dashes=(5, 3), zorder=1)
    for y, color, label in ((near, NEARBY, "18 nearby cities\n(average)"), (nyc, NYC, "New York City")):
        ax.plot(x, y, color=color, lw=2, solid_capstyle="round", solid_joinstyle="round", zorder=3)
        ax.plot([x[-1]], [y[-1]], "o", ms=7, color=color, mec="white", mew=1.5, zorder=4, clip_on=False)
        ax.annotate(f"{label}\n{y[-1]:.1f}%", (x[-1], y[-1]), xytext=(9, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK, annotation_clip=False)

    ax.set_ylim(0, 7.5)
    ax.set_xlim(-0.5, len(months) - 0.5)
    ax.set_yticks(range(0, 8, 2), [f"{v}%" for v in range(0, 8, 2)])
    ticks = [i for i, m in enumerate(months) if m[5:] in ("06", "12")]
    names = {"06": "Jun", "12": "Dec"}
    ax.set_xticks(ticks, [f"{names[months[i][5:]]} {months[i][:4]}" for i in ticks])
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=8.5, labelcolor=MUTED)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.text(0.02, 0.955, "New York rents were already catching up, then pulled ahead", fontsize=12.5,
             fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.875, "Asking rent compared with the same month a year earlier", fontsize=9.5, color=MUTED, va="top")
    fig.text(0.02, 0.035, "Source: Zillow Observed Rent Index (smoothed). Shaded: June to August 2025, when the index mixes "
             "rents from before and after the law.", fontsize=7.5, color=MUTED, va="bottom")
    fig.savefig(OUT / "chart.png")
    plt.close(fig)


if __name__ == "__main__":
    draw()
