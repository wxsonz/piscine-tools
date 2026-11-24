"""Knows the subject of the day. See CONTRACT.md."""

from .subject_pdf import SUBJECT_TEMPLATE, subject_from_pdf, subject_save
from .subject_read import (Subject, subject_derive_pattern, subject_render,
                           subject_shape_ok)

__all__ = ["SUBJECT_TEMPLATE", "Subject", "subject_derive_pattern",
           "subject_from_pdf", "subject_render", "subject_save",
           "subject_shape_ok"]
