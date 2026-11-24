"""The test bank, from the reference dictionary's text. Pure: same text, same
bank. What is pass/fail and what is only `info`: rush02/decisions/002.
"""

from .spell_dict import spell_parse_dict
from .spell_number import spell_number

TIMEOUT_MS = 2000
HUGE_TIMEOUT_MS = 4000
# the subject's own examples, 20 apart (it edits numbers.dict)
SUBJECT_NUMBERS = ["42", "0", "100000"]
NUMBERS = ["1", "7", "10", "11", "13", "15", "19", "20", "21", "38", "69",
           "90", "99", "100", "101", "110", "115", "200", "342", "519", "999",
           "1000", "1001", "1010", "1100", "2019", "9999", "10000", "11011",
           "12345", "70707", "100001", "110000", "219017", "999999",
           "1000000", "1000042", "1001000", "12000000", "305070009",
           "1000000000", "2147483647"]
HUGE = ["2147483648", "4294967295", "4294967296", "4294967338",
        "10000000000", "9223372036854775807", "9223372036854775808",
        "18446744073709551615", "18446744073709551616",
        "18446744073709551658", "1000000000000000000000000",
        "1000000000000000000000000000000000000",
        "999999999999999999999999999999999999999"]
FORMAT = [("", "empty"), ("-1", "negative"), ("-42", "negative"),
          ("10.4", "the subject's example"), ("abc", "letters"),
          ("42a", "letter at the end"), ("a42", "letter at the start"),
          ("4 2", "space inside"), ("1,000", "comma"), ("--1", "two signs"),
          ("0x1A", "hexadecimal"), ("4.", "dot at the end"), ("/", "before 0"),
          (":", "after 9")]
EDGE = [("+42", "42", "plus sign"), (" 42", "42", "leading space"),
        ("42 ", "42", "trailing space"), ("007", "7", "leading zeros"),
        ("000", "0", "only zeros"), ("-0", None, "minus zero"),
        ("42\n", "42", "newline at the end")]


def spell_make_bank(reference_text):
    """-> {group: [bank entry]} (SHAPES)."""
    words = spell_parse_dict(reference_text)["entries"]
    return {"subject": make_subject(reference_text, words),
            "numbers": [text_entry("numbers", i, n, words)
                        for i, n in enumerate(NUMBERS, 1)],
            "huge": [dict(text_entry("huge", i, n, words),
                          timeout_ms=HUGE_TIMEOUT_MS)
                     for i, n in enumerate(HUGE, 1)],
            "format": [entry("format", i, [arg], "error", note=note)
                       for i, (arg, note) in enumerate(FORMAT, 1)],
            "edge": make_edge(words), "dict": make_dict(reference_text),
            "default": make_default(reference_text),
            "dicterr": make_dicterr(reference_text),
            "dictedge": make_dictedge(reference_text),
            "bonus": make_bonus(words)}


# ---------------------------------------------------------------- one entry

def entry(group, no, argv, expect, **more):
    made = {"id": f"{group}-{no:02d}", "group": group, "argv": argv,
            "dict": None, "stdin": None, "expect": expect, "text": None,
            "number": None, "timeout_ms": TIMEOUT_MS, "note": ""}
    made.update(more)
    return made


def text_entry(group, no, number, words, note=""):
    return entry(group, no, [number], "text", number=number,
                 text=spell_number(number, words), note=note)


def dict_entry(group, no, number, dict_text, **more):
    """A number with this dictionary text, as the first argument unless
    `as` says otherwise. The expected text comes from the dictionary."""
    how = more.pop("as_", "argument")
    words = spell_parse_dict(dict_text)["entries"]
    argv = [number] if how == "default" else ["{dict}", number]
    made = entry(group, no, argv, "text", number=number,
                 text=spell_number(number, words),
                 dict={"as": how, "text": dict_text})
    made.update(more)
    return made


def replace_line(text, key, line):
    """The dictionary with the line of this key replaced (None: removed)."""
    out = []
    for old in text.split("\n"):
        if old.split(":")[0].strip() != key:
            out.append(old)
        elif line is not None:
            out.append(line)
    return "\n".join(out)


# ------------------------------------------------------------------- groups

def make_subject(reference, words):
    """The six runs of the subject's example, in its order."""
    group = [text_entry("subject", i, n, words, "the subject's example")
             for i, n in enumerate(SUBJECT_NUMBERS, 1)]
    group.insert(2, entry("subject", 3, ["10.4"], "error",
                          note="the subject's example"))
    group[3] = dict(group[3], id="subject-04")
    edited = replace_line(reference, "20", "20    :     hey everybody ! ")
    group.append(dict_entry("subject", 5, "20", edited, as_="default",
                            note="the subject's example: numbers.dict edited"))
    group.append(dict_entry("subject", 6, "20", edited,
                            note="the same edit, given as the first argument"))
    return group


def make_edge(words):
    """What the subject doesn't settle: info."""
    group = []
    for i, (arg, number, note) in enumerate(EDGE, 1):
        text = spell_number(number, words) if number else None
        group.append(entry("edge", i, [arg], "info", text=text, note=note))
    group.append(entry("edge", len(group) + 1, [], "info", note="no argument"))
    group.append(entry("edge", len(group) + 1, ["1", "2", "3"], "info",
                       note="three arguments"))
    group.append(entry("edge", len(group) + 1, ["{dict}", "abc"], "info",
                       dict={"as": "missing", "text": ""},
                       note="bad number and no dictionary at once"))
    return group


