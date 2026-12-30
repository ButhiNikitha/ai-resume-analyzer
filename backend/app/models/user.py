from sqlalchemy import func

from ..extensions import db


class Entity:
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, nullable=False, server_default=func.now())


class User(Entity, db.Model):
    __tablename__ = "users"
    email = db.Column(db.String(254), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    version = db.Column(db.Integer, nullable=False, default=1)

    def public(self):
        return {"id": self.id, "email": self.email, "name": self.name}
