"""Finite deterministic examples for section 6 of GoalDynamics.md."""

from itertools import combinations, product


def sign(x):
    return (x > 0) - (x < 0)


def run(kind, start, reference, bias=0, cut=False, horizon=12):
    y = start
    path = [y]
    for _ in range(horizon):
        if kind == "passive":
            delta = sign(3 - y)
        else:
            target = 3 if kind == "fixed" else reference
            delta = 0 if cut else sign(target - (y + bias))
        y += delta
        path.append(y)
    return tuple(path)


kinds = ("passive", "fixed", "variable")
for start in range(7):
    assert len({run(k, start, 3) for k in kinds}) == 1
    for r, b in product((2, 3, 4), (-1, 0, 1)):
        for k, end in zip(kinds, (3, 3 - b, r - b)):
            assert run(k, start, r, b)[-2:] == (end, end)
            assert run(k, start, r, b, True)[-1] == (3 if k == "passive" else start)
print("Matched baselines, sensor biases, reference changes and cuts passed")


def minimum_probes(targets, probes):
    for n in range(len(probes) + 1):
        for subset in combinations(probes, n):
            if len({tuple(sign(r - y) for y in subset) for r in targets}) == len(
                targets
            ):
                return n
    return None


def depth(m):
    if m <= 1:
        return 0
    return 1 + min(max(depth(i), depth(m - 1 - i)) for i in range(m))


for m in range(1, 13):
    assert minimum_probes(range(m), range(m)) == m // 2
    assert depth(m) == m.bit_length() - 1
print("Optimal fixed and adaptive probes passed for 1 through 12 targets")

# A replicated bit is accessible from either copy on natural states.
# A single inconsistent state distinguishes the two causal hypotheses.
for a, b in product(range(2), repeat=2):
    assert (sign(2 + 2 * a - 3) == sign(2 + 2 * b - 3)) == (a == b)
print("Redundant internal reference example passed")