def make_dict(reference):
    """Valid dictionaries given as the first argument."""
    lines = [ln for ln in reference.split("\n") if ln]
    swapped = replace_line(replace_line(reference, "2", "2: deux"),
                           "40", "40: quarante")
    wide = "".join(ln.replace(":", "     :      ", 1) + "   \n"
                   for ln in lines)
    tight = "".join(ln.replace(": ", ":", 1) + "\n" for ln in lines)
    backwards = "\n".join(reversed(lines)) + "\n"
    blank = "\n\n" + "\n\n\n".join(lines) + "\n\n"
    more = reference + "\n5000: five grand\n123456: lots\n"
    other = replace_line(replace_line(reference, "1000", "1000: mille"),
                         "1000000", "1000000: un  million")
    marks = replace_line(reference, "7", "7: ~!@#$%^&*()_+ : {}|[]")
    long_word = replace_line(reference, "9", "9: " + "n" * 5000)
    cases = [("42", reference, "the reference itself"),
             ("42", swapped, "changed words"),
             ("2042", swapped, "changed words"),
             ("342", wide, "many spaces around the colon and at the end"),
             ("342", tight, "no space after the colon"),
             ("12345", backwards, "in reverse order"),
             ("12345", blank, "many empty lines"),
             ("12345", more, "more entries"),
             ("1001000", other, "changed scale words, two spaces inside"),
             ("77", marks, "every kind of printable character, a colon too"),
             ("999", long_word, "a very long word")]
    return [dict_entry("dict", i, n, text, note=note)
            for i, (n, text, note) in enumerate(cases, 1)]


def make_default(reference):
    """The team's own numbers.dict edited: it must be read at run time."""
    first = replace_line(reference, "0", "0: nothing")
    second = replace_line(replace_line(reference, "100", "100: cent"),
                          "1000", "1000: mille")
    third = replace_line(reference, "13", "13   :   lucky number   ")
    cases = [("0", first), ("1100", second), ("13013", third)]
    return [dict_entry("default", i, n, text, as_="default",
                       note="numbers.dict edited")
            for i, (n, text) in enumerate(cases, 1)]


def make_dicterr(reference):
    """Dict Error: parsing errors, and numbers the dictionary can't say."""
    text_cases = [
        ("42", replace_line(reference, "7", "7 seven"), "no colon"),
        ("42", replace_line(reference, "7", "seven: 7"), "a key of letters"),
        ("42", replace_line(reference, "7", ": seven"), "no key"),
        ("42", reference + "\nhello\n", "a broken line at the end"),
        ("42", "", "an empty file"),
        ("1000", replace_line(reference, "1000", None), "1000 is missing"),
        ("42", replace_line(reference, "40", None), "40 is missing"),
        ("0", replace_line(reference, "0", None), "0 is missing"),
        ("100", replace_line(reference, "100", None), "100 is missing")]
    group = [dict_entry("dicterr", i, n, text, expect="dicterr", text=None,
                        note=note)
             for i, (n, text, note) in enumerate(text_cases, 1)]
    no = len(group) + 1
    group.append(entry("dicterr", no, ["{dict}", "42"], "dicterr",
                       number="42", dict={"as": "missing", "text": ""},
                       note="no such file"))
    group.append(entry("dicterr", no + 1, ["{dict}", "42"], "dicterr",
                       number="42", dict={"as": "folder", "text": ""},
                       note="a folder"))
    group.append(entry("dicterr", no + 2, ["1" + "0" * 39], "dicterr",
                       number="1" + "0" * 39,
                       note="bigger than the dictionary can say"))
    return group


def make_dictedge(reference):
    """Dictionaries the subject doesn't settle: info."""
    cases = [("42", reference.rstrip("\n"), "no newline at the end of the file"),
             ("7", replace_line(reference, "7", "7\t:\tseven"),
              "tabs around the colon"),
             ("7", replace_line(reference, "7", "7:"), "an empty value"),
             ("7", replace_line(reference, "7", "7: s\x01ven"),
              "a value that is not printable"),
             ("7", replace_line(reference, "7", " 7: seven"),
              "a space before the key"),
             ("7", replace_line(reference, "7", "007: seven"),
              "a key with zeros in front"),
             ("7", reference + "\n7: again\n", "the same key twice"),
             ("42", reference + "\n42: the answer\n",
              "an entry for the number itself"),
             ("7", reference + "\n-5: minus five\n", "a negative key"),
             ("42", reference.replace("\n", "\r\n"), "Windows line ends")]
    return [dict_entry("dictedge", i, n, text, expect="info", note=note)
            for i, (n, text, note) in enumerate(cases, 1)]


def make_bonus(words):
    """`-`: numbers on standard input, one per line."""
    numbers = ["42", "0", "100000"]
    text = "\n".join(spell_number(n, words) for n in numbers)
    return [entry("bonus", 1, ["-"], "info", text=text,
                  stdin="\n".join(numbers) + "\n",
                  note="numbers read from standard input")]
