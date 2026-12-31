"""Skill extraction: a curated dictionary matched with spaCy's PhraseMatcher."""
import json
import re
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Names that are also ordinary words or letters. They are matched
# case-sensitively and only inside the Skills section.
AMBIGUOUS = {"C": "C", "R": "R", "Go": "Go", "Excel": "Excel"}

# Knowing the skill on the left shows the one on the right.
IMPLIES = {"MySQL": "SQL", "PostgreSQL": "SQL", "GitHub": "Git"}


@lru_cache(maxsize=1)
def load_skills():
    """Return {canonical name: [aliases]}."""
    return json.loads((DATA_DIR / "skills.json").read_text(encoding="utf-8"))


def _boundary_pattern(term):
    # \b fails on "C++", "C#" and ".NET", so the boundaries are spelled out.
    return rf"(?<![A-Za-z0-9+#&])(?<![A-Za-z0-9]\.){re.escape(term)}(?![A-Za-z0-9+#&])"


@lru_cache(maxsize=1)
def _spacy_matcher():
    """Build the PhraseMatcher once. Returns None if spaCy is not installed."""
    try:
        import spacy
        from spacy.matcher import PhraseMatcher
    except ImportError:
        return None
    nlp = spacy.blank("en")  # tokenizer only, so no model download is needed
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    for name, aliases in load_skills().items():
        terms = aliases if name in AMBIGUOUS else [name, *aliases]
        if terms:
            matcher.add(name, [nlp.make_doc(t) for t in terms])
    return nlp, matcher


def extract_skills(text, skills_section=""):
    """Return the set of canonical skill names found in the text."""
    found = set()
    engine = _spacy_matcher()
    if engine:
        nlp, matcher = engine
        for match_id, _start, _end in matcher(nlp.make_doc(text)):
            found.add(nlp.vocab.strings[match_id])
    else:
        lowered = text.lower()
        for name, aliases in load_skills().items():
            terms = aliases if name in AMBIGUOUS else [name, *aliases]
            if any(re.search(_boundary_pattern(t.lower()), lowered) for t in terms):
                found.add(name)

    for name, exact in AMBIGUOUS.items():
        if re.search(_boundary_pattern(exact), skills_section):
            found.add(name)
    found |= {IMPLIES[name] for name in found if name in IMPLIES}
    return found


def list_items(text):
    """Words that stand alone in a list, such as "Go" in "Python, Go and SQL"."""
    parts = re.split(r"[,/;:\n]|\band\b|\bor\b", text)
    return "\n".join(p.strip(" .") for p in parts if p.strip(" .") in AMBIGUOUS)
