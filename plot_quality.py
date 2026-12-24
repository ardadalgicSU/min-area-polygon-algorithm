"""Draw the chart of quality.py from the CSV files in results/."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID, BLUE = "#191919", "#666666", "#e6e6e6", "#257de0"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID})


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def main():
    points = read("results/quality_instances.csv")
    summary = read("results/quality_summary.csv")
    fig, ax = plt.subplots(figsize=(8.5, 4.8))

    # One faint dot per instance, spread sideways a little so they do not overlap.
    x = [int(r["n"]) + (int(r["seed"]) % 10 - 4.5) * 0.035 for r in points]
    ax.scatter(x, [float(r["accuracy"]) for r in points], s=16, color=BLUE, alpha=0.25,
               linewidths=0, label="One instance")
    n = [int(r["n"]) for r in summary]
    ax.errorbar(n, [float(r["accuracy_mean"]) for r in summary],
                yerr=[float(r["ci90_half_width"]) for r in summary], color=INK, marker="o",
                markersize=6, linewidth=1.8, capsize=4, label="Mean with 90% confidence interval")

    ax.set_title("Quality of the heuristic compared with the true optimum", loc="left",
                 fontsize=12, pad=12)
    ax.set_xticks(n, [f"{r['n']}\n{r['optimal_found']}/{r['instances']}" for r in summary])
    ax.set_xlabel("Number of points n  (below: instances where the optimum was found)")
    ax.set_ylabel("Accuracy (optimal area / heuristic area)")
    ax.set_ylim(min(0.6, min(float(r["accuracy"]) for r in points) - 0.05), 1.03)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig("results/quality.png", dpi=180)


if __name__ == "__main__":
    main()
