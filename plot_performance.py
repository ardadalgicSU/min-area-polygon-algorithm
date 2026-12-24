"""Fit a line to the measurements of performance.py on a log-log scale and draw it.

time = C * n^m   <=>   log(time) = m * log(n) + log(C)
"""
import csv
from math import exp, log

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def fit(n, t):
    """Least-squares line through (log n, log t); return slope m, constant C, R^2."""
    x, y = [log(v) for v in n], [log(v) for v in t]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    m = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    c = my - m * mx
    residual = sum((b - m * a - c) ** 2 for a, b in zip(x, y))
    return m, exp(c), 1 - residual / sum((b - my) ** 2 for b in y)


def main():
    with open("results/performance.csv") as f:
        rows = list(csv.DictReader(f))
    n = [int(r["n"]) for r in rows]
    t = [float(r["mean_seconds"]) for r in rows]
    b = [float(r["ci90_half_width"]) for r in rows]
    m, C, r2 = fit(n, t)
    print(f"time(n) = {C:.3e} * n^{m:.3f} seconds,  R^2 = {r2:.5f}")

    plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID})
    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.plot(n, [C * v ** m for v in n], color="#257de0", linewidth=2,
            label=f"fitted line: {C:.2e} · n^{m:.2f} s")
    ax.errorbar(n, t, yerr=b, fmt="o", color="#f47230", markersize=8, markeredgecolor="white",
                capsize=3, label="mean of the measurements, 90% CI")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(n, [str(v) for v in n])
    ax.minorticks_off()
    ax.set_xlabel("Number of points n (log scale)")
    ax.set_ylabel("Running time in seconds (log scale)")
    ax.set_title("Running time of refined_dp", loc="left", fontsize=12, pad=12)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig("results/performance.png", dpi=180)


if __name__ == "__main__":
    main()
