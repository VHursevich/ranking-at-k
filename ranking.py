from math import log2
from itertools import islice


def score(results, grades, k=10):
    if type(k) is not int or k < 1:
        raise ValueError("k must be positive")
    if any(type(g) is not int or not 0 <= g <= 4 for g in grades.values()):
        raise ValueError("expected grades 0..4")

    def gain(seq):
        return sum((2**g - 1) / log2(i + 2) for i, g in enumerate(seq))

    seen = set()
    values = []
    for item in islice(results, k):
        values.append(0 if item in seen else grades.get(item, 0))
        seen.add(item)
    ideal = gain(sorted(grades.values(), reverse=True)[:k])
    return {
        "precision": sum(g > 0 for g in values) / k,
        "rr": next((1 / i for i, g in enumerate(values, 1) if g), 0),
        "ndcg": gain(values) / ideal if ideal else 0,
    }
