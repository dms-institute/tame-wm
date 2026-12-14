"""Section 8. Exact algebraic checks and floating point convergence trials."""

from fractions import Fraction as Q
from itertools import product
from math import isclose


def sat(v):
    return v / (1 + abs(v))


def select(z, g, link=True):
    a, b = z
    return (
        a / 2 + g * sat((a + (b if link else 0)) / 2),
        b / 2 + g * sat((b + (a if link else 0)) / 2),
    )


def regulate(x, z, live=(True, True)):
    e = 3 + z[0] - x[0] + 7 + z[1] - x[1]
    return tuple(v + e / 2 if on else v for v, on in zip(x, live))


grid = [Q(i, 4) for i in range(-8, 9)]
for a, b, g in product(grid, grid, [Q(1, 4), Q(1, 2), Q(3, 4), Q(1)]):
    u, v = select((a, b), g)
    m = (a + b) / 2
    assert u - v == (a - b) / 2 and (u + v) / 2 == m / 2 + g * sat(m)
    if m:
        bound = max(0, 2 * g - 1)
        assert min(abs(m), bound) <= abs((u + v) / 2) <= max(abs(m), bound)
        assert (u + v) * m > 0
print("1156 exact mode checks passed")
for a, b in product(grid, repeat=2):
    for link in [False, True]:
        z = (float(a), float(b))
        for _ in range(250):
            z = select(z, 0.75, link)
        target = 0.5 * ((a + b > 0) - (a + b < 0)) if link else 0
        assert all(isclose(v, target, abs_tol=1e-12) for v in z)
print("578 convergence trials passed")
for s in [-1, 1]:
    z = (Q(s, 2),) * 2
    assert select(z, Q(3, 4)) == z
    for x in product(grid, repeat=2):
        assert sum(regulate(x, z)) == 10 + s
        y = regulate(x, z, (True, False))
        assert 10 + s - sum(y) == (10 + s - sum(x)) / 2
    assert sum(regulate((3, 7), z)) == 10 + s
    assert select((z[0] - s, z[1]), Q(3, 4)) == (Q(-s, 4), Q(s, 4))
print("578 recovery and clamp cases, opposite references and threshold ties passed")
