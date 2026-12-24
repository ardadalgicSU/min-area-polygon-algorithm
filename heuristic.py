"""Heuristic for Minimum Area Polygonization: monotone DP + coarse-to-fine rotation.

monotone_dp: smallest-area polygon among the x-monotone ones, Theta(n^2) time.
rotated_dp:  runs monotone_dp in D equally spaced directions, Theta(D * n^2) time.
refined_dp:  MAIN ALGORITHM. 16 directions, then 4 more around each of the best 4.
             32 DP runs in total, a constant, so Theta(n^2) time.
"""
from math import cos, inf, pi, sin

from geometry import area, orientation

UPPER, LOWER = 0, 1


def monotone_dp(points):
    """Return the minimum-area x-monotone polygon through all points."""
    n = len(points)
    if n < 3:
        raise ValueError("at least 3 points are needed")
    p = sorted(points)  # by x, ties by y

    def edge(side, a, b):
        """Twice the signed area under edge a -> b: + on the upper chain, - on the lower."""
        value = (p[b][0] - p[a][0]) * (p[a][1] + p[b][1])
        return value if side == UPPER else -value

    # highest[j] / lowest[j]: the point with the largest / smallest slope seen
    # from j, among the points after j that are already placed.
    highest = [None] * n
    lowest = [None] * n

    def allowed(side, j, new):
        """Can chain `side` jump from j to new? The skipped points are all on the
        other chain, so they must be below an upper edge and above a lower edge."""
        if side == UPPER:
            return orientation(p[j], p[highest[j]], p[new]) > 0
        return orientation(p[j], p[lowest[j]], p[new]) < 0

    # State: points 0..k are placed, chain s ends at k, the other chain ends at j < k.
    # cost[s][j] = smallest (twice) area so far.
    cost = [[inf] * n, [inf] * n]
    cost[UPPER][0] = edge(UPPER, 0, 1)
    cost[LOWER][0] = edge(LOWER, 0, 1)
    highest[0] = lowest[0] = 1
    # previous[s][k]: the point before k on chain s, when k-1 is on the other chain.
    previous = [[None] * n, [None] * n]

    for k in range(1, n - 2):
        new = k + 1

        # Option 1: the chain that does NOT end at k jumps from j to new.
        jump_cost = [inf, inf]
        for s in (UPPER, LOWER):
            other = 1 - s
            for j in range(k):
                if cost[s][j] < inf and allowed(other, j, new):
                    c = cost[s][j] + edge(other, j, new)
                    if c < jump_cost[other]:
                        jump_cost[other] = c
                        previous[other][new] = j

        # Option 2: the chain that ends at k continues to new, j stays the same.
        for s in (UPPER, LOWER):
            step = edge(s, k, new)
            for j in range(k):
                cost[s][j] += step

        # After a jump, the new state is: chain `s` ends at new, the other at k.
        for s in (UPPER, LOWER):
            cost[s][k] = jump_cost[s]

        for j in range(k):
            if orientation(p[j], p[highest[j]], p[new]) > 0:
                highest[j] = new
            if orientation(p[j], p[lowest[j]], p[new]) < 0:
                lowest[j] = new
        highest[k] = lowest[k] = new

    # Close the polygon: both chains go to the last point.
    k, last = n - 2, n - 1
    best, best_s, best_j = inf, None, None
    for s in (UPPER, LOWER):
        other = 1 - s
        for j in range(k):
            if cost[s][j] < inf and allowed(other, j, last):
                c = cost[s][j] + edge(s, k, last) + edge(other, j, last)
                if c < best:
                    best, best_s, best_j = c, s, j

    # Walk back: points j+1..k are on chain s, then the chains switch roles.
    chains = [[], []]
    s, j = best_s, best_j
    while True:
        chains[s].extend(range(k, j, -1))
        if j == 0:
            break
        s, k, j = 1 - s, j, previous[s][j + 1]

    order = [0] + chains[LOWER][::-1] + [last] + chains[UPPER]
    return [p[i] for i in order]


def dp_in_direction(points, angle):
    """Run monotone_dp after rotating the points by the given angle (radians)."""
    # Integer direction (a, b): coordinates stay exact, the shape is only scaled.
    a = round(1000 * cos(angle))
    b = round(1000 * sin(angle))
    original = {(a * x + b * y, a * y - b * x): (x, y) for x, y in points}
    return [original[q] for q in monotone_dp(list(original))]


def rotated_dp(points, D=16):
    """Run monotone_dp in D equally spaced directions and return the best polygon."""
    if D < 1:
        raise ValueError("D must be at least 1")
    return min((dp_in_direction(points, pi * i / D) for i in range(D)), key=area)


def refined_dp(points, coarse=16, top=4, fine=4):
    """Coarse-to-fine search over the direction; coarse + top * fine DP runs (32).

    1. Coarse: try `coarse` equally spaced directions.
    2. Fine: around each of the `top` best ones, try `fine` more directions.
    """
    if coarse < 1 or top < 0 or fine < 0:
        raise ValueError("coarse must be at least 1, top and fine at least 0")
    step = pi / coarse
    results = []  # (area, angle, polygon)
    for i in range(coarse):
        polygon = dp_in_direction(points, i * step)
        results.append((area(polygon), i * step, polygon))
    results.sort(key=lambda r: r[0])

    best_area, _, best = results[0]
    for _, center, _ in results[:top]:
        for i in range(1, fine + 1):
            # Evenly spaced inside (center - step/2, center + step/2).
            polygon = dp_in_direction(points, center + step * (i / (fine + 1) - 0.5))
            if area(polygon) < best_area:
                best_area, best = area(polygon), polygon
    return best


if __name__ == "__main__":
    from geometry import generate

    pts = generate(20, seed=1)
    print("monotone_dp area:", area(monotone_dp(pts)))
    print("rotated_dp  area:", area(rotated_dp(pts)))
    print("refined_dp  area:", area(refined_dp(pts)))
