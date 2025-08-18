from collections import defaultdict
from math import isfinite


def fields(path, n):
    with open(path, encoding="utf-8-sig") as file:
        for i, line in enumerate(file, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split()
            if len(parts) != n:
                raise ValueError(f"{path}:{i} expected {n} fields")
            yield parts


def judgments(path):
    result = defaultdict(dict)
    for query, _, doc, grade in fields(path, 4):
        if doc in result[query] or not 0 <= int(grade) <= 4:
            raise ValueError(f"duplicate judgment or invalid grade for {query}/{doc}")
        result[query][doc] = int(grade)
    if not result:
        raise ValueError("empty judgments")
    return dict(result)


def run(path):
    queries = defaultdict(dict)
    names = set()
    for query, _, doc, rank, score, name in fields(path, 6):
        names.add(name)
        rank = int(rank)
        if rank < 1 or rank in queries[query] or not isfinite(float(score)):
            raise ValueError(f"invalid rank or score for {query}/{doc}")
        queries[query][rank] = doc
    if len(names) > 1:
        raise ValueError("one run tag per file")
    result = {}
    for query, items in queries.items():
        if max(items) != len(items):
            raise ValueError(f"non-contiguous ranks for {query}")
        result[query] = [items[i + 1] for i in range(len(items))]
    return result
