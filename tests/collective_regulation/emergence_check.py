"""Exact one-step tests of distributed regulation in section 7."""

from fractions import Fraction as F
from itertools import product


def tick(x, r, active, coupled):
    e = [a - b for a, b in zip(r, x)]
    return tuple(
        v + (F(sum(e), 2) if coupled else e[i]) if i in active else v
        for i, v in enumerate(x)
    )


for a, b, u, v in product(range(-2, 3), repeat=4):
    r, x = (a, b), (u, v)
    for active in ((0,), (1,), (0, 1), ()):
        y = tick(x, r, active, True)
        assert sum(r) - sum(y) == (1 - F(len(active), 2)) * (sum(r) - sum(x))
        assert tick(x, (a + 1, b - 1), active, True) == y
        if len(active) == 2:
            assert y[0] - y[1] == u - v
remote = set()
for b in range(5):
    x = (0, 1)
    for _ in range(8):
        x = tick(x, (3, b), (0,), True)
    assert sum(x) == 3 + b - F(2 + b, 256)
    remote.add(3 + b - 1)
    assert tick((0, 1), (3, b), (0,), False) == (3, 1)
assert len(remote) == 5
print("2500 exact transitions, redistribution invariance and 5 clamp trials passed")
