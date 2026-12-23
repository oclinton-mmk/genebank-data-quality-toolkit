"""Identifier normalization helpers."""

from __future__ import annotations

import re


_WHITESPACE = re.compile(r"\s+")


def normalize_accession_number(value: object) -> str:
    """Return a conservative normalized accession identifier.

    The function trims outer whitespace and collapses internal whitespace.
    It deliberately does not remove punctuation or change case because those
    transformations can merge identifiers that are distinct in source systems.
    """
    if value is None:
        return ""
    return _WHITESPACE.sub(" ", str(value).strip())


def normalize_doi(value: object) -> str:
    """Normalize a DOI-like persistent identifier for comparison."""
    if value is None:
        return ""
    text = str(value).strip()
    lower = text.lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if lower.startswith(prefix):
            text = text[len(prefix):].strip()
            break
    return text.lower()
