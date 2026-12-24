"""How does the number of directions D affect quality and running time?

Writes results/rotations_quality.csv and results/rotations_time.csv.
Run: python3 rotations.py   (then: python3 plot_rotations.py)
"""
import csv
import os
import time
from itertools import permutations
from math import sqrt
from statistics import mean, stdev

from geometry import area, generate, is_simple
from heuristic import rotated_dp

D_VALUES = [1, 2, 4, 8, 16, 32, 64]
Z90 = 1.645  # used with at least 30 measurements

QUALITY = {8: 100, 20: 100, 50: 60, 100: 30}  # n: number of random instances
TIMING = {100: 30, 200: 30}


def optimal_area(points):
    first, *rest = points
    best = None
    for r in permutations(rest):
        if r[0] < r[-1]:  # skip the reversed copy of each tour
            polygon = [first, *r]
            a = area(polygon)
            if (best is None or a < best) and is_simple(polygon):
                best = a
    return best


def interval(values):
    """Mean and half-width of the 90% confidence interval."""
    return mean(values), Z90 * stdev(values) / sqrt(len(values))


def main():
    os.makedirs("results", exist_ok=True)

    with open("results/rotations_quality.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["n", "reference", "D", "instances", "accuracy_mean", "ci90_half_width"])
        for n, count in QUALITY.items():
            accuracy = {D: [] for D in D_VALUES}
            for seed in range(count):
                points = generate(n, seed)
                areas = {D: area(rotated_dp(points, D)) for D in D_VALUES}
                # Accuracy = reference / area. The optimum is only known for small n.
                reference = optimal_area(points) if n <= 8 else areas[D_VALUES[-1]]
                for D in D_VALUES:
                    accuracy[D].append(reference / areas[D])
            for D in D_VALUES:
                a, b = interval(accuracy[D])
                out.writerow([n, "optimum" if n <= 8 else f"D={D_VALUES[-1]}", D, count,
                              round(a, 4), round(b, 4)])
                print("quality", n, D, round(a, 3), round(b, 3), flush=True)

    with open("results/rotations_time.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["n", "D", "measurements", "mean_seconds", "ci90_half_width", "b_over_a"])
        for n, count in TIMING.items():
            for D in D_VALUES:
                seconds = []
                for seed in range(count):
                    points = generate(n, seed)
                    start = time.perf_counter()
                    rotated_dp(points, D)
                    seconds.append(time.perf_counter() - start)
                a, b = interval(seconds)
                out.writerow([n, D, count, f"{a:.6f}", f"{b:.6f}", f"{b / a:.4f}"])
                print("time", n, D, round(a, 4), round(b / a, 3), flush=True)


if __name__ == "__main__":
    main()
