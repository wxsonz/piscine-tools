"""A number in letters, from a dictionary's entries. See CONTRACT.md."""

GROUP_DIGITS = 3


def spell_split(number, entries):
    """-> [{"digits": "042", "scale": "thousand" | "" | None, "words": [...]
    | None}], biggest group first; None: the dictionary lacks a word."""
    digits = number.lstrip("0") or "0"
    padded = digits.zfill(-(-len(digits) // GROUP_DIGITS) * GROUP_DIGITS)
    groups = [padded[i:i + GROUP_DIGITS]
              for i in range(0, len(padded), GROUP_DIGITS)]
    parts = []
    # 1. zero is the only number whose empty group is spoken
    if digits == "0":
        word = entries.get("0")
        return [{"digits": "000", "scale": "",
                 "words": None if word is None else [word]}]
    # 2. every group: its words, and its scale when it says something
    for i, group in enumerate(groups):
        after = len(groups) - 1 - i
        scale = ""
        if after and group != "000":
            scale = entries.get("1" + "000" * after)
        parts.append({"digits": group, "scale": scale,
                      "words": group_words(group, entries)})
    return parts


def group_words(group, entries):
    """The words of one 3-digit group, or None when one is missing."""
    keys = []
    hundreds, rest = group[0], group[1:]
    # 1. the hundreds
    if hundreds != "0":
        keys += [hundreds, "100"]
    # 2. the tens and ones: 10 to 19 are one word
    if rest[0] == "1":
        keys.append(rest)
    else:
        if rest[0] != "0":
            keys.append(rest[0] + "0")
        if rest[1] != "0":
            keys.append(rest[1])
    # 3. all of them, or none
    words = [entries.get(key) for key in keys]
    return None if None in words else words


def spell_number(number, entries):
    """-> the text, or None when the dictionary doesn't allow it."""
    words = []
    for part in spell_split(number, entries):
        if part["words"] is None or part["scale"] is None:
            return None
        words += part["words"]
        if part["scale"]:
            words.append(part["scale"])
    return " ".join(words)
