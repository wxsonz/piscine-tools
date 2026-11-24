"""Known mistakes: what a buggy team prints for a number. Pure. Each is
(id, text, function(number, entries, reference) -> text or None).
"""

from .spell_number import group_words, spell_number

UINT32 = 2 ** 32
UINT64 = 2 ** 64
INT32_MAX = 2 ** 31 - 1
INT64_MAX = 2 ** 63 - 1


def spell_mistakes():
    """-> [{"id", "text"}]"""
    return [{"id": m[0], "text": m[1]} for m in MISTAKES]


def groups_of(number):
    digits = number.lstrip("0") or "0"
    padded = digits.zfill(-(-len(digits) // 3) * 3)
    return [padded[i:i + 3] for i in range(0, len(padded), 3)]


def join_groups(groups, entries, words_of=group_words, scale_shift=0,
                speak_empty=False):
    """Every group's words and scale, with the mistakes the arguments ask.
    Zero alone is its word, whatever the mistake."""
    out = []
    if set("".join(groups)) == {"0"}:
        return entries.get("0")
    for i, group in enumerate(groups):
        after = len(groups) - 1 - i
        if group == "000" and not (speak_empty and after):
            continue
        words = words_of(group, entries)
        scale = None
        if after + scale_shift > 0 and after:
            scale = entries.get("1" + "000" * (after + scale_shift))
        if words is None or (after + scale_shift > 0 and after
                             and scale is None):
            return None
        out += words + ([scale] if scale else [])
    return " ".join(out)


def scale_of_empty_groups(number, entries, _):
    return join_groups(groups_of(number), entries, speak_empty=True)


def zeros_spoken(number, entries, _):
    """20 -> twenty zero."""
    def words_of(group, words):
        plain = group_words(group, words)
        if plain is None or group[2] != "0" or group[1] in "01":
            return plain
        return plain + [words.get("0", "")]
    return join_groups(groups_of(number), entries, words_of)


def teens_composed(number, entries, _):
    """11 -> ten one."""
    def words_of(group, words):
        if group[1] != "1" or group[2] == "0":
            return group_words(group, words)
        head = group_words(group[0] + "00", words)
        ten, one = words.get("10"), words.get(group[2])
        if head is None or ten is None or one is None:
            return None
        return head + [ten, one]
    return join_groups(groups_of(number), entries, words_of)


def teens_lost(number, entries, _):
    """11 -> ten."""
    def words_of(group, words):
        if group[1] != "1":
            return group_words(group, words)
        return group_words(group[0] + "10", words)
    return join_groups(groups_of(number), entries, words_of)


def one_before_hundred_lost(number, entries, _):
    """100 -> hundred."""
    def words_of(group, words):
        plain = group_words(group, words)
        return plain[1:] if plain and group[0] == "1" else plain
    return join_groups(groups_of(number), entries, words_of)


def one_before_scale_lost(number, entries, _):
    """1000 -> thousand."""
    groups = groups_of(number)
    if len(groups) < 2 or groups[0] != "001":
        return spell_number(number, entries)
    scale = entries.get("1" + "000" * (len(groups) - 1))
    rest = join_groups(groups[1:], entries)
    if scale is None or rest is None:
        return None
    return (scale + " " + rest).strip()


def groups_from_the_left(number, entries, _):
    """12345 is read 123 45."""
    digits = number.lstrip("0") or "0"
    groups = [digits[i:i + 3].zfill(3) for i in range(0, len(digits), 3)]
    return join_groups(groups, entries)


def scale_too_big(number, entries, _):
    return join_groups(groups_of(number), entries, scale_shift=1)


def scale_too_small(number, entries, _):
    return join_groups(groups_of(number), entries, scale_shift=-1)


def scales_lost(number, entries, _):
    if set(number) == {"0"}:
        return entries.get("0")
    words = [group_words(g, entries) for g in groups_of(number)]
    if None in words:
        return None
    return " ".join(w for group in words for w in group)


def wraps_uint32(number, entries, _):
    return spell_number(str(int(number) % UINT32), entries)


def wraps_int32(number, entries, _):
    value = int(number) % UINT32
    if value > INT32_MAX:
        return None
    return spell_number(str(value), entries)


def wraps_uint64(number, entries, _):
    return spell_number(str(int(number) % UINT64), entries)


def stops_at_int32(number, entries, _):
    return spell_number(str(min(int(number), INT32_MAX)), entries)


def stops_at_int64(number, entries, _):
    return spell_number(str(min(int(number), INT64_MAX)), entries)


def dictionary_ignored(number, _, reference):
    return spell_number(number, reference)


def given_dictionary_ignored(case, reference):
    """numbers.dict is read, the first argument is not."""
    entries = reference if case["as"] == "argument" else case["entries"]
    return spell_number(case["number"], entries)


def spell_mistaken(mistake_id, case, reference):
    """What a team with this mistake prints for a case (SHAPES)."""
    if mistake_id == "given_dictionary_ignored":
        return given_dictionary_ignored(case, reference)
    function = {m[0]: m[2] for m in MISTAKES}[mistake_id]
    return function(case["number"], case["entries"], reference)


MISTAKES = [
    ("scale_of_empty_groups", "an empty group still says its scale "
     "(1000042: one million thousand forty two)", scale_of_empty_groups),
    ("zeros_spoken", "a zero in the ones is said (20: twenty zero)",
     zeros_spoken),
    ("teens_composed", "11 to 19 are put together (11: ten one)",
     teens_composed),
    ("teens_lost", "11 to 19 are all said as 10 (11: ten)", teens_lost),
    ("one_before_hundred_lost", "`one` is missing before hundred",
     one_before_hundred_lost),
    ("one_before_scale_lost", "`one` is missing before a scale word "
     "(1000: thousand)", one_before_scale_lost),
    ("groups_from_the_left", "groups of 3 are cut from the left "
     "(12345 read as 123 45)", groups_from_the_left),
    ("scale_too_big", "each scale word is one step too big", scale_too_big),
    ("scale_too_small", "each scale word is one step too small",
     scale_too_small),
    ("scales_lost", "the scale words are never said", scales_lost),
    ("wraps_uint32", "the number wraps around at 2^32", wraps_uint32),
    ("wraps_int32", "the number wraps around at 2^32, as an int",
     wraps_int32),
    ("wraps_uint64", "the number wraps around at 2^64", wraps_uint64),
    ("stops_at_int32", "the number stops at 2147483647", stops_at_int32),
    ("stops_at_int64", "the number stops at 9223372036854775807",
     stops_at_int64),
    ("dictionary_ignored", "the words come from the reference dictionary, "
     "whatever the files say", dictionary_ignored),
    ("given_dictionary_ignored", "the dictionary given as the first argument "
     "is not used", None)]
