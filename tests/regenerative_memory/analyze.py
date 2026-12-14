"""Run with Python 3.10+. Published percentages treated as rounded to nearest point."""

import csv
import math
from itertools import product
from pathlib import Path


def lower(k, n, alpha):
    """One-sided exact binomial lower confidence limit via tail inversion."""
    if not k:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        x = (lo + hi) / 2
        tail = math.fsum(
            math.comb(n, j) * x**j * (1 - x) ** (n - j) for j in range(k, n + 1)
        )
        if tail < alpha:
            lo = x
        else:
            hi = x
    return lo


def compatible(percent, n):
    return [i for i in range(n + 1) if abs(100 * i - percent * n) * 2 <= n]


def evaluate(k, n, r=67, m=102, q=1, l=100, alpha=0.05):
    # Simultaneously bound both sides of p, lower r and upper q.
    a = alpha / 4
    w = min(lower(k, n, a), lower(n - k, n, a))
    d = lower(r, m, a)
    u = 1 - lower(l - q, l, a)
    return w, d, u, w * d - u, d - u / w if w else -math.inf


if __name__ == "__main__":
    with Path(__file__).with_name("counts.csv").open() as f:
        rows = {s["id"]: (int(s["dh_percent"]), int(s["n"])) for s in csv.DictReader(f)}
    ks = {key: compatible(*v) for key, v in rows.items()}
    print("Compatible DH counts", ks)
    assert ks == {"C": [35, 36], "D": [100], "Q": [1], "R": [67], "S": [8]}
    assert abs(lower(100, 100, 0.05) - 0.05**0.01) < 1e-12
    assert abs(lower(1, 100, 0.05) - (1 - 0.95**0.01)) < 1e-12
    d = ks["R"][0] / rows["R"][1]
    for k, n in [(v, rows["C"][1]) for v in ks["C"]] + [(ks["S"][0], 30), (7, 30)]:
        p = k / n
        print(
            f"{k}/{n}: floor {p * d:.6f}, gap {p * d - 0.01:.6f}, minimum channel difference {d - 0.01 / p:.6f}"
        )
        for a in [0.05, 0.01]:
            print(
                "alpha",
                a,
                "w_low d_low q_high gap_low diff_low",
                *(round(x, 6) for x in evaluate(k, n, alpha=a)),
            )
    print("critical baseline and critical D rate", 0.01 / d, 0.01 / (35 / 155))
    # Uniform absolute perturbation needed on p, d and q to reverse the inequality
    p = 35 / 155
    t = (1 + p + d - math.sqrt((1 + p + d) ** 2 - 4 * (p * d - 0.01))) / 2
    assert abs((p - t) * (d - t) - (0.01 + t)) < 1e-12
    print("uniform point-estimate tolerance", t)
    # Shared odds multiplier fits three proportions and predicts the fourth baseline
    mult = (0.01 / 0.99) / (p / (1 - p))
    pd = d / (d + (1 - d) * mult)
    print(
        "common odds multiplier, fitted baseline D, probability 100/100",
        round(mult, 9),
        round(pd, 9),
        round(pd**100, 9),
    )
    # Exhaustively check the inequality on a coarse grid of distinct channels.
    for p, pd, a, b, c, e in product([0, 0.25, 0.5, 0.75, 1], repeat=6):
        q = p * a + (1 - p) * b
        r = pd * c + (1 - pd) * e
        assert q >= min(p, 1 - p) * (r - max(abs(a - c), abs(b - e)))
    for k, n in [(35, 155), (36, 155), (7, 30), (8, 30)]:
        for r in [66, 67]:
            print(
                k,
                n,
                r,
                "gap and difference limits",
                tuple(round(v, 9) for v in evaluate(k, n, r)[-2:]),
            )
    # Prespecified threshold check from PLAN, restricted to the observed S3 counts
    for k in [7, 8]:
        print(
            "S3 fixed-threshold tail",
            k,
            math.fsum(
                math.comb(30, i) * (0.01 / d) ** i * (1 - 0.01 / d) ** (30 - i)
                for i in range(k, 31)
            ),
        )
