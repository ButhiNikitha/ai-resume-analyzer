from pathlib import Path

from flask import Flask, abort, request, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from .config import settings
from .extensions import db, jwt, limiter, migrate
from .routes.reports import reports
from .routes.auth import auth


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(settings())
    app.config.update(overrides or {})
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)
    origin = app.config["FRONTEND_URL"]
    CORS(app, resources={r"/api/v1/.*": {"origins": [origin]}}, supports_credentials=True,
         allow_headers=["Content-Type", "X-CSRF-TOKEN"])
    app.register_blueprint(reports, url_prefix="/api/v1")
    app.register_blueprint(auth, url_prefix="/api/v1")

    @app.before_request
    def check_origin():
        if request.method not in ("GET", "OPTIONS", "HEAD") and request.origin and request.origin != origin:
            abort(403, "Origin not permitted.")

    @app.after_request
    def private(response):
        response.headers["Cache-Control"] = (
            "public, max-age=31536000, immutable"
            if request.path.startswith("/assets/") and response.status_code == 200 else "no-store"
        )
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        if app.config["PRODUCTION"]:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
            )
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.errorhandler(HTTPException)
    def invalid(error):
        return {"error": error.description}, error.code

    @app.errorhandler(Exception)
    def unexpected(error):
        db.session.rollback()
        app.logger.error("Request failed (%s)", type(error).__name__)
        return {"error": "Unable to complete the request."}, 500

    @app.get("/api/v1/health")
    def health():
        db.session.execute(db.text("SELECT 1"))
        return {"status": "ok"}

    public = Path(app.root_path).parent / "public"
    if public.is_dir():
        @app.get("/")
        @app.get("/<path:path>")
        def frontend(path=""):
            if path == "api" or path.startswith("api/"):
                abort(404)
            return send_from_directory(public, path if path.startswith("assets/") else "index.html")

    return app
