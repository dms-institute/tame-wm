"""Exact cue costs on the six-site example from section 9."""

import sys
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "iterated_dynamics"))
from motifs_check import erode, flip, refine

states = list(product((0, 1), repeat=6))
labels, _ = refine(states, [erode, flip], sum)
# A question asks for the final count after a word. Enumerate all distinct
# answer functions by prefixing operations until the function set stabilizes.
idx = {x: i for i, x in enumerate(states)}
words = {tuple(map(sum, states)): ""}
todo = list(words)
for answers in todo:
    for op, f in [("E", erode), ("C", flip)]:
        new = tuple(answers[idx[f(x)]] for x in states)
        if new not in words:
            words[new] = op + words[answers]
            todo.append(new)
signatures = {x: tuple(a[idx[x]] for a in words) for x in states}
for x, y in product(states, repeat=2):
    assert (signatures[x] == signatures[y]) == (labels[x] == labels[y])
for n in range(7):
    xs = [x for x in states if sum(x) == n]
    classes = {signatures[x] for x in xs}
    known = max(len({s[j] for s in classes}) for j in range(len(words)))
    print(
        "count, raw, unknown question, known question:", n, len(xs), len(classes), known
    )
print("distinct answer functions", len(words))
for k in range(7):
    panels = [
        p
        for p in combinations(range(6), k)
        if len({(sum(x), tuple(x[j] for j in p)) for x in states})
        == len({(sum(x), tuple(x[j] for j in p), labels[x]) for x in states})
    ]
    if panels:
        print("minimum fixed site cues", k)
        break


def seed(x):
    return sum(erode(flip(x) if sum(x) < 3 else x))


decoder = {}
for x in states:
    key = sum(x), seed(x)
    decoder.setdefault(key, x)
    assert signatures[decoder[key]] == signatures[x]
assert len(decoder) == 12 and len(words) == 50 and k == 5
assert [len({seed(x) for x in states if sum(x) == n}) for n in range(7)] == [
    1,
    1,
    3,
    2,
    3,
    1,
    1,
]
print(
    "One stored trace plus count reconstructs all 64 states up to predictive equivalence."
)
