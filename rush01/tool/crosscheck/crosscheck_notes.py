"""Timing against the solving tier: questions, not verdicts. See CONTRACT.md."""

SLOW_RATIO_MAX = 50  # slow4 / ok4 time above this: odd for tier 2+
BRUTE_RATIO_MIN = 2  # and below this: odd for brute force


def crosscheck_notes(judge, detect):
    """Timing vs the solving tier (PLAN.md §7.2 step 6) -> [text]."""
    notes = []
    solve = detect["parts"]["solve"]
    ratio = (judge.get("timing") or {}).get("slow4_over_ok4")
    tier = solve.get("tier")
    if ratio is None or tier is None:
        return notes
    if tier >= 2 and ratio > SLOW_RATIO_MAX:
        notes.append(f"solving reads as tier {tier}, but slow4 is {ratio:.0f}x ok4: check")
    if tier == 0 and solve["id"] != "solve.hardcode" and ratio < BRUTE_RATIO_MIN:
        notes.append(f"solving reads as brute force, but slow4 is only {ratio:.1f}x ok4: check")
    return notes
