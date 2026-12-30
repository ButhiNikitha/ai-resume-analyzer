import re

from flask import Blueprint, abort, jsonify
from flask_jwt_extended import (create_access_token, create_refresh_token, current_user,
                                get_jwt, jwt_required, set_access_cookies,
                                set_refresh_cookies, unset_jwt_cookies)
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db, jwt, limiter
from ..models.user import User
from ..utils.validation import field, payload

auth = Blueprint("auth", __name__)
DUMMY_HASH = generate_password_hash("unusable")


@jwt.user_lookup_loader
def lookup(_header, claims):
    user = db.session.get(User, int(claims["sub"]))
    return user if user and user.version == claims.get("version") else None


@jwt.user_lookup_error_loader
def expired(_header, _claims):
    return {"error": "Session ended. Log in again."}, 401


@jwt.unauthorized_loader
@jwt.invalid_token_loader
def unauthorized(_reason):
    return {"error": "Authentication or CSRF check failed."}, 401


@jwt.expired_token_loader
def timeout(_header, _claims):
    return {"error": "Session expired."}, 401


def session_response(user, refresh=True):
    response = jsonify(user.public())
    args = dict(identity=str(user.id), additional_claims={"version": user.version})
    set_access_cookies(response, create_access_token(**args))
    if refresh:
        set_refresh_cookies(response, create_refresh_token(**args))
    return response


def password(data, key="password"):
    value = data.get(key)
    if not isinstance(value, str) or not 12 <= len(value) <= 128 or not value.strip():
        abort(400, "Use a password with 12 to 128 characters.")
    return value


@auth.post("/register")
@limiter.limit("5 per minute")
def register():
    data = payload()
    email = field(data, "email", 254, True).lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        abort(400, "Enter a valid email.")
    user = User(name=field(data, "name", 100, True), email=email,
                password_hash=generate_password_hash(password(data)))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        abort(409, "Unable to register this email.")
    return session_response(user), 201


@auth.post("/login")
@limiter.limit("10 per minute")
def login():
    data = payload()
    user = db.session.scalar(db.select(User).filter_by(email=field(data, "email", 254, True).lower()))
    valid = check_password_hash(user.password_hash if user else DUMMY_HASH, password(data))
    if not valid or not user:
        abort(401, "Invalid email or password.")
    return session_response(user)


@auth.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    return session_response(current_user, False)


@auth.post("/logout")
@jwt_required()
def logout():
    current_user.version = get_jwt()["version"] + 1
    db.session.commit()
    response = jsonify(ok=True)
    unset_jwt_cookies(response)
    return response


@auth.get("/profile")
@jwt_required()
def profile():
    return current_user.public()


@auth.patch("/profile")
@jwt_required()
def edit():
    current_user.name = field(payload(), "name", 100, True)
    db.session.commit()
    return current_user.public()


@auth.patch("/password")
@limiter.limit("5 per minute")
@jwt_required()
def change():
    data = payload()
    if not check_password_hash(current_user.password_hash, password(data, "current")):
        abort(403, "Incorrect current password.")
    current_user.password_hash = generate_password_hash(password(data))
    current_user.version += 1
    db.session.commit()
    return session_response(current_user)
