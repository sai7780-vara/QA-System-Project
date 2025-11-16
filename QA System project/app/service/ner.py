"""spaCy-based Named Entity Recognition helper module."""

from __future__ import annotations

from typing import Dict, List

import spacy

# Load small English model. User must run:
#   python -m spacy download en_core_web_sm
_nlp = spacy.load("en_core_web_sm")


def extract_entities(text: str) -> Dict[str, List[str]]:
    """Return simple dictionary of entities grouped by type.

    Types we care about: PERSON, GPE (cities/countries), DATE.
    """
    doc = _nlp(text)
    entities: Dict[str, List[str]] = {"PERSON": [], "GPE": [], "DATE": []}
    for ent in doc.ents:
        if ent.label_ in entities:
            val = ent.text.strip()
            if val not in entities[ent.label_]:
                entities[ent.label_].append(val)
    return entities
