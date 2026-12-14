"""Independent exact check. Run with Python 3.10+ from any directory."""

import csv
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path


def hg(n, k, m):
    return {
        i: F(comb(k, i) * comb(n - k, m - i), comb(n, m))
        for i in range(max(0, m + k - n), min(k, m) + 1)
    }


def bound(n, k, m, r, l, q):
    # Match every unit of the smaller sample to a random distinct member of the larger.
    if n > m:
        n, k, m, r = m, r, n, k
    p = F(0)
    for j, mass in hg(m, r, k).items():
        p += mass * sum(v for i, v in hg(n + l, j + q, n).items() if i >= j)
    return min(1, 2 * p)


def test(n, k, m, r, l, q):
    return max(bound(n, h, m, r, l, q) for h in (k, n - k))


def binom(n, p, k):
    return comb(n, k) * p**k * (1 - p) ** (n - k)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    with (root / "counts.csv").open() as f:
        rows = {s["id"]: (int(s["n"]), int(s["dh_percent"])) for s in csv.DictReader(f)}

    def read(key):
        n, p = rows[key]
        return n, [k for k in range(n + 1) if abs(F(k * 100, n) - p) <= F(1, 2)]

    for key in ["C", "S"]:
        n, ks = read(key)
        m, rs = read("R")
        l, [q] = read("Q")
        for k, r in product(ks + ([7] if key == "S" else []), rs + [66]):
            print(
                key,
                k,
                r,
                "floor",
                float(F(k * r, n * m)),
                "p bound",
                float(test(n, k, m, r, l, q)),
            )
    # Exact small-sample null calibration at all attainable thresholds.
    for n, m in [(3, 4), (4, 3)]:
        l = 4
        outcomes = list(product(range(n + 1), range(m + 1), range(l + 1)))
        stats = [test(n, k, m, r, l, q) for k, r, q in outcomes]
        for p, d in product([F(i, 4) for i in range(5)], repeat=2):
            b = min(p, 1 - p) * d
            dist = {}
            for s, (k, r, q) in zip(stats, outcomes):
                dist[s] = dist.get(s, 0) + binom(n, p, k) * binom(m, d, r) * binom(
                    l, b, q
                )
            assert sum(dist.values()) == 1
            assert all(sum(v for s, v in dist.items() if s <= a) <= a for a in dist)
    print("Exact calibration checks passed.")
