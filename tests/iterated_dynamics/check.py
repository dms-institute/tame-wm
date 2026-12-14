from functools import reduce
from itertools import combinations, product
from operator import or_


def minimum(n):
    words = list(product(range(3), repeat=n))
    masks = [
        sum(1 << i for i, x in enumerate(words) if all(a != b for a, b in zip(x, y)))
        for y in words
    ]
    for k in range((3**n + 2**n - 1) // 2**n, len(words) + 1):
        # Relabel each coordinate so the first codeword is all zeros.
        for rest in combinations(range(1, len(words)), k - 1):
            if reduce(or_, (masks[i] for i in rest), masks[0]) == (1 << len(words)) - 1:
                return k, [words[i] for i in (0, *rest)]


if __name__ == "__main__":
    for n in range(1, 4):
        count, witness = minimum(n)
        assert count == (2, 3, 5)[n - 1]
        print(n, count, witness)
