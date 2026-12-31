"""PDF text extraction, section splitting, education and experience."""
import re
from datetime import date

import pdfplumber

MAX_PAGES = 5
MIN_TEXT_CHARS = 100


class ResumeError(ValueError):
    """A problem with the uploaded file that is safe to show to the user."""


def extract_text(file_obj):
    try:
        with pdfplumber.open(file_obj) as pdf:
            if len(pdf.pages) > MAX_PAGES:
                raise ResumeError(f"Please upload a resume of at most {MAX_PAGES} pages.")
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except ResumeError:
        raise
    except Exception as exc:  # pdfplumber raises many types for damaged files
        raise ResumeError("This PDF could not be read. It may be damaged or password protected.") from exc
    if len(text.strip()) < MIN_TEXT_CHARS:
        raise ResumeError("Very little text was found. Scanned or image-only PDFs are not supported.")
    return text


HEADINGS = {
    "skills": ["skills", "technical skills", "key skills", "core competencies"],
    "experience": ["experience", "work experience", "professional experience",
                   "employment history", "internships", "internship"],
    "education": ["education", "academic background", "qualifications"],
    "projects": ["projects", "academic projects", "personal projects"],
    "other": ["summary", "profile", "objective", "certifications", "achievements",
              "awards", "languages", "interests", "hobbies"],
}
_HEADING_LOOKUP = {alias: name for name, aliases in HEADINGS.items() for alias in aliases}


def split_sections(text):
    """Group lines under the most recent recognised heading."""
    sections = {"header": []}
    current = "header"
    for line in text.splitlines():
        # A heading is "Skills", "SKILLS:" or "Skills: Python, Django".
        head, _, rest = line.partition(":")
        name = _HEADING_LOOKUP.get(head.strip().lower())
        if name:
            current = name
            sections.setdefault(current, [])
            line = rest
        if line.strip():
            sections[current].append(line.strip())
    return {key: "\n".join(lines) for key, lines in sections.items()}


# Highest level first.
DEGREES = [
    (4, "Doctorate", r"\bph\.?\s?d\b|\bdoctorate\b"),
    (3, "Master's", r"\bmaster(?:'s|’s|s\b| of)|\bm\.\s?tech\b|\bmtech\b|\bmca\b|\bmba\b|\bm\.?sc\b|\bm\.s\.|\bm\.e\."),
    (2, "Bachelor's", r"\bbachelor|\bb\.\s?tech\b|\bbtech\b|\bbca\b|\bbba\b|\bb\.?sc\b|\bb\.?com\b|\bb\.e\b|\bb\.s\."),
    (1, "Diploma", r"\bdiploma\b"),
]


def education_levels(text):
    """Return every degree level mentioned, as (level, label) pairs."""
    return [(level, label) for level, label, pattern in DEGREES
            if re.search(pattern, text, re.IGNORECASE)]


MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), start=1)}
_POINT = r"(?:(?:{month})[a-z]*\.?\s*|(?:0?[1-9]|1[0-2])/)?(?:19|20)\d{{2}}".format(
    month="|".join(MONTHS))
DATE_RANGE = re.compile(
    rf"\b({_POINT})\s*(?:-|–|—|to)\s*({_POINT}|present|current|now)\b", re.IGNORECASE)


def _month_index(token, today):
    token = token.lower()
    if token in ("present", "current", "now"):
        return today.year * 12 + today.month - 1
    year = int(token[-4:])
    month = MONTHS.get(token[:3])
    if month is None:
        numeric = re.match(r"(\d{1,2})/", token)
        month = int(numeric.group(1)) if numeric else 1
    return year * 12 + month - 1


def experience_years(experience_text, today=None):
    """Total years covered by the date ranges, counting overlaps only once."""
    today = today or date.today()
    spans = []
    for start, end in DATE_RANGE.findall(experience_text):
        begin, finish = _month_index(start, today), _month_index(end, today)
        # "Jan to Jun" includes June. Year-only ranges have no month to include.
        if not end.isdigit():
            finish += 1
        if finish > begin:
            spans.append((begin, finish))
    total, covered_until = 0, 0
    for begin, finish in sorted(spans):
        if finish > covered_until:
            total += finish - max(begin, covered_until)
            covered_until = finish
    return round(total / 12, 1)


def required_years(job_text):
    """Minimum years asked for, e.g. '2+ years' or '2-4 years'. None if not stated."""
    match = re.search(
        r"(\d{1,2})\s*(?:\+|(?:-|–|to)\s*\d{1,2})?\s*\+?\s*(?:years?|yrs?)\b[^.\n]{0,40}?experience"
        r"|experience[^.\n]{0,20}?(\d{1,2})\s*\+?\s*(?:years?|yrs?)",
        job_text, re.IGNORECASE)
    return int(match.group(1) or match.group(2)) if match else None
