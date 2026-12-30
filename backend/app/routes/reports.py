from flask import Blueprint, abort, current_app, request
from flask_jwt_extended import current_user, jwt_required
from sqlalchemy import select

from ..ai_engine.advice import recommend
from ..ai_engine.jobs import parse_job
from ..ai_engine.scoring import score
from ..ai_engine.skills import CATEGORY, extract
from ..extensions import db, limiter
from ..models.records import Analysis, Job, Match, Recommendation, Resume, Skill
from ..services.parser import DocumentError, parse
from ..utils.validation import field, payload

reports = Blueprint("reports", __name__)
GROUPS = ("Matched required skills", "Missing required skills", "Matched preferred skills",
          "Missing preferred skills", "Related skills (no exact credit)", "Other mentions")


def owned(model, key):
    item = db.session.scalar(select(model).filter_by(id=key, user_id=current_user.id))
    if not item:
        abort(404, "Record not found.")
    return item


def report_for(key):
    item = db.session.scalar(select(Analysis).join(Job).where(
        Job.user_id == current_user.id, Analysis.id == key))
    if not item:
        abort(404, "Report not found.")
    return item


def resume_details(row):
    return dict(id=row.id, filename=row.filename, info=row.info,
                skills=sorted(skill.name for skill in row.skills))


@reports.post("/resumes")
@limiter.limit("20 per minute")
@jwt_required()
def upload():
    try:
        parsed = parse(request.files.get("file"))
    except DocumentError as exc:
        abort(422, str(exc))
    skills = [Skill(name=s, category=CATEGORY[s]) for s in extract(parsed["text"])]
    row = Resume(**parsed, user_id=current_user.id, skills=skills)
    db.session.add(row)
    db.session.commit()
    return resume_details(row), 201


@reports.route("/resumes/<int:key>", methods=["GET", "DELETE"])
@jwt_required()
def resume(key):
    row = owned(Resume, key)
    if request.method == "DELETE":
        db.session.delete(row)
        db.session.commit()
        return "", 204
    return resume_details(row)


@reports.get("/jobs/<int:key>")
@jwt_required()
def job_details(key):
    row = owned(Job, key)
    return dict(id=row.id, title=row.title, company=row.company,
                description=row.description, requirements=row.requirements)


@reports.post("/analyses")
@limiter.limit("30 per minute")
@jwt_required()
def analyze():
    data = payload()
    if type(data.get("resume_id")) is not int or not 0 < data["resume_id"] <= 2147483647:
        abort(400, "Invalid resume ID.")
    source = owned(Resume, data["resume_id"])
    fields = {key: field(data, key) for key in ("required", "preferred", "experience", "qualifications")}
    fields["description"] = field(data, "description", 20000, True)
    job = Job(user_id=current_user.id, resume_id=source.id, title=field(data, "title", 150, True),
              company=field(data, "company", 150), description=fields["description"],
              requirements=parse_job(fields))
    try:
        result = score(source.text, job.description, {s.name for s in source.skills},
                       job.requirements, current_app.config)
    except ValueError as exc:
        abort(422, str(exc))
    groups = result.pop("groups")
    advice = recommend({"groups": groups}, source.text, source.info)
    row = Analysis(**result, job=job, keywords=groups["Keywords"])
    row.matches = [Match(kind=kind, name=name) for kind in GROUPS for name in groups[kind]]
    row.advice = [Recommendation(position=i, **entry) for i, entry in enumerate(advice)]
    db.session.add(row)
    db.session.commit()
    return {"id": row.id, "job_id": job.id}, 201


@reports.get("/analyses")
@jwt_required()
def history():
    rows = db.session.execute(select(Analysis.id, Analysis.score, Analysis.created_at,
                                     Job.title, Job.company, Job.resume_id).join(Job)
                              .where(Job.user_id == current_user.id).order_by(Analysis.id.desc()))
    resumes = db.session.execute(select(Resume.id, Resume.filename)
                                 .where(Resume.user_id == current_user.id).order_by(Resume.id.desc()))
    return {"rows": [dict(id=r.id, score=r.score, title=r.title, company=r.company,
                          resume_id=r.resume_id, date=r.created_at.isoformat() + "Z") for r in rows],
            "resumes": [dict(id=r.id, filename=r.filename) for r in resumes]}


@reports.route("/analyses/<int:key>", methods=["GET", "DELETE"])
@jwt_required()
def details(key):
    row = report_for(key)
    if request.method == "DELETE":
        db.session.delete(row.job)
        db.session.commit()
        return "", 204
    groups = {key: [] for key in GROUPS}
    for match in sorted(row.matches, key=lambda item: item.name):
        groups[match.kind].append(match.name)
    groups["Keywords"] = row.keywords
    return dict(id=row.id, title=row.job.title, job_id=row.job_id, score=row.score, scores=row.scores,
                groups=groups, explanation=row.explanation, requirements=row.job.requirements,
                recommendations=[dict(text=item.text, url=item.url) for item in row.advice])
