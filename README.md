# Ranking at k

The second copy of an already retrieved item consumes a slot and earns zero gain. This matters when comparing search results before and after deduplication.

```python
from ranking import score
print(score(["a", "a", "b"], {"a": 3, "b": 1}, 3))
```

The returned dictionary contains precision at k, reciprocal rank and normalized discounted cumulative gain. Grades are integers from 0 to 4. Missing judgments count as zero. Precision always uses k as the denominator, even for short lists.

Run `python3 -m unittest` for reference rankings.
