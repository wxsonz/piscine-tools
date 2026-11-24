"""subject.txt -> the subject shape (SHAPES.md). See CONTRACT.md."""

DEFAULTS = {"name": "rush02", "provisional": "yes", "source": "",
            "turn_in_dir": "ex00", "binary": "rush-02",
            "build": "make fclean ; make",
            "allowed": "write malloc free open read close",
            "error_text": "Error\\n", "dict_error_text": "Dict Error\\n",
            "error_on_stderr": "note", "bonus_syntax": "note",
            "dict_name": "numbers.dict",
            "expected_files": "Makefile makefile *.dict", "norm_flags": ""}


def subject_read(path):
    # 1. key = value lines over the defaults
    raw = dict(DEFAULTS)
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if "=" in line:
                key, value = line.split("=", 1)
                raw[key.strip()] = value.strip()
    # 2. typed fields
    subject = {key: raw[key] for key in DEFAULTS}
    subject["provisional"] = raw["provisional"] == "yes"
    subject["build"] = [step.split() for step in raw["build"].split(";")]
    for key in ("allowed", "expected_files", "norm_flags"):
        subject[key] = raw[key].split()
    for key in ("error_text", "dict_error_text"):
        subject[key] = raw[key].replace("\\n", "\n")
    return subject


def subject_notice(subject):
    """The line every page and report starts with; "" once it is confirmed."""
    if not subject["provisional"]:
        return ""
    return (f"Provisional subject ({subject['source']}): this batch's PDF has "
            "not been seen. Check it against tool/subject.txt.")
