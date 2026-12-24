"""The shared random instances of our experiments.

Always take the points from here, so both of us (brute force and heuristic)
work on exactly the same inputs. Check your copy with: python3 instances.py
"""
import hashlib

from geometry import generate

BASE_SEED = 0
QUALITY_SIZES = range(4, 11)  # n = 4..10, brute force is too slow after that
QUALITY_COUNT = 30            # instances per n


def instances(n, count=QUALITY_COUNT):
    """Yield (seed, points) for `count` random instances of size n."""
    for seed in range(BASE_SEED, BASE_SEED + count):
        yield seed, generate(n, seed)


def fingerprint():
    """Short code of all quality instances; equal codes mean equal points."""
    data = [list(instances(n)) for n in QUALITY_SIZES]
    return hashlib.sha256(repr(data).encode()).hexdigest()[:12]


EXPECTED = "d0e745d720aa"

if __name__ == "__main__":
    print("fingerprint:", fingerprint())
    print("OK, same points" if fingerprint() == EXPECTED else "DIFFERENT POINTS! Check geometry.py")
