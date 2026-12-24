"""Section 5: running time of refined_dp for growing n.

Every measurement uses a different random instance. For each n we report the mean
running time a, the half-width b of its 90% confidence interval, and b/a (< 0.1).

Run: python3 performance.py   (then: python3 plot_performance.py)
Writes results/performance.csv (summary) and results/performance_raw.csv.
"""
import csv
import os
import time
from math import sqrt
from statistics import mean, stdev

from geometry import generate
from heuristic import refined_dp

# n: number of measurements. Fewer for large n, because one run takes minutes.
PLAN = {50: 30, 100: 30, 200: 30, 400: 30, 800: 30, 1600: 10, 3200: 5}

# Student's t value for a 90% confidence interval with k measurements (k - 1 d.o.f.).
T90 = {5: 2.132, 10: 1.833, 30: 1.699}


def measure(n, seed):
    """Running time of the heuristic in seconds; generating the points is not timed."""
    points = generate(n, seed)
    start = time.perf_counter()
    refined_dp(points)
    return time.perf_counter() - start


def main():
    os.makedirs("results", exist_ok=True)
    with open("results/performance.csv", "w", newline="") as f, \
         open("results/performance_raw.csv", "w", newline="") as g:
        summary, raw = csv.writer(f), csv.writer(g)
        summary.writerow(["n", "measurements", "mean_seconds", "std_seconds",
                          "ci90_half_width", "ci90_low", "ci90_high", "b_over_a"])
        raw.writerow(["n", "seed", "seconds"])
        for n, k in PLAN.items():
            seconds = []
            for seed in range(k):
                seconds.append(measure(n, seed))
                raw.writerow([n, seed, f"{seconds[-1]:.6f}"])
            a, s = mean(seconds), stdev(seconds)
            b = T90[k] * s / sqrt(k)
            summary.writerow([n, k] + [f"{x:.6f}" for x in (a, s, b, a - b, a + b, b / a)])
            f.flush()
            g.flush()
            note = "" if b / a < 0.1 else "   <-- too wide, take more measurements"
            print(f"n={n:5d}  k={k:2d}  mean={a:9.4f} s  b/a={b / a:.4f}{note}", flush=True)


if __name__ == "__main__":
    main()
