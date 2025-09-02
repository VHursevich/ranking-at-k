# Which queries got worse?

Both search runs retrieve every relevant document in the top three. The second ranks the useful documents higher on four queries, ties on one and gets one worse.

~~~sh
python3 -m rancheck example/qrels example/lexical.run example/expanded.run -k 3
python3 -m rancheck example/qrels example/lexical.run example/expanded.run -k 3 --query thermometer
~~~

On **thermometer**, the first run returns ice, forest, shelf in decreasing relevance. The second puts shelf first. That costs 0.3557 NDCG even though recall remains perfect.

The six-query fixture has a mean NDCG change of +0.1775. Its paired 95% bootstrap interval runs from roughly −0.052 to +0.394. This is too little evidence to call a winner. One newly retrieved document also lacks a judgment.

## File conventions

One whitespace-delimited record per line. Use a single run tag per file. Explicit ranks govern order, so a score tie never triggers an implicit re-sort.

~~~text
# judgments
thermometer 0 ice 3
# run
thermometer Q0 ice 1 9 lexical
~~~

Grades range from 0 to 4. The judgment pool fixes the query set for both runs. A missing query gets an empty list. Unknown queries, duplicate judgments, repeated ranks and rank gaps are errors. An unjudged item earns zero. Duplicate documents consume positions but only the first occurrence earns credit. Precision divides by k even for short lists. Recall is zero when no positives are known.

## Reading the comparison

Use --json for all queries in order of NDCG change, discounted gain by position, duplicate and unjudged flags, query counts and test settings. The built-in score function remains available in ranking.py.

* Every metric uses the mean across queries. The bootstrap samples whole pairs of query results with replacement. Defaults are 2,000 resamples and seed 12.
* Under the null that the two run labels are exchangeable within independent query pairs, a two-sided randomization test flips signs on the paired differences. At most 16 nonzero differences are enumerated exactly. Larger pools use random flips with a plus-one correction.
* Holm adjustment covers the four reported metrics at this one k. The intervals themselves are unadjusted. Related queries from a single session can violate independence.

Python 3.10+ and the standard library. Run `python3 -m unittest` to check file boundaries, exact probabilities, per-slot gains and the worked comparison.
