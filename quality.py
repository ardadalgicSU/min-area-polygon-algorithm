"""Section 6: how close is the heuristic (refined_dp) to the true optimum?

Runs brute_force and refined_dp on the shared instances and writes
results/quality_instances.csv (every instance) and results/quality_summary.csv.
Run: python3 quality.py   (then: python3 plot_quality.py)
"""
import csv
import os
import time
from math import sqrt
from statistics import mean, stdev

from brute_force import brute_force
from geometry import area, is_simple
from heuristic import refined_dp
from instances import QUALITY_SIZES, instances

Z90 = 1.645  # used with 30 instances per n


def main():
    os.makedirs("results", exist_ok=True)
    rows, summary = [], []

    for n in QUALITY_SIZES:
        accuracy, brute_times, heuristic_times = [], [], []
        for seed, points in instances(n):
            start = time.perf_counter()
            _, optimum = brute_force(points)
            middle = time.perf_counter()
            polygon = refined_dp(points)
            end = time.perf_counter()

            # The heuristic must return a valid polygon, never better than the optimum.
            found = area(polygon)
            assert sorted(polygon) == sorted(points) and is_simple(polygon)
            assert found >= optimum

            accuracy.append(optimum / found)
            brute_times.append(middle - start)
            heuristic_times.append(end - middle)
            rows.append([n, seed, optimum, found, f"{optimum / found:.6f}", int(found == optimum)])

        a = mean(accuracy)
        b = Z90 * stdev(accuracy) / sqrt(len(accuracy))
        optimal = sum(1 for x in accuracy if x == 1)
        summary.append([n, len(accuracy), f"{a:.4f}", f"{b:.4f}", f"{b / a:.4f}",
                        f"{min(accuracy):.4f}", optimal,
                        f"{mean(brute_times):.6f}", f"{mean(heuristic_times):.6f}"])
        print(*summary[-1], flush=True)

    with open("results/quality_instances.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["n", "seed", "optimal_area", "heuristic_area", "accuracy", "is_optimal"])
        out.writerows(rows)
    with open("results/quality_summary.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["n", "instances", "accuracy_mean", "ci90_half_width", "b_over_a",
                      "accuracy_min", "optimal_found", "brute_force_seconds", "heuristic_seconds"])
        out.writerows(summary)


if __name__ == "__main__":
    main()
