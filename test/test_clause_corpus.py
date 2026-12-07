"""Real issuer wordings through the terms parser (State Board t-midas-clauses and t-midas-lines, 2026-12-07).

60 card-agreement clauses (MID-GEM-13) and 40 statement lines (MID-GEM-14), each read as if it were pasted into a card's
'terms:' line. Two things are checked:
  1. no wording ever yields a number (APR, promo APR, minimum, due day, limit): prose must never become a false figure;
  2. the deferred-interest flag matches what the wording means (test/*.json "deferred", Claude's reading).
The parser is protected (any change needs Joseph's OK). Today it flags deferred interest only when the words 'deferred interest'
appear, so 11 wordings of the same trap are missed; they are held in KNOWN_GAPS and asserted as still missed, so this file
fails the day the parser learns them and the list must be emptied then. Report: docs/parser/2026-12-07-clause-test.md.
Run: python3 -m unittest discover -s test -p 'test_clause_corpus.py'   (the by-path form imports Python's own 'test' package)
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build  # noqa: E402

NUMBERS = ("apr", "promo_apr", "min_payment", "due_day", "credit_limit", "promo_end", "pi", "escrow", "draft", "principal")
KNOWN_GAPS = {("clauses", 17), ("clauses", 29), ("clauses", 31),
              ("lines", 7), ("lines", 12), ("lines", 16), ("lines", 17), ("lines", 25), ("lines", 26), ("lines", 34), ("lines", 40)}


def rows():
    for name, fname, field in (("clauses", "clause_corpus.json", "quote"), ("lines", "statement_lines.json", "line")):
        for r in json.load(open(os.path.join(HERE, fname), encoding="utf-8"))["rows"]:
            yield name, r, r[field]


class ClauseCorpus(unittest.TestCase):
    def test_counts(self):
        got = {}
        for name, _, _ in rows():
            got[name] = got.get(name, 0) + 1
        self.assertEqual(got, {"clauses": 60, "lines": 40})

    def test_no_prose_becomes_a_number(self):
        for name, r, text in rows():
            with self.subTest(set=name, n=r["n"]):
                out = build.parse_terms("terms: " + text)
                self.assertEqual([k for k in NUMBERS if k in out], [], text[:120])

    def test_deferred_interest_flag(self):
        for name, r, text in rows():
            with self.subTest(set=name, n=r["n"]):
                got = bool(build.parse_terms("terms: " + text).get("deferred_interest"))
                if (name, r["n"]) in KNOWN_GAPS:
                    self.assertNotEqual(got, r["deferred"], "now read right: remove it from KNOWN_GAPS")
                else:
                    self.assertEqual(got, r["deferred"], text[:120])


if __name__ == "__main__":
    unittest.main()
