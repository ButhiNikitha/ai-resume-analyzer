import re

from .skills import extract, CATEGORY

REQUIRED = re.compile(r"\b(required|requirements|must(?:[- ]have)?|essential|mandatory|minimum qualifications|need(?:ed)?)\b", re.I)
PREFERRED = re.compile(r"\b(preferred|desirable|bonus|nice[- ]to[- ]have|optional|a plus)\b", re.I)


def parse_job(fields):
    required = extract(fields.get("required", ""))
    preferred = extract(fields.get("preferred", ""))
    description = fields["description"]
    section = None
    education, experience = [], []
    for line in description.splitlines():
        line = line.strip(" •-*\t")
        if not line:
            continue
        if ":" in line and not line.endswith(":"):
            heading = line.partition(":")[0]
            if REQUIRED.search(heading) or PREFERRED.search(heading):
                section = None
        if line.endswith(":") or line.lower() in ("requirements", "required skills", "preferred skills"):
            section = preferred if PREFERRED.search(line) else required if REQUIRED.search(line) else None
        for phrase in re.split(r"[;!?]|\.\s+|,\s*(?=(?:but |and )?(?:preferred|required|optional)\b)|\s+but\s+", line):
            if re.search(r"\b(degree|bachelor|master|b\.?tech|ph\.?d|diploma)\b", phrase, re.I):
                education.append(phrase.strip())
            if re.search(r"\b\d+(?:[-–]\d+)?\+?\s*(?:years?|yrs?|months?)\b", phrase, re.I):
                experience.append(phrase.strip())
            if re.search(r"\b(no|not|without)\b", phrase, re.I):
                continue
            req, pref = REQUIRED.search(phrase), PREFERRED.search(phrase)
            if req and pref:
                for clause in re.split(r",|\band\b", phrase):
                    if PREFERRED.search(clause):
                        preferred.update(extract(clause))
                    elif REQUIRED.search(clause):
                        required.update(extract(clause))
                continue
            target = preferred if pref else required if req else section
            if target is not None:
                target.update(extract(phrase))
    required -= extract(fields.get("preferred", "")) - extract(fields.get("required", ""))
    preferred -= required
    mentioned = extract(description) | required | preferred
    return {"required": sorted(required), "preferred": sorted(preferred),
            "other": sorted(mentioned - required - preferred),
            "soft": sorted(s for s in mentioned if CATEGORY[s] == "soft"),
            "qualifications": fields.get("qualifications") or " ".join(education)[:2000],
            "experience": fields.get("experience") or " ".join(experience)[:2000]}
