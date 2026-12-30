import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[1]


def settings():
    load_dotenv(ROOT / ".env")
    env = os.environ
    if env.get("APP_ENV") not in {"development", "production", "testing"}:
        raise RuntimeError("Set APP_ENV explicitly.")
    prod = env["APP_ENV"] == "production"
    origin = env["FRONTEND_URL"]
    if prod and (not env.get("DB_PASSWORD") or env["DB_PASSWORD"].startswith("replace")):
        raise RuntimeError("Configure a database password.")
    if prod and (not origin.startswith("https://") or env.get("FLASK_DEBUG") != "0"):
        raise RuntimeError("Production requires HTTPS and FLASK_DEBUG=0.")
    keys = [env["SECRET_KEY"], env["JWT_SECRET_KEY"]]
    if min(map(len, keys)) < 32 or keys[0] == keys[1] or any(k.startswith("replace") for k in keys):
        raise RuntimeError("Generate two independent secret keys.")
    url = URL.create("mysql+pymysql", username=env["DB_USER"], password=env["DB_PASSWORD"],
                     host=env["DB_HOST"], port=int(env["DB_PORT"]), database=env["DB_NAME"],
                     query={"charset": "utf8mb4"})
    options = {"pool_pre_ping": True, "hide_parameters": True}
    if prod:
        options["connect_args"] = {"ssl_ca": env["DB_CA"], "ssl_verify_cert": True,
                                   "ssl_verify_identity": True}
    limit = min(5, int(env.get("MAX_UPLOAD_SIZE_MB", 5))) * 1024 ** 2
    return dict(
        PRODUCTION=prod,
        SECRET_KEY=keys[0], JWT_SECRET_KEY=keys[1], FRONTEND_URL=origin,
        SQLALCHEMY_DATABASE_URI=url, SQLALCHEMY_ENGINE_OPTIONS=options,
        JWT_TOKEN_LOCATION=["cookies"], JWT_COOKIE_SECURE=prod, JWT_COOKIE_SAMESITE="Lax",
        JWT_COOKIE_CSRF_PROTECT=True, JWT_REFRESH_COOKIE_PATH="/api/v1/refresh",
        JWT_ACCESS_TOKEN_EXPIRES=timedelta(minutes=15), JWT_REFRESH_TOKEN_EXPIRES=timedelta(days=7),
        RATELIMIT_STORAGE_URI=env.get("RATELIMIT_STORAGE_URI", "memory://"),
        FILE_LIMIT=limit, MAX_CONTENT_LENGTH=limit + 65536,
        ALLOWED_EXTENSIONS=set(env.get("ALLOWED_EXTENSIONS", "pdf,docx").split(",")) & {"pdf", "docx"},
        ENABLE_SEMANTIC_MATCHING=env.get("ENABLE_SEMANTIC_MATCHING", "false").lower() == "true",
        SEMANTIC_MODEL=env.get("SEMANTIC_MODEL", "all-MiniLM-L6-v2"),
        **{key: float(env.get(key, value)) for key, value in {
            "SKILL_MATCH_WEIGHT": .7, "TFIDF_WEIGHT": .3, "ADVANCED_SKILL_WEIGHT": .6,
            "ADVANCED_TFIDF_WEIGHT": .2, "SEMANTIC_WEIGHT": .2}.items()}
    )
