from app.ai_engine.jobs import parse_job


def test_job():
    job = parse_job({"description": "We use AWS. Python required, React preferred.\nRequirements:\n"
                     "SQL and teamwork\nPreferred skills:\nDocker\nBachelor's degree and 2+ years experience"})
    assert job["required"] == ["Python", "SQL", "Teamwork"]
    assert job["preferred"] == ["Docker", "React"]
    assert job["other"] == ["AWS"]
    assert job["soft"] == ["Teamwork"]
    assert "2+" in job["experience"]
    assert "Bachelor" in job["qualifications"]
    assert not parse_job({"description": "React is not required. We use Java."})["required"]
