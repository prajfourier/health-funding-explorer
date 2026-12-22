import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fetch_awards import normalize_award, finite_number

class TestAwardNormalization(unittest.TestCase):
    def test_missing_is_not_zero(self):
        self.assertIsNone(normalize_award({"id":"G1"})["amount_usd"])
        self.assertEqual(normalize_award({"id":"G1","amount_usd":0})["amount_usd"],0)
    def test_recipient_country_has_priority(self):
        row=normalize_award({"recipient_countries":[{"country_code":"NP"}],"institution_awarded":[{"country_code":"US"}]})
        self.assertEqual(row["country"],"NP")
        self.assertEqual(row["country_basis"],"Award recipient geography")
    def test_multiple_not_double_counted(self):
        row=normalize_award({"institution_awarded":[{"country_code":"NP"},{"country_code":"IN"},{"country_code":"NP"}]})
        self.assertEqual(row["country"],"Multiple")
    def test_subaward_flag(self):
        self.assertTrue(normalize_award({"parent_awards":[{"relationship":"sub_award"}]})["child_award"])
    def test_missing_topic(self):
        self.assertIsNone(normalize_award({"primary_topic":None})["topic"])
    def test_nonfinite_invalid(self):
        self.assertIsNone(finite_number(float("nan")))
        self.assertIsNone(finite_number("100"))

if __name__ == "__main__":
    unittest.main()
