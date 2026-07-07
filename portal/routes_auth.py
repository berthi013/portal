from urllib.parse import urljoin, urlparse

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from .extensions import db
from .models import User


auth_bp = Blueprint("auth", __name__)


def is_safe_url(target):
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in {"http", "https"} and ref_url.netloc == test_url.netloc


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        if current_user.role == "frontliner":
            return redirect(url_for("frontliner.dashboard"))
        return redirect(url_for("tenant.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password) or not user.is_active_account:
            flash("Username atau password tidak sesuai.", "danger")
            return render_template("auth/login.html", username=username), 401

        login_user(user, remember=bool(request.form.get("remember")))
        next_url = request.args.get("next")
        if next_url and is_safe_url(next_url):
            return redirect(next_url)
        if user.must_change_password:
            return redirect(url_for("auth.change_password"))
        if user.role == "frontliner":
            return redirect(url_for("frontliner.dashboard"))
        return redirect(url_for("tenant.dashboard"))

    return render_template("auth/login.html")


@auth_bp.route("/ubah-password", methods=["GET", "POST"])
def change_password():
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not current_user.check_password(current_password):
            flash("Password saat ini tidak sesuai.", "danger")
        elif len(new_password) < 8:
            flash("Password baru minimal 8 karakter.", "danger")
        elif new_password != confirm_password:
            flash("Konfirmasi password baru tidak sama.", "danger")
        else:
            current_user.set_password(new_password)
            current_user.must_change_password = False
            db.session.commit()
            flash("Password berhasil diubah.", "success")
            if current_user.role == "frontliner":
                return redirect(url_for("frontliner.dashboard"))
            return redirect(url_for("tenant.dashboard"))

    return render_template("auth/change_password.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash("Anda telah keluar dari sistem.", "success")
    return redirect(url_for("public.home"))
