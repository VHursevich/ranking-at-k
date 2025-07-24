from ranking import score
import unittest


class Evaluation(unittest.TestCase):
    def test_ideal(self):
        self.assertEqual(score("abc", dict(a=3, b=1), 2)["ndcg"], 1)

    def test_repeat(self):
        r = score("baaa", dict(a=3), 4)
        self.assertEqual(r["rr"], 0.5)
        self.assertEqual(r["precision"], 0.25)
        self.assertLess(r["ndcg"], 1)

    def test_empty(self):
        self.assertEqual(sum(score([], {}).values()), 0)
