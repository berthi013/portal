import re
import secrets
from datetime import datetime
from functools import wraps

from flask import abort, flash, redirect, request, url_for
from flask_login import current_user


ALLOWED_UPLOAD_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "pdf"}


STATUS_LABELS = {
    "pending": "Menunggu Verifikasi",
    "processed": "Diproses",
    "approved": "Disetujui",
    "rejected": "Ditolak",
    "revision": "Perlu Revisi",
    "scheduled": "Terjadwal",
    "completed": "Selesai",
    "cancelled": "Dibatalkan",
    "unpaid": "Belum Dibayar",
    "paid": "Dibayar",
    "overdue": "Jatuh Tempo",
}


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.login", next=request.url))
            if current_user.role not in roles:
                abort(403)
            if current_user.role == "tenant" and not current_user.tenant_id:
                flash("Akun tenant belum terhubung dengan data tenant.", "danger")
                return redirect(url_for("auth.logout"))
            return view(*args, **kwargs)

        return wrapped

    return decorator


def normalize_phone(value):
    digits = re.sub(r"\D", "", value or "")
    if digits.startswith("0"):
        return "62" + digits[1:]
    if digits.startswith("8"):
        return "62" + digits
    return digits


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_UPLOAD_EXTENSIONS


def generate_code(prefix):
    now = datetime.now().strftime("%Y%m%d")
    return f"{prefix}-{now}-{secrets.token_hex(3).upper()}"


def parse_local_datetime(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M")


def rupiah(value):
    try:
        number = float(value or 0)
    except (TypeError, ValueError):
        number = 0
    return "Rp {:,.0f}".format(number).replace(",", ".")
