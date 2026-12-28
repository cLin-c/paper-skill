import json
import unittest

from tools.verify_counts import compare, unique_keys


class AccuracyCountsTest(unittest.TestCase):
    def test_synthetic_revision_reverses_only_the_equal_group_difference(self):
        for correct, second, pooled, equal in (
            (165, "-2.50", "2.30", "0.50"),
            (161, "-4.50", "1.90", "-0.50"),
        ):
            with self.subTest(correct=correct):
                report = compare([
                    {"id": "甲", "n": 800, "a": 608, "b": 636},
                    {"id": "乙", "n": 200, "a": 170, "b": correct},
                ])
                self.assertEqual([r["b_minus_a_pp"] for r in report["groups"]], ["3.50", second])
                self.assertEqual(report["pooled"]["n"], 1000)
                self.assertEqual(report["pooled"]["b_minus_a_pp"], pooled)
                self.assertEqual(report["equal_group"]["b_minus_a_pp"], equal)

    def test_round_once_after_subtraction(self):
        for a, b, n, expected in ((2, 3, 32, "3.13"), (3, 2, 32, "-3.13"),
                                  (1, 2, 3, "33.33"), (1, 0, 30000, "0.00")):
            with self.subTest(a=a, b=b, n=n):
                result = compare([{"id": "X", "n": n, "a": a, "b": b}])
                self.assertEqual(result["pooled"]["b_minus_a_pp"], expected)

    def test_reject_ambiguous_groups_and_invalid_counts(self):
        row = {"id": "X", "n": 10, "a": 1, "b": 2}
        for data in ([], [row, dict(row, id=" X ")], [dict(row, id=" ")],
                     [dict(row, n=0, a=0, b=0)], [dict(row, b=11)], [dict(row, a=-1)],
                     [dict(row, a=True)], [dict(row, b=2.0)], [{"id": "X", "n": 10}]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                compare(data)

    def test_reject_duplicate_json_keys(self):
        with self.assertRaises(ValueError):
            json.loads('[{"id":"X","n":10,"a":1,"b":2,"b":3}]', object_pairs_hook=unique_keys)


if __name__ == "__main__":
    unittest.main()
