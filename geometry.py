"""Shared helper functions. A point is an (x, y) tuple with integer coordinates.

Assumption: no duplicate points and no three points on the same line.
generate() always produces inputs that satisfy this.
"""
import random
from math import gcd


def orientation(a, b, c):
    """> 0 if c is to the left of the direction a -> b, < 0 if right, 0 if collinear."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segments_cross(a, b, c, d):
    """True if segment ab crosses segment cd (four different points)."""
    c_and_d_on_different_sides = (orientation(a, b, c) > 0) != (orientation(a, b, d) > 0)
    a_and_b_on_different_sides = (orientation(c, d, a) > 0) != (orientation(c, d, b) > 0)
    return c_and_d_on_different_sides and a_and_b_on_different_sides


def is_simple(polygon):
    """True if no two edges of the polygon cross each other."""
    n = len(polygon)
    for i in range(n):
        for j in range(i + 1, n):
            # Neighbouring edges share a corner, so they are not checked.
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            a, b = polygon[i], polygon[(i + 1) % n]
            c, d = polygon[j], polygon[(j + 1) % n]
            if segments_cross(a, b, c, d):
                return False
    return True


def area(polygon):
    """Area of a simple polygon (shoelace formula)."""
    n = len(polygon)
    total = 0
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def direction(p, q):
    """Direction of the line pq in simplest form; the same for p->q and q->p."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    g = gcd(dx, dy)
    dx, dy = dx // g, dy // g
    if dx < 0 or (dx == 0 and dy < 0):
        dx, dy = -dx, -dy
    return dx, dy


def generate(n, seed=None, max_coord=1_000_000):
    """Return n random points: no duplicates, no three on the same line."""
    rng = random.Random(seed)
    points = []
    while len(points) < n:
        p = (rng.randint(0, max_coord), rng.randint(0, max_coord))
        if p in points:
            continue
        # If two old points are in the same direction from p, the three are collinear.
        directions = {direction(p, q) for q in points}
        if len(directions) == len(points):
            points.append(p)
    return points
