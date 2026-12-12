"""MediCare HMS - Flask API."""
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from app import models  # noqa: F401  (register tables)
from app.core import cache
from app.core.config import settings
from app.db import Base, SessionLocal
from app.seed import seed_defaults
from app.web import ApiError, close_db


def init_db() -> None:
    """The database is created programmatically from the models, then seeded with the admin + departments."""
    if settings.database_url.startswith("sqlite:///") and ":memory:" not in settings.database_url:
        Path(settings.database_url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    from app import db as dbmod
    Base.metadata.create_all(dbmod.engine)
    with SessionLocal() as s:
        seed_defaults(s)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    CORS(app, resources={r"/api/*": {"origins": settings.cors_list}})
    Path(settings.export_dir).mkdir(parents=True, exist_ok=True)

    from app.routes import admin, auth, common, doctor, patient
    for bp in (auth.bp, common.bp, admin.bp, doctor.bp, patient.bp):
        app.register_blueprint(bp)

    app.teardown_appcontext(close_db)

    @app.errorhandler(ApiError)
    def _api_error(e: ApiError):
        return jsonify({"detail": e.message, "field": e.field}), e.status

    # After `npm run build`, Flask also serves the Vue app, so one server is enough.
    dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"

    @app.errorhandler(404)
    def _not_found(_):
        if not request.path.startswith("/api") and (dist / "index.html").exists():
            target = dist / request.path.lstrip("/")
            if request.path != "/" and target.is_file():
                return send_from_directory(dist, request.path.lstrip("/"))
            return send_from_directory(dist, "index.html")
        return jsonify({"detail": "Not found."}), 404

    @app.errorhandler(405)
    def _not_allowed(_):
        return jsonify({"detail": "Method not allowed."}), 405

    @app.get("/api/health")
    def health():
        return {"status": "ok", "cache": cache.backend_name()}

    init_db()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
