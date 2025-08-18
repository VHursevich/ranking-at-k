"""Uncertainty for paired per-query differences. The sampling unit is a query."""

from itertools import product
from random import Random
from math import fsum


def interval(values, repeats, seed):
    if not values or repeats < 100:
        raise ValueError("need queries and at least 100 resamples")
    r = Random(seed)
    n = len(values)
    samples = sorted(fsum(r.choices(values, k=n)) / n for _ in range(repeats))
    return [samples[int((repeats - 1) * p)] for p in (0.025, 0.975)]


def permutation(values, repeats, seed):
    # Tied queries contribute no signal under either sign.
    diffs = [v for v in values if v]
    observed = abs(fsum(diffs))
    if len(diffs) <= 16:
        signs = product((-1, 1), repeat=len(diffs))
        correction = 0
        n = 2 ** len(diffs)
    else:
        r = Random(seed)
        signs = (r.choices((-1, 1), k=len(diffs)) for _ in range(repeats))
        correction = 1
        n = repeats
    extreme = sum(
        abs(fsum(s * v for s, v in zip(row, diffs))) >= observed - 1e-12
        for row in signs
    )
    return dict(
        p=(extreme + correction) / (n + correction), exact=not correction, assignments=n
    )


def holm(pvalues):
    """Step-down adjustment across the metrics reported together."""
    adjusted = {}
    maximum = 0
    for index, key in enumerate(sorted(pvalues, key=pvalues.get)):
        maximum = max(maximum, min(1, pvalues[key] * (len(pvalues) - index)))
        adjusted[key] = maximum
    return adjusted
