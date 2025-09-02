from rancheck.inference import permutation, holm, interval
from rancheck.compare import compare, explain
from rancheck.trec import judgments, run
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class Runs(unittest.TestCase):
    def test_demo(self):
        r = compare(
            judgments("example/qrels"),
            run("example/lexical.run"),
            run("example/expanded.run"),
            3,
        )
        self.assertEqual(r["metrics"]["ndcg"]["losses"], 1)
        self.assertEqual(r["details"][0]["query"], "thermometer")
        self.assertLess(r["metrics"]["ndcg"]["interval"][0], 0)
        self.assertAlmostEqual(r["metrics"]["ndcg"]["holm"], 0.75)

    def test_omissions(self):
        r = compare({"q": {"one": 4}}, {"q": ["one"]}, {}, 3, 100)
        self.assertEqual(r["diagnostics"]["after"]["missing"], 3)
        self.assertEqual(r["metrics"]["ndcg"]["change"], -1)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            compare({"q": {}}, {}, {"z": []})

    def test_slot(self):
        result = explain(["a", "a", "b"], {"a": 2}, 3)
        self.assertEqual(result["slots"][1]["gain"], 0)
        self.assertEqual(result["unjudged"], 1)
        self.assertEqual(result["duplicates"], 1)

    def test_input_order(self):
        with TemporaryDirectory() as d:
            f = Path(d) / "run"
            f.write_text("x Q0 a 2 5 run\nx Q0 b 1 4 run\n")
            self.assertEqual(run(f), {"x": ["b", "a"]})
            f.write_text("x Q0 a 2 5 run\n")
            with self.assertRaises(ValueError):
                run(f)
            f.write_text("x 0 doc 4\nx 0 doc 2\n")
            with self.assertRaises(ValueError):
                judgments(f)

    def test_exact(self):
        self.assertEqual(permutation([1, 1, 1, 0], 500, 2)["p"], 0.25)
        self.assertEqual(permutation([0, 0], 500, 2)["p"], 1)

    def test_random(self):
        p = permutation([0.2] * 20, 1000, 1)
        self.assertFalse(p["exact"])
        self.assertGreater(p["p"], 0)
        self.assertEqual(p, permutation([0.2] * 20, 1000, 1))

    def test_interval(self):
        self.assertEqual(interval([1, 1, 1], 100, 2), [1, 1])

    def test_holm(self):
        r = holm(dict(a=0.04, b=0.01, c=0.05))
        self.assertEqual(r, dict(a=0.08, b=0.03, c=0.08))
