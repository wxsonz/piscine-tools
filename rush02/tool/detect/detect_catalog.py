"""The approaches a rush02 team can take, part by part: text, ratings
(complexity, effectiveness, implementation) and defense questions. The rules
that recognise them are in detect_rules_*.py.
"""

PARTS = ("check", "load", "store", "convert", "print")


def rate(complexity, effectiveness, implementation):
    """Build the 3-axis rating dict (SHAPES "catalog entry"): 1..5, higher
    means lighter complexity, stronger effectiveness, simpler implementation."""
    axes = (("complexity", complexity), ("effectiveness", effectiveness),
            ("implementation", implementation))
    return {k: {"score": v[0], "label": v[1], "why": v[2]} for k, v in axes}


def made(entry_id, name, explain, questions, rating):
    return {"id": entry_id, "part": entry_id.split(".")[0], "tier": None,
            "name": name, "explain": explain, "questions": questions,
            "rating": rating, "demo": entry_id.replace(".", "_")}


CATALOG = [
    made("check.digits", "Every character a digit",
         "Walks the argument once and refuses any character that is not "
         "between '0' and '9'. The number stays text, so its size never "
         "matters.",
         ["What does it say to an empty argument?",
          "Where would `-1` or `10.4` be refused?",
          "Why is a 40-digit number still valid here?"],
         rate((5, "O(d) · O(1) mem", "single pass over the digits, no malloc"),
              (5, "any length", "never overflows on 40+ digit numbers"),
              (5, "very simple", "one range-check loop, hard to get wrong"))),
    made("check.atoi", "Turned into an integer",
         "Builds an integer digit by digit (`n * 10 + c - '0'`). Past the "
         "type's limit the value is wrong: the subject wants numbers beyond "
         "unsigned int.",
         ["What is the biggest number this type can hold?",
          "What does 4294967338 print, and why?"],
         rate((5, "O(d) · O(1) mem", "single pass into one integer register"),
              (1, "overflows > 2^32", "wraps past unsigned int; fails huge tests"),
              (4, "simple", "short loop, though overflow checks are often missed"))),
    made("load.byte", "One byte per read",
         "Calls read(fd, &c, 1) again and again. Simple, no buffer to size, "
         "one system call per character.",
         ["How many read calls for this dictionary?",
          "What ends the loop, and what if read returns -1?"],
         rate((1, "1 read() / byte", "one syscall per char; slow on large dicts"),
              (4, "any file size", "never truncates, works on any valid file"),
              (4, "simple", "no buffer sizing, still needs storage growth"))),
    made("load.grow", "Read in pieces, grow the text",
         "Reads a fixed buffer in a loop and joins each piece to a text that "
         "is allocated again every time. Any file size works.",
         ["Who frees the old text at each join?",
          "Why does the buffer need room for one more character?"],
         rate((3, "few reads · realloc", "chunked reads; repeated copy on join"),
              (5, "any file size", "handles arbitrarily large dictionaries cleanly"),
              (2, "tricky memory", "must grow, copy, NUL-end and free old buffers"))),
    made("load.big", "One big buffer",
         "One read into a big array. A file bigger than the array is cut.",
         ["What happens with a dictionary bigger than the buffer?",
          "Where is the text ended with '\\0'?"],
         rate((5, "1 read() · O(1)", "single syscall into one fixed buffer"),
              (2, "cuts big files", "silently truncates dicts past buffer size"),
              (5, "very simple", "one array and one read call, no realloc"))),
    made("load.count", "Count first, then read",
         "Opens the file twice: once to count its size, once to read into "
         "memory of exactly that size.",
         ["Why open the file again instead of going back?",
          "What if the file changes between the two?"],
         rate((4, "2 passes · exact RAM", "reads twice, one exact malloc, no copies"),
              (4, "any size, exact", "no fixed cap unless file changes mid-read"),
              (3, "moderate", "two open/read/close loops plus one malloc"))),
    made("load.code", "Words in the code",
         "No file is read: the words are strings in the C code. The subject "
         "says the dictionary must be parsed and its values used.",
         ["What happens when numbers.dict is edited?"],
         rate((5, "0 read() · O(1)", "does no file I/O at all"),
              (1, "ignores dict", "breaks the subject: custom dicts do nothing"),
              (5, "trivial", "hardcoded arrays, no parser or file code"))),
    made("store.list", "Linked list",
         "One node per entry, each pointing at the next. A word is found by "
         "walking the list.",
         ["Who frees the nodes, in what order?",
          "How many steps to find the last entry?"],
         rate((2, "O(n) pointer walk", "chases heap pointers linearly per lookup"),
              (5, "dynamic size", "holds any number of entries with no fixed cap"),
              (2, "tricky pointers", "node malloc, linking and full cleanup on error"))),
    made("store.array", "Array of key and value",
         "An array of structs, each with the key and its word. A word is "
         "found by comparing keys one by one.",
         ["How is the array's size known?",
          "How are two keys compared, as text or as numbers?"],
         rate((3, "O(n) contiguous", "linear scan over cache-friendly structs"),
              (5, "any entries", "cleanly holds arbitrary keys and values"),
              (3, "moderate", "size or grow the array and fill struct fields"))),
    made("store.slots", "A slot per kind of word",
         "Separate arrays for ones, teens, tens and scales: the digit itself "
         "is the index, nothing is searched.",
         ["How does a key find its slot?",
          "Which slots are never used, and why have them?"],
         rate((5, "O(1) direct index", "jumps straight to the slot without scanning"),
              (4, "fast, fixed shape", "great for standard keys; odd keys don't fit"),
              (3, "moderate", "maps key shape to ones/teens/tens/scale arrays"))),
    made("store.parallel", "Two arrays side by side",
         "One array of keys and one of words; the same index joins them.",
         ["What keeps the two arrays in step?"],
         rate((3, "O(n) linear scan", "scans keys[i], reads words[i] at same index"),
              (4, "flexible", "holds any keys, requires freeing both arrays"),
              (3, "moderate", "must keep both arrays allocated and in sync"))),
    made("store.lines", "Array of lines",
         "The text is cut into lines; each lookup looks for the line whose "
         "start is the key.",
         ["When is the `:` looked for, and how often?"],
         rate((2, "O(n) + re-parse", "scans lines and re-parses ':' each lookup"),
              (4, "any entries", "works on valid dicts if spaces are trimmed"),
              (4, "simple", "split on newlines, avoids custom entry structs"))),
    made("store.raw", "The text itself",
         "The file's text is kept whole and searched again for every word.",
         ["How does the search tell 1 from 10 or 100?",
          "How many times is the text walked for 12345?"],
         rate((1, "O(file) / word", "rescans raw file text on every single lookup"),
              (3, "fragile match", "easy to confuse 1 with 10/100 or messy spaces"),
              (4, "no upfront parse", "zero storage structs, trickier search helper"))),
    made("convert.pad", "Pad to groups of 3",
         "Adds zeros in front until the length divides by 3, then every "
         "group has exactly three digits.",
         ["What would change without the padding?",
          "What does the group 000 say, and its scale word?"],
         rate((5, "O(d) · 1 pass", "walks uniform 3-digit groups once"),
              (5, "any length", "handles huge numbers and 000 skips cleanly"),
              (5, "cleanest", "padding removes first-group width special cases"))),
    made("convert.groups", "Groups of 3, from the length",
         "Works out the first group's size from the length, then walks three "
         "digits at a time; the groups left give the scale word.",
         ["How long is the first group of 12345?",
          "Which key is the scale of the second group from the right?"],
         rate((5, "O(d) · O(1) mem", "slices groups in place, no padded copy"),
              (5, "any length", "handles huge numbers and empty groups cleanly"),
              (4, "clean", "one small formula for the first group's length"))),
    made("convert.position", "Digit by digit, by position",
         "Walks the digits one at a time; the position (mod 3) says whether a "
         "digit is hundreds, tens or ones.",
         ["How does it know that 1 in 15 is not `one`?",
          "When is the scale word said?"],
         rate((5, "O(d) · O(1) mem", "single index walk with zero extra buffers"),
              (5, "any length", "handles huge numbers if 000 flags are tracked"),
              (2, "error-prone", "teens, zero skips and scale timing intertwine"))),
    made("convert.divide", "Division and remainder",
         "Cuts an integer with / and % (1000, 100, 10). Works up to the "
         "type's limit.",
         ["What type holds the number, and what is its limit?",
          "What do 1000 / 100 and 1000 % 100 give?"],
         rate((4, "O(log n) math", "fast integer divisions by 1000, 100, 10"),
              (1, "overflows > 2^32", "capped by integer type; fails huge numbers"),
              (4, "simple", "concise arithmetic with no string slicing"))),
    made("convert.greedy", "Biggest key that fits",
         "Looks for the biggest key not above the number, says how many times "
         "it fits, then goes on with the rest.",
         ["Why must the keys be sorted, or all looked at?",
          "Why is `one` said before hundred but not before twenty?"],
         rate((3, "O(k · log n)", "scans sorted keys to pick the largest <= n"),
              (1, "overflows > 2^32", "integer math fails on huge numbers"),
              (3, "moderate", "neat recursion, needs sorted keys & 100 rule"))),
    made("convert.recursive", "A call for each piece",
         "The function calls itself on a smaller piece of the number (the "
         "rest, or the part before the scale word).",
         ["What stops the recursion?",
          "Draw the calls for 1234."],
         rate((4, "O(d) · O(d/3) stack", "one call frame per 3-digit group"),
              (5, "any length", "works on huge numbers with tiny stack depth"),
              (3, "moderate", "clear split, watch spacing and base cases"))),
    made("print.direct", "Written as found",
         "Each word is written as soon as it is known. A missing word is "
         "found when part of the answer is already on screen.",
         ["What is on screen when a word is missing?",
          "Who decides whether a space comes first?"],
         rate((3, "~2 writes / word", "syscalls on every word and space"),
              (2, "partial on error", "leaves half-printed text before Dict Error"),
              (5, "very simple", "direct write() calls, zero extra memory"))),
    made("print.build", "Built, then written once",
         "The whole sentence is built in memory and written at the end: a "
         "missing word can still become Dict Error.",
         ["Who frees each intermediate text?",
          "How big is the buffer, and how is that known?"],
         rate((4, "1–2 write() calls", "flushes the whole sentence in one go"),
              (5, "atomic output", "clean Dict Error if any lookup fails late"),
              (3, "moderate", "string growth/sizing and freeing intermediates"))),
    made("print.words", "Collected, then written",
         "The words are collected in an array first, then written with "
         "spaces between.",
         ["How is the array's size known?"],
         rate((3, "O(w) ptrs + writes", "stores pointers first, writes at the end"),
              (5, "atomic output", "checks every lookup before writing stdout"),
              (4, "clean", "avoids string joins, just one pointer array")))]


def detect_catalog():
    """-> [catalog entry] (SHAPES), every approach."""
    return [dict(entry) for entry in CATALOG]


def catalog_by_id():
    return {entry["id"]: entry for entry in CATALOG}


def catalog_part_questions(part):
    """The first question of each entry of a part (for unrecognized ones)."""
    return [e["questions"][0] for e in CATALOG if e["part"] == part][:3]
