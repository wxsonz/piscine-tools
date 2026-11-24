"""Which known mistake fits a team's wrong answers. Pure. See CONTRACT.md."""

from .spell_mistakes import MISTAKES, spell_mistaken

BEST_MIN_EXPLAINS = 2


def spell_diagnose(cases, reference):
    """cases: SHAPES "diagnosis case" -> a diagnosis (rush01's shape).
    reference: the reference dictionary's entries."""
    wrong = [c for c in cases if c["got"] != c["expected"]]
    right = [c for c in cases if c["got"] == c["expected"]]
    # 1. every mistake: the wrong answers it gives, the right ones it breaks
    rows = []
    for mistake_id, text, _ in MISTAKES:
        explains = sum(spell_mistaken(mistake_id, c, reference) == c["got"]
                       for c in wrong)
        against = sum(spell_mistaken(mistake_id, c, reference) != c["expected"]
                      for c in right)
        rows.append({"id": mistake_id, "text": text, "explains": explains,
                     "failures": len(wrong), "contradicted": against})
    rows.sort(key=lambda r: -r["explains"])
    # 2. the best: explains enough, contradicted by nothing, alone
    fits = [r for r in rows if r["explains"] >= BEST_MIN_EXPLAINS
            and r["contradicted"] == 0]
    top = [r for r in fits if r["explains"] == fits[0]["explains"]]
    best = top[0] if len(top) == 1 else None
    # 3. what else fits, when no single one does
    extra = [] if best else ["fits too: " + r["text"] for r in top]
    return {"best": best, "all": [r for r in rows if r["explains"]] or rows[:1],
            "extra": extra}
