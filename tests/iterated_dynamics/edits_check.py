"""Finite edit closure and side-information bounds for section 10."""

from itertools import combinations, product
from math import factorial

from motifs_check import quotient, refine, same


def audit_edits():
    states = tuple(range(4))
    observe = (0, 0, 0, 1).__getitem__
    total = valid = 0
    for table in product(states, repeat=4):
        step = table.__getitem__
        labels, sizes = refine(states, [step], observe)
        descends = len({observe(step(i)) for i in states[:3]}) == 1
        assert descends == (sizes == [2])
        traces = {}
        for i in states:
            j = i
            trace = []
            for _ in states:
                trace.append(observe(j))
                j = step(j)
            traces[i] = tuple(trace)
        assert same(labels, traces)
        quotient(labels, [step])
        total += 1
        valid += descends
    assert (total, valid) == (256, 112)
    print("Single-edit tables:", total, "descend:", valid)
    chain = (1, 2, 3, 3).__getitem__
    assert refine(states, [chain], observe)[1] == [2, 3, 4]


def audit_matching(n):
    edges = tuple(product(range(n), repeat=2))
    states = [
        frozenset(s)
        for s in combinations(edges, n)
        if len({a for a, b in s}) == len({b for a, b in s}) == n
    ]
    assert len(states) == factorial(n)
    for edits, expected in [
        ([lambda p, e=e: p - {e} for e in edges], factorial(n)),
        ([lambda p, i=i: frozenset(e for e in p if e[0] != i) for i in range(n)], 1),
    ]:
        reachable = set(states)
        for edit in edits:
            reachable.update(edit(p) for p in tuple(reachable))
        labels, sizes = refine(reachable, edits, len)
        quotient(labels, edits)
        classes = {labels[p] for p in states}
        assert len(classes) == expected
        key = (lambda p: p) if expected > 1 else (lambda p: frozenset(a for a, b in p))
        assert same(labels, {p: key(p) for p in reachable})
        print(
            n,
            "channels, reachable partition sizes",
            sizes,
            "initial classes",
            len(classes),
        )


if __name__ == "__main__":
    audit_edits()
    for n in range(2, 5):
        audit_matching(n)
