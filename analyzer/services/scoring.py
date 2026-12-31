"""Match score, role recommendations and suggestions."""
import json
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from . import parser
from .skills import DATA_DIR, extract_skills, list_items

WEIGHTS = {"skills": 50, "similarity": 20, "experience": 20, "education": 10}

# A resume and a job post are written differently, so even a good pair rarely has
# a high cosine similarity. This value earns full marks. It is a judgement call:
# tune it with your own labelled examples.
SIMILARITY_FOR_FULL_MARKS = 0.5


def text_similarity(first, second):
    try:
        matrix = TfidfVectorizer(stop_words="english", sublinear_tf=True).fit_transform(
            [first, second])
    except ValueError:  # nothing left after removing stop words
        return 0.0
    return float(cosine_similarity(matrix[0], matrix[1])[0][0])


def recommend_roles(skills, limit=3):
    roles = json.loads((DATA_DIR / "roles.json").read_text(encoding="utf-8"))
    ranked = []
    for role, needed in roles.items():
        have = [s for s in needed if s in skills]
        if have:
            ranked.append({
                "role": role,
                "fit": round(100 * len(have) / len(needed)),
                "missing": [s for s in needed if s not in skills],
            })
    ranked.sort(key=lambda r: (-r["fit"], r["role"]))
    return ranked[:limit]


def suggestions(text, sections, missing_skills, years, needed_years):
    tips = []
    if missing_skills:
        tips.append("The job asks for " + ", ".join(missing_skills)
                    + ". Add any you really have, and show where you used them.")
    for name in ("skills", "education", "projects"):
        if not sections.get(name):
            tips.append(f"Add a clearly headed {name.title()} section.")
    if not sections.get("experience"):
        tips.append("Add an Experience section. Internships and freelance work count.")
    if needed_years and years < needed_years:
        tips.append(f"The job asks for {needed_years}+ years and {years} were detected. "
                    "Check that each role has start and end dates.")
    if not re.search(r"[\w.+-]+@[\w-]+\.\w+", text):
        tips.append("Add an email address.")
    # Dates are removed so they are not mistaken for measured results.
    work = parser.DATE_RANGE.sub(
        "", sections.get("experience", "") + "\n" + sections.get("projects", ""))
    if work.strip() and not re.search(r"\d", work):
        tips.append("Quantify results, for example users served or time saved.")
    words = len(text.split())
    if words < 150:
        tips.append("The resume is very short. Describe what you built and your part in it.")
    elif words > 900:
        tips.append("The resume is long. Cut older or less relevant detail.")
    return tips


def analyze(resume_text, job_text, today=None):
    sections = parser.split_sections(resume_text)
    resume_skills = extract_skills(resume_text, sections.get("skills", ""))
    job_skills = extract_skills(job_text, list_items(job_text))
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)

    levels = parser.education_levels(sections.get("education") or resume_text)
    resume_level, education = levels[0] if levels else (0, "Not detected")
    job_levels = parser.education_levels(job_text)
    years = parser.experience_years(sections.get("experience", ""), today)
    needed_years = parser.required_years(job_text)
    similarity = text_similarity(resume_text, job_text)

    # Each part is a fraction from 0 to 1, or None if the job does not ask for it.
    parts = {
        "skills": len(matched) / len(job_skills) if job_skills else None,
        "similarity": min(similarity / SIMILARITY_FOR_FULL_MARKS, 1.0),
        "experience": min(years / needed_years, 1.0) if needed_years else None,
        # "Bachelor's or Master's" means a Bachelor's is enough, hence min().
        "education": min(resume_level / min(l for l, _ in job_levels), 1.0) if job_levels else None,
    }
    used = {k: v for k, v in parts.items() if v is not None}
    score = round(100 * sum(WEIGHTS[k] * v for k, v in used.items())
                  / sum(WEIGHTS[k] for k in used))

    warnings = []
    if not job_skills:
        warnings.append("No known skills were found in the job description, "
                        "so this score is much less reliable.")

    return {
        "score": score,
        "breakdown": [
            {"name": k.title(), "weight": WEIGHTS[k],
             "percent": None if v is None else round(v * 100)}
            for k, v in parts.items()
        ],
        "skills": sorted(resume_skills),
        "matched_skills": matched,
        "missing_skills": missing,
        "education": education,
        "experience_years": years,
        "roles": recommend_roles(resume_skills),
        "suggestions": suggestions(resume_text, sections, missing, years, needed_years),
        "warnings": warnings,
    }
