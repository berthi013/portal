import hmac
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request, session

from .extensions import db, login_manager


def create_app(test_config=None):
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)
    default_db = "sqlite:///" + str(Path(app.instance_path) / "tenant_portal.db")
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-ganti-saat-produksi"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", default_db),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MAX_CONTENT_LENGTH=int(os.getenv("MAX_CONTENT_LENGTH", 5 * 1024 * 1024)),
        UPLOAD_FOLDER=str(Path(app.root_path) / "uploads" / "applications"),
    )

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from .models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.context_processor
    def inject_csrf_token():
        def csrf_token():
            token = session.get("_csrf_token")
            if not token:
                token = secrets.token_urlsafe(32)
                session["_csrf_token"] = token
            return token

        return {"csrf_token": csrf_token}

    @app.before_request
    def csrf_protect():
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            expected = session.get("_csrf_token")
            supplied = request.form.get("_csrf_token") or request.headers.get("X-CSRF-Token")
            if not expected or not supplied or not hmac.compare_digest(expected, supplied):
                abort(400, description="Token keamanan formulir tidak valid. Muat ulang halaman dan coba lagi.")

    from .routes_auth import auth_bp
    from .routes_frontliner import frontliner_bp
    from .routes_public import public_bp
    from .routes_tenant import tenant_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tenant_bp)
    app.register_blueprint(frontliner_bp)

    @app.errorhandler(400)
    def bad_request(error):
        return render_template(
            "errors/error.html",
            code=400, title="Permintaan tidak valid", message=getattr(error, "description", "Periksa kembali data Anda.")
        ), 400

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            "errors/error.html",
            code=403, title="Akses ditolak", message="Anda tidak memiliki izin untuk membuka halaman ini."
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "errors/error.html",
            code=404, title="Halaman tidak ditemukan", message="Alamat yang dibuka tidak tersedia."
        ), 404

    return app
