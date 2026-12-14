"""Exhaustive checks for GoalDynamics.md. Bit masks represent sets of situations."""

from itertools import combinations, permutations, product
from math import ceil, inf, log2


def costs(menu, n):
    reachable = {0: 0}
    for col in menu:
        for mask, count in list(reachable.items()):
            union = mask | col
            reachable[union] = min(reachable.get(union, inf), count + 1)
    return {
        y: min((v for m, v in reachable.items() if m & y == y), default=inf)
        for y in range(1, 1 << n)
    }


def bits(k):
    return inf if k == inf else ceil(log2(k))


menus = {p: costs(p, 3) for size in range(8) for p in combinations(range(1, 8), size)}
pairs = 0
for p, a in menus.items():
    if not p:
        continue
    feasible = [y for y in a if a[y] < inf]
    for b in menus.values():
        r = max(b[y] for y in p)
        assert r == max(b[y] / a[y] for y in feasible)
        assert bits(r) == max(bits(b[y]) - bits(a[y]) for y in feasible)
        pairs += 1
print("Menu pairs checked:", pairs)


def search(groups, t):
    choices = [
        [sum(1 << i for i in plan) for plan in combinations(g, min(t, len(g)))]
        for g in groups
    ]
    return costs({sum(c) for c in product(*choices)}, 8)[255]


for t in range(1, 9):
    for groups in [
        [range(8)],
        [range(i, i + 2) for i in range(0, 8, 2)],
        [range(3), range(3, 8)],
    ]:
        assert search(groups, t) == ceil(max(map(len, groups)) / t)
print("Search deadlines and cue partitions checked:", 24)


def sorted_after(x, plan):
    a = list(x)
    for i in plan:
        a[i : i + 2] = sorted(a[i : i + 2])
    return a == [1, 2, 3]


for t, expected in enumerate([(inf, inf), (inf, inf), (2, inf), (1, 1)]):
    menu = [
        sum(1 << j for j, x in enumerate(permutations((1, 2, 3))) if sorted_after(x, p))
        for p in product(range(2), repeat=t)
    ]
    k = costs(menu, 6)
    assert (k[31], k[63]) == expected
print("Sorting families checked at deadlines 0 through 3")
