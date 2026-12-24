"""Functional tests of the heuristic (black box and white box).

Run the tests:     python3 -m unittest -v test_heuristic
Branch coverage:   python3 -m coverage run -m unittest test_heuristic
                   python3 -m coverage report -m      (settings: .coveragerc)
"""
import unittest
from itertools import permutations, product

from brute_force import brute_force
from geometry import area, generate, is_simple
from heuristic import monotone_dp, refined_dp, rotated_dp
from instances import instances


def smallest_monotone_area(points):
    """Slow reference: try every upper/lower assignment of the middle points."""
    p = sorted(points)
    best = None
    for sides in product((0, 1), repeat=len(p) - 2):
        upper = [q for q, s in zip(p[1:-1], sides) if s == 0]
        lower = [q for q, s in zip(p[1:-1], sides) if s == 1]
        polygon = [p[0]] + lower + [p[-1]] + upper[::-1]
        if is_simple(polygon) and (best is None or area(polygon) < best):
            best = area(polygon)
    return best


def optimal_area(points):
    first, *rest = points
    return min(area(t) for t in ([first, *r] for r in permutations(rest)) if is_simple(t))


class HeuristicTest(unittest.TestCase):
    def check_valid(self, points):
        for polygon in (monotone_dp(points), rotated_dp(points), refined_dp(points)):
            self.assertEqual(sorted(polygon), sorted(points))  # every point exactly once
            self.assertTrue(is_simple(polygon))

    # --- black box: special inputs ---
    def test_too_few_points(self):
        for points in ([], [(0, 0)], [(0, 0), (1, 1)]):
            with self.assertRaises(ValueError):
                refined_dp(points)

    def test_triangle(self):
        points = [(0, 0), (4, 0), (0, 3)]
        self.check_valid(points)
        self.assertEqual(area(refined_dp(points)), 6)

    def test_convex_position(self):
        # Only one simple polygon exists: the convex hull.
        points = [(0, 0), (4, 1), (6, 1), (10, 0)]
        self.check_valid(points)
        self.assertEqual(area(refined_dp(points)), 6)

    def test_one_interior_point(self):
        # Triangle of area 50; the best polygon cuts off its largest sub-triangle.
        points = [(0, 0), (10, 0), (0, 10), (2, 3)]
        self.check_valid(points)
        self.assertEqual(area(refined_dp(points)), optimal_area(points))

    def test_same_x(self):
        self.check_valid([(0, 0), (0, 5), (3, 1), (3, 7), (6, 2), (6, 4)])

    # --- random inputs ---
    def test_random_valid(self):
        for seed in range(200):
            with self.subTest(seed=seed):
                self.check_valid(generate(3 + seed % 40, seed))

    def test_dp_matches_slow_reference(self):
        # Small coordinates, so equal x values are common.
        for seed in range(500):
            points = generate(3 + seed % 8, seed, max_coord=12)
            with self.subTest(seed=seed):
                self.assertEqual(area(monotone_dp(points)), smallest_monotone_area(points))

    def test_not_below_optimum(self):
        for seed in range(30):
            points = generate(4 + seed % 4, seed)
            with self.subTest(seed=seed):
                best = optimal_area(points)
                # optimum <= refined <= rotated <= single direction
                self.assertGreaterEqual(area(refined_dp(points)), best)
                self.assertGreaterEqual(area(rotated_dp(points)), area(refined_dp(points)))
                self.assertGreaterEqual(area(monotone_dp(points)), area(rotated_dp(points)))

    def test_optimum_is_not_always_found(self):
        # Known limitation: the optimal polygon here is not monotone in any direction.
        points = [(8, 5), (6, 0), (5, 1), (1, 2), (0, 2), (7, 6)]
        self.check_valid(points)
        self.assertEqual(optimal_area(points), 8)
        self.assertGreater(area(refined_dp(points)), 8)

    def test_against_brute_force(self):
        for n in (4, 5, 6, 7):
            for seed, points in instances(n):
                with self.subTest(n=n, seed=seed):
                    _, best = brute_force(points)
                    self.assertEqual(best, optimal_area(points))
                    self.assertGreaterEqual(area(refined_dp(points)), best)

    def test_large(self):
        self.check_valid(generate(300, seed=1))

    # --- white box: branches that the tests above do not reach ---
    def test_invalid_parameters(self):
        points = [(0, 0), (4, 0), (0, 3)]
        with self.assertRaises(ValueError):
            rotated_dp(points, D=0)
        for bad in ({"coarse": 0}, {"top": -1}, {"fine": -1}):
            with self.assertRaises(ValueError):
                refined_dp(points, **bad)


if __name__ == "__main__":
    unittest.main()
