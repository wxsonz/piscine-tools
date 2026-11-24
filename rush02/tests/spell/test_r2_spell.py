"""rush02 spell/ behaviours."""

import os
import unittest

from spell import (spell_diagnose, spell_load_bank, spell_make_bank,
                   spell_mistakes, spell_number, spell_parse_dict,
                   spell_split)
from spell.spell_mistakes import spell_mistaken

TOOL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "tool")
with open(os.path.join(TOOL, "numbers.dict"), encoding="utf-8") as _fh:
    TEXT = _fh.read()
WORDS = spell_parse_dict(TEXT)["entries"]
NUMBERS = ["0", "7", "11", "20", "100", "110", "342", "1000", "12345",
           "1000042", "2040", "12000000", "4294967338", "18446744073709551658",
           "36893488147419103274"]


def say(number):
    return spell_number(number, WORDS)


def cases_of(mistake_id):
    made = []
    for number in NUMBERS:
        case = {"id": number, "number": number, "entries": WORDS, "as": None,
                "expected": say(number)}
        case["got"] = case["expected"]
        if mistake_id:
            case["got"] = spell_mistaken(mistake_id, case, WORDS) or ""
        made.append(case)
    return made


class TestSpell(unittest.TestCase):
    def test_b1_subject_examples(self):
        self.assertEqual(say("42"), "forty two")
        self.assertEqual(say("0"), "zero")
        self.assertEqual(say("100000"), "one hundred thousand")

    def test_b2_empty_groups(self):
        self.assertEqual(say("1000042"), "one million forty two")
        self.assertEqual(say("1000000"), "one million")
        self.assertEqual(say("000"), "zero")
        self.assertEqual(say("007"), "seven")
        split = spell_split("1000042", WORDS)
        self.assertEqual([g["digits"] for g in split], ["001", "000", "042"])
        self.assertEqual([g["scale"] for g in split], ["million", "", ""])

    def test_b3_missing_words(self):
        less = {k: v for k, v in WORDS.items() if k != "1000"}
        self.assertIsNone(spell_number("1000", less))
        self.assertEqual(spell_number("42", less), "forty two")
        self.assertEqual(spell_number("1000000", less), "one million")
        self.assertIsNone(say("1" + "0" * 39))

    def test_b4_dictionary_grammar(self):
        res = spell_parse_dict("\n20    :     hey everybody ! \n\n1:one\n")
        self.assertEqual(res, {"entries": {"20": "hey everybody !",
                                           "1": "one"}, "errors": []})
        for bad in ("7 seven", "x: 7", ": 7", "7\t: seven", "7: s\x01", "-1: m"):
            self.assertEqual(len(spell_parse_dict("1: one\n" + bad)["errors"]),
                             1, bad)
            self.assertIn("line 2", spell_parse_dict("1: one\n" + bad)["errors"][0])

    def test_b5_bank_is_stable(self):
        bank = spell_make_bank(TEXT)
        self.assertEqual(bank, spell_make_bank(TEXT))
        flat = [entry for group in bank.values() for entry in group]
        self.assertEqual(flat, spell_load_bank(os.path.join(TOOL, "spell",
                                                            "bank")))
        ids = [entry["id"] for entry in flat]
        self.assertEqual(len(ids), len(set(ids)))
        for entry in flat:
            self.assertIn(entry["expect"], ("text", "error", "dicterr", "info"))
            self.assertEqual(entry["expect"] == "text" and not entry["text"],
                             False, entry["id"])

    def test_b6_mistakes_are_named(self):
        named = [m["id"] for m in spell_mistakes()]
        # these say the same as another one, or nothing, on plain numbers
        same_here = {"dictionary_ignored", "given_dictionary_ignored",
                     "wraps_int32", "wraps_uint32"}
        for mistake_id in named:
            best = spell_diagnose(cases_of(mistake_id), WORDS)["best"]
            if mistake_id in same_here:
                continue
            self.assertIsNotNone(best, mistake_id)
            self.assertEqual(best["id"], mistake_id)
        self.assertIsNone(spell_diagnose(cases_of(None), WORDS)["best"])

    def test_b7_a_tie_names_none(self):
        cases = [c for c in cases_of("wraps_uint32")
                 if c["number"] in ("0", "4294967338")] * 2
        res = spell_diagnose(cases, WORDS)
        self.assertIsNone(res["best"])
        self.assertGreater(len(res["extra"]), 1)

    def test_b8_huge(self):
        text = say("9" * 39)
        self.assertTrue(text.startswith("nine hundred ninety nine undecillion"))
        self.assertTrue(text.endswith("nine hundred ninety nine"))


if __name__ == "__main__":
    unittest.main()
