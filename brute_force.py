"""Exact (brute force) algorithm for Minimum Area Polygonization."""
from itertools import permutations

from geometry import area, is_simple


def brute_force(points):
    """Try every order of the points; return (best polygon, its area)."""
    first = points[0]          # fixed: starting from another corner gives the same polygon
    best_polygon = None
    best_area = float("inf")

    for order in permutations(points[1:]):
        # A polygon read backwards is the same polygon, so try only one direction.
        if order[0] > order[-1]:
            continue

        polygon = [first] + list(order)
        current_area = area(polygon)

        # The area is cheap to compute, so check it before is_simple.
        if current_area < best_area and is_simple(polygon):
            best_polygon = polygon
            best_area = current_area

    return best_polygon, best_area


if __name__ == "__main__":
    A, B, C, D, E = (0, 0), (4, 0), (4, 4), (0, 4), (1, 2)
    polygon, best = brute_force([A, B, C, D, E])
    print("Best polygon:", polygon)
    print("Area:", best)       # expected: 10.0
