"""subject.txt -> the subject shape (SHAPES.md). See CONTRACT.md."""


def subject_read(path):
    """subject.txt -> the subject shape (SHAPES)."""
    # 1. key = value lines
    raw = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if "=" in line:
                key, value = line.split("=", 1)
                raw[key.strip()] = value.strip()
    # 2. typed fields
    return {
        "name": raw.get("name", "rush01"),
        "turn_in_dir": raw.get("turn_in_dir", "ex00"),
        "binary": raw.get("binary", "rush01"),
        "build": raw.get("build", "cc -Wall -Wextra -Werror -o rush01").split(),
        "sizes": [int(x) for x in raw.get("sizes", "4").split()],
        "bonus_sizes": [int(x) for x in raw.get("bonus_sizes", "").split()],
        "allowed": raw.get("allowed", "write malloc free").split(),
        "error_text": raw.get("error_text", "Error\\n").replace("\\n", "\n"),
        "error_on_stderr": raw.get("error_on_stderr", "note"),
        "norm_flags": raw.get("norm_flags", "").split(),
        "sheet_binary": raw.get("sheet_binary", raw.get("binary", "rush01")),
    }
