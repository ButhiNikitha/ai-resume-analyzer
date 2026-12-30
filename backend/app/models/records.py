from sqlalchemy.dialects import mysql
from ..extensions import db
from .user import Entity


def link(target):
    return db.Column(db.Integer, db.ForeignKey(target + ".id", ondelete="CASCADE"),
                     index=True, nullable=False)


class Resume(Entity, db.Model):
    __tablename__ = "resumes"
    user_id = link("users")
    filename = db.Column(db.String(180), nullable=False)
    text = db.Column(db.Text().with_variant(mysql.MEDIUMTEXT(), "mysql"), nullable=False)
    info = db.Column(db.JSON, nullable=False)
    skills = db.relationship("Skill", cascade="all, delete-orphan", lazy="selectin")


class Skill(Entity, db.Model):
    __tablename__ = "extracted_skills"
    resume_id = link("resumes")
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(64), nullable=False)
    __table_args__ = (db.UniqueConstraint("resume_id", "name", name="uq_resume_skill"),)


class Job(Entity, db.Model):
    __tablename__ = "job_descriptions"
    user_id = link("users")
    resume_id = link("resumes")
    title = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text().with_variant(mysql.MEDIUMTEXT(), "mysql"), nullable=False)
    requirements = db.Column(db.JSON, nullable=False)


class Analysis(Entity, db.Model):
    __tablename__ = "analyses"
    job_id = link("job_descriptions")
    score = db.Column(db.Float, nullable=False)
    scores = db.Column(db.JSON, nullable=False)
    keywords = db.Column(db.JSON, nullable=False)
    explanation = db.Column(db.String(512), nullable=False)
    job = db.relationship("Job", lazy="joined")
    matches = db.relationship("Match", cascade="all, delete-orphan")
    advice = db.relationship("Recommendation", order_by="Recommendation.position", cascade="all, delete-orphan")
    __table_args__ = (db.UniqueConstraint("job_id", name="uq_report_job"),
                      db.CheckConstraint("score >= 0 AND score <= 100", name="valid_score"),)


class Match(Entity, db.Model):
    __tablename__ = "skill_matches"
    analysis_id = link("analyses")
    kind = db.Column(db.String(64), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    __table_args__ = (db.UniqueConstraint("analysis_id", "kind", "name", name="uq_match"),)


class Recommendation(Entity, db.Model):
    __tablename__ = "recommendations"
    analysis_id = link("analyses")
    position = db.Column(db.Integer, nullable=False)
    text = db.Column(db.Text, nullable=False)
    url = db.Column(db.String(512))
    __table_args__ = (db.UniqueConstraint("analysis_id", "position", name="uq_position"),)
