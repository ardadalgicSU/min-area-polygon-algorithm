"""Draw the charts of rotations.py from the CSV files in results/."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
COLOR = {8: "#257de0", 20: "#257de0", 50: "#f47230", 100: "#00b894", 200: "#6a4ce2"}
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID})


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, pad=12)
    ax.set_xlabel("Number of directions D")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)


def quality():
    rows = read("results/rotations_quality.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, sizes in zip(axes, ([8], [20, 50, 100])):
        for n in sizes:
            r = [q for q in rows if int(q["n"]) == n]
            ax.errorbar([int(q["D"]) for q in r], [float(q["accuracy_mean"]) for q in r],
                        yerr=[float(q["ci90_half_width"]) for q in r], color=COLOR[n],
                        marker="o", markersize=7, markeredgecolor="white", linewidth=2,
                        elinewidth=1.2, capsize=3, label=f"n = {n}")
        ax.set_xscale("log", base=2)
        D = sorted({int(q["D"]) for q in rows})
        ax.set_xticks(D, [str(d) for d in D])
        ax.set_ylim(0.6, 1.03)
    for q in rows:
        if q["n"] == "8" and q["D"] in ("1", "16", "64"):
            axes[0].annotate(f"{float(q['accuracy_mean']):.2f}", (int(q["D"]), float(q["accuracy_mean"]) - float(q["ci90_half_width"])),
                             xytext=(0, -16), textcoords="offset points", ha="center")
    style(axes[0], "n = 8, compared with the true optimum")
    style(axes[1], "Larger n, compared with the D = 64 result")
    axes[0].set_ylabel("Accuracy (reference area / heuristic area)")
    axes[1].legend(frameon=False, loc="lower right")
    fig.text(0.01, 0.01, "Mean over random instances, bars are 90% confidence intervals. "
             "Vertical axis starts at 0.6. Right: 1.0 at D = 64 by definition, not the optimum.",
             fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig("results/rotations_quality.png", dpi=180)


def running_time():
    rows = read("results/rotations_time.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for n in (200, 100):
        r = [q for q in rows if int(q["n"]) == n]
        x, y = [int(q["D"]) for q in r], [float(q["mean_seconds"]) for q in r]
        mx, my = sum(x) / len(x), sum(y) / len(y)
        slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
        ax.plot([0, 64], [my - slope * mx, my + slope * (64 - mx)], color=COLOR[n], linewidth=2)
        ax.errorbar(x, y, yerr=[float(q["ci90_half_width"]) for q in r], color=COLOR[n], fmt="o",
                    markersize=7, markeredgecolor="white", capsize=3)
        ax.annotate(f"n = {n}\n{slope * 1000:.1f} ms per direction", (64, y[-1]), xytext=(10, 0),
                    textcoords="offset points", va="center")
    style(ax, "Running time grows linearly with D")
    ax.set_xticks([1, 8, 16, 32, 64])
    ax.set_xlim(0, 65)
    ax.set_ylim(0)
    ax.set_ylabel("Mean running time (seconds)")
    fig.text(0.01, 0.01, "30 measurements per point with 90% confidence intervals (smaller than the "
             "markers). Lines are least-squares fits.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig("results/rotations_time.png", dpi=180, bbox_inches="tight")


if __name__ == "__main__":
    quality()
    running_time()
