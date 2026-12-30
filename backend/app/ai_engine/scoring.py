import math
import re
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import ALIASES, PATTERN, related


def normalize(text):
    def canonical(match):
        return " " + ALIASES[match.group().casefold()].replace(" ", "_") + " "
    return PATTERN.sub(canonical, text)


def bounded(value):
    if not math.isfinite(value):
        raise ValueError("Invalid similarity.")
    return min(100., max(0., float(value)))


def similarity(resume, description):
    vectorizer = TfidfVectorizer(token_pattern=r"(?u)(?:\.net|\w+(?:\.\w+)*(?:\+\+|#)?)",
                                 stop_words="english", sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform(map(normalize, [resume, description]))
    except ValueError as exc:
        raise ValueError("Include meaningful text in both documents.") from exc
    if any(row.nnz == 0 for row in matrix):
        raise ValueError("Include meaningful text in both documents.")
    features = vectorizer.get_feature_names_out()
    ranked = sorted(zip(matrix[1].indices, matrix[1].data), key=lambda item: -item[1])
    keywords = [str(features[i]).replace("_", " ") for i, _ in ranked if not features[i].isdigit()][:12]
    return bounded(cosine_similarity(matrix[0], matrix[1])[0, 0] * 100), keywords


@lru_cache(maxsize=1)
def encoder(model):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(model, local_files_only=True)


def score(text, description, known, job, config):
    required, preferred = set(job["required"]), set(job["preferred"])
    matched = known & required
    missing = required - known
    similar = related(missing | (preferred - known), known)
    tfidf, keywords = similarity(text, description)
    scores = {"Required skills": 100 * len(matched) / len(required) if required else None,
              "TF-IDF cosine similarity": tfidf}
    if config["ENABLE_SEMANTIC_MATCHING"]:
        vectors = encoder(config["SEMANTIC_MODEL"]).encode([text, description], normalize_embeddings=True)
        scores["Semantic similarity"] = bounded(100 * (vectors[0] @ vectors[1]))
        weights = [config[k] for k in ("ADVANCED_SKILL_WEIGHT", "ADVANCED_TFIDF_WEIGHT", "SEMANTIC_WEIGHT")]
    else:
        weights = [config["SKILL_MATCH_WEIGHT"], config["TFIDF_WEIGHT"]]
    if not all(math.isfinite(w) and w >= 0 for w in weights) or not math.isclose(sum(weights), 1):
        raise ValueError("Scoring weights must be nonnegative and sum to one.")
    if not required:
        weights[0] = 0
    total = sum(weights)
    if not total:
        raise ValueError("No usable score components.")
    terms = [(key, value, w / total) for (key, value), w in zip(scores.items(), weights) if w]
    result = sum(value * weight for _, value, weight in terms)
    reason = (f"{len(matched)} of {len(required)} required skills matched exactly. " if required else
              "No recognized required skills. Only text measures contribute. ")
    reason += " + ".join(f"{weight:.1%} × {label}" for label, _, weight in terms)
    return {"score": round(bounded(result), 2), "scores": scores, "explanation": reason,
            "groups": {"Matched required skills": sorted(matched), "Missing required skills": sorted(missing),
                       "Matched preferred skills": sorted(preferred & known),
                       "Missing preferred skills": sorted(preferred - known),
                       "Related skills (no exact credit)": [f"{s} relates to {t}" for t in sorted(similar) for s in similar[t]],
                       "Other mentions": job["other"], "Keywords": keywords}}
