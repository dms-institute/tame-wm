"""Exact promotion on binary rings. No external packages."""

from itertools import product


def refine(states, rules, observe):
    labels = {x: observe(x) for x in states}
    sizes = [len(set(labels.values()))]
    while True:
        ids = {}
        nxt = {}
        for x in states:
            sig = labels[x], tuple(labels[f(x)] for f in rules)
            nxt[x] = ids.setdefault(sig, len(ids))
        if len(ids) == sizes[-1]:
            return nxt, sizes
        sizes.append(len(ids))
        labels = nxt


def erode(x):
    return tuple(x[i - 1] & v & x[(i + 1) % len(x)] for i, v in enumerate(x))


def flip(x):
    return tuple(1 - v for v in x)


def quotient(labels, rules):
    maps = []
    for f in rules:
        table = {}
        for x, b in labels.items():
            assert table.setdefault(b, labels[f(x)]) == labels[f(x)]
        maps.append(table.__getitem__)
    return maps


def same(a, b):
    return all((a[x] == a[y]) == (b[x] == b[y]) for x in a for y in a)


if __name__ == "__main__":
    states = list(product((0, 1), repeat=6))
    rules = [erode, flip]
    first, sizes = refine(states, rules, sum)
    print("count with erosion and flip", sizes)
    lifted = quotient(first, rules)
    blocks = sorted(set(first.values()))
    counts = {first[x]: sum(x) for x in states}
    for k in (1, 2):
        obs = lambda x: bool(sum(x))
        second, sizes2 = refine(blocks, lifted[:k], lambda b: bool(counts[b]))
        direct, sizes3 = refine(states, rules[:k], obs)
        assert same(direct, {x: second[first[x]] for x in states})
        quotient(second, lifted[:k])
        print("nonempty, rules", k, sizes2, sizes3)
    assert sizes == [7, 10, 12] and sizes2 == [2, 4, 7, 8, 9, 10]
    x, y = [tuple(map(int, s)) for s in ("000011", "000101")]
    assert all(sum(f(x)) == sum(f(y)) for f in rules)
    assert (sum(erode(flip(x))), sum(erode(flip(y)))) == (2, 1)
    rotate = lambda x: x[1:] + x[:1]
    ops = [lambda x: x, rotate, flip]
    effects = quotient(first, ops)
    signature = lambda i: tuple(effects[i](b) for b in blocks)
    edit = lambda i: (0, 2, 2)[i]
    meta, sequence = refine(range(3), [edit], signature)
    assert sequence == [2, 3]
    quotient(meta, [edit])
    print("rule effects under editing", sequence)
    mean = lambda x: (x[0] + x[1]) / 2
    a, b = (2, 0), (1, 1)
    cut = lambda x: tuple(v / 2 + 0.75 * (v / 2) / (1 + abs(v / 2)) for v in x)
    assert mean(a) == mean(b) and mean(cut(a)) == 0.6875 and mean(cut(b)) == 0.75
