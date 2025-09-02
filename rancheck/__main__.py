import json, argparse
from .compare import compare
from .trec import run, judgments


def main():
    p = argparse.ArgumentParser(
        description="Diagnose query-level gains and regressions"
    )
    p.add_argument("qrels")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("-k", type=int, default=10)
    p.add_argument("--seed", type=int, default=12)
    p.add_argument("--resamples", type=int, default=2000)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true")
    mode.add_argument("--query")
    args = p.parse_args()
    try:
        r = compare(
            judgments(args.qrels),
            run(args.before),
            run(args.after),
            args.k,
            args.resamples,
            args.seed,
        )
        if args.json:
            print(json.dumps(r, indent=2, ensure_ascii=False))
        elif args.query is not None:
            detail = next((x for x in r["details"] if x["query"] == args.query), None)
            if not detail:
                raise ValueError("unknown query")
            print(json.dumps(detail, ensure_ascii=False, indent=2))
        else:
            print(
                "metric     before   after   delta      95% paired interval    Holm p     W/T/L"
            )
            for name, row in r["metrics"].items():
                lo, hi = row["interval"]
                print(
                    f"{name:10} {row['before']:.4f}  {row['after']:.4f} {row['change']:+.4f}      [{lo:+.4f}, {hi:+.4f}]     {row['holm']:.4f}     {row['wins']}/{row['ties']}/{row['losses']}"
                )
            for side, counts in r["diagnostics"].items():
                print(side, counts)
            print("NDCG regressions")
            for row in r["details"]:
                delta = row["delta"]["ndcg"]
                if delta < 0:
                    print(f"{delta:+.4f}", row["query"])
    except (OSError, ValueError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
