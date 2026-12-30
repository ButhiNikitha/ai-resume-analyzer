from io import BytesIO

from conftest import register, headers
from test_parser import sample, pdf


def test_flow(client, app):
    register(client)
    h = headers(client)
    base = "/api/v1/"
    for raw, name in [(pdf("Python developer"), "test.pdf"), (sample(), "test.docx")]:
        response = client.post(base + "resumes", headers=h, data={"file": (BytesIO(raw), name)})
        assert response.status_code == 201
        assert "Python" in response.json["skills"]
    key = response.json["id"]
    post = dict(title="Developer", description="Required: Python, React, SQL. Preferred: Docker.", resume_id=key)
    created = client.post(base + "analyses", json=post, headers=h)
    assert created.status_code == 201
    report = base + "analyses/" + str(created.json["id"])
    result = client.get(report).json
    assert result["groups"]["Missing required skills"] == ["SQL"]
    assert result["recommendations"][0]["text"].startswith("SQL")
    assert client.get(base + "analyses").json["rows"][0]["score"] == result["score"]
    other = app.test_client()
    register(other, "other@example.org")
    for path in (report, base + "resumes/" + str(key), base + "jobs/" + str(created.json["job_id"])):
        assert other.get(path).status_code == 404
    assert other.delete(report, headers=headers(other)).status_code == 404
    assert other.post(base + "analyses", headers=headers(other), json=post).status_code == 404
    assert client.delete(report, headers=h).status_code == 204
    assert client.get(report).status_code == 404
    assert client.delete(base + "resumes/" + str(key), headers=h).status_code == 204
