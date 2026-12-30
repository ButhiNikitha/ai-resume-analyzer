import pytest
from app.ai_engine.scoring import score, similarity
from app.ai_engine.jobs import parse_job
from app.ai_engine.skills import extract


def compare(text, description, config):
    return score(text, description, extract(text), parse_job({"description":description}), config)


def test_real_similarity(app):
    assert similarity("React.js JS", "React JavaScript")[0] == pytest.approx(100)
    assert similarity("Flask", "AWS")[0] == 0
    report = compare("Built Flask services using Python and Angular.", "Required: Python, React", app.config)
    assert report["scores"]["Required skills"] == 50
    assert report["score"] == round(35 + .3 * report["scores"]["TF-IDF cosine similarity"], 2)
    assert report["groups"]["Missing required skills"] == ["React"]
    assert report["groups"]["Related skills (no exact credit)"]
    other = compare("Data analyst Python", "Data analyst Python", app.config)
    assert other["scores"]["Required skills"] is None
    assert other["score"] == 100
    with pytest.raises(ValueError):
        compare("", "Developer", app.config)
    with pytest.raises(ValueError):
        compare("SQL", "Required SQL", dict(app.config, TFIDF_WEIGHT=-1))
