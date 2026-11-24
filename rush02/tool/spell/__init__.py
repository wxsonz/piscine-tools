"""Spells numbers, makes the bank, explains wrong answers. See CONTRACT.md."""

from .spell_bank import spell_make_bank
from .spell_diagnose import spell_diagnose
from .spell_dict import spell_parse_dict
from .spell_files import spell_load_bank, spell_save_bank
from .spell_mistakes import spell_mistakes
from .spell_number import spell_number, spell_split

__all__ = ["spell_diagnose", "spell_load_bank", "spell_make_bank",
           "spell_mistakes", "spell_number", "spell_parse_dict",
           "spell_save_bank", "spell_split"]
