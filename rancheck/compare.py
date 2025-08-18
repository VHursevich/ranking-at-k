from statistics import mean
from math import log2
from ranking import score
from .inference import interval, permutation, holm


def explain(ids, grades, k):
    seen = set()
    rows = []
    for pos, doc in enumerate(ids[:k], 1):
        grade = grades.get(doc, 0)
        duplicate = doc in seen
        rows.append(
            dict(
                rank=pos,
                doc=doc,
                grade=grade,
                duplicate=duplicate,
                judged=doc in grades,
                gain=0 if duplicate else (2**grade - 1) / log2(pos + 1),
            )
        )
        seen.add(doc)
    result = score(ids, grades, k)
    relevant = {doc for doc, v in grades.items() if v}
    result["recall"] = len(seen & relevant) / len(relevant) if relevant else 0
    return dict(
        scores=result,
        slots=rows,
        unjudged=sum(not x["judged"] for x in rows),
        duplicates=sum(x["duplicate"] for x in rows),
        missing=k - len(rows),
    )


def compare(grades, baseline, candidate, k=10, repeats=2000, seed=12):
    if not grades:
        raise ValueError("empty pool")
    if (set(baseline) | set(candidate)) - set(grades):
        raise ValueError("unknown query outside judgment pool")
    records = []
    for q, g in sorted(grades.items()):
        a = explain(baseline.get(q, []), g, k)
        b = explain(candidate.get(q, []), g, k)
        delta = {m: b["scores"][m] - v for m, v in a["scores"].items()}
        records.append(dict(query=q, before=a, after=b, delta=delta))
    stats = {}
    for m in records[0]["delta"]:
        diffs = [r["delta"][m] for r in records]
        stats[m] = dict(
            before=mean(r["before"]["scores"][m] for r in records),
            after=mean(r["after"]["scores"][m] for r in records),
            change=mean(diffs),
            wins=sum(d > 0 for d in diffs),
            ties=diffs.count(0),
            losses=sum(d < 0 for d in diffs),
            interval=interval(diffs, repeats, seed),
            **permutation(diffs, repeats, seed),
        )
    for m, p in holm({m: v["p"] for m, v in stats.items()}).items():
        stats[m]["holm"] = p
    return dict(
        k=k,
        queries=len(records),
        seed=seed,
        resamples=repeats,
        metrics=stats,
        diagnostics={
            side: {
                key: sum(row[side][key] for row in records)
                for key in ("duplicates", "unjudged", "missing")
            }
            for side in ("before", "after")
        },
        details=sorted(records, key=lambda r: r["delta"]["ndcg"]),
    )
