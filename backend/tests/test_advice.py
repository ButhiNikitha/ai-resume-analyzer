from app.ai_engine.advice import recommend


def test_priority():
    report = {"groups":{"Missing required skills":["SQL"], "Missing preferred skills":["React"],
                        "Keywords":["analytics"], "Matched required skills":["Python"]}}
    advice = recommend(report, "Python developer", {})
    assert advice[0]["text"].startswith("SQL")
    assert advice[1]["text"].startswith("React")
    assert "analytics" in advice[-2]["text"]
    assert "Python" in advice[-1]["text"]
