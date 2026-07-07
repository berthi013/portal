from datetime import datetime
from pathlib import Path

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from .extensions import db
from .models import ServiceRequest
from .utils import allowed_file, generate_code, normalize_phone


public_bp = Blueprint("public", __name__)


@public_bp.app_template_filter("status_label")
def status_label(value):
    from .utils import STATUS_LABELS

    return STATUS_LABELS.get(value, value.replace("_", " ").title() if value else "-")


@public_bp.app_template_filter("rupiah")
def rupiah_filter(value):
    from .utils import rupiah

    return rupiah(value)


@public_bp.app_template_filter("local_dt")
def local_datetime(value, fmt="%d %b %Y, %H:%M"):
    if not value:
        return "-"
    return value.strftime(fmt)


@public_bp.route("/")
def home():
    return render_template("public/home.html")


@public_bp.route("/daftar", methods=["GET", "POST"])
def apply_request():
    if request.method == "POST":
        required = {
            "full_name": "Nama lengkap",
            "whatsapp": "Nomor WhatsApp",
            "customer_type": "Jenis customer",
            "service_type": "Layanan",
            "item_type": "Jenis barang/kendaraan",
        }
        errors = []
        for field, label in required.items():
            if not request.form.get(field, "").strip():
                errors.append(f"{label} wajib diisi.")

        planned_date = None
        if request.form.get("planned_date"):
            try:
                planned_date = datetime.strptime(request.form["planned_date"], "%Y-%m-%d").date()
            except ValueError:
                errors.append("Tanggal rencana masuk tidak valid.")

        uploaded = request.files.get("photo")
        saved_filename = None
        if uploaded and uploaded.filename:
            if not allowed_file(uploaded.filename):
                errors.append("Lampiran hanya boleh PNG, JPG, JPEG, WEBP, atau PDF.")
            else:
                original = secure_filename(uploaded.filename)
                suffix = Path(original).suffix.lower()
                saved_filename = f"{generate_code('FILE')}{suffix}"

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("public/apply.html", form=request.form), 400

        if uploaded and uploaded.filename and saved_filename:
            uploaded.save(Path(current_app.config["UPLOAD_FOLDER"]) / saved_filename)

        submission = ServiceRequest(
            request_code=generate_code("REQ"),
            full_name=request.form["full_name"].strip(),
            company_name=request.form.get("company_name", "").strip() or None,
            whatsapp=normalize_phone(request.form["whatsapp"]),
            email=request.form.get("email", "").strip() or None,
            customer_type=request.form["customer_type"],
            service_type=request.form["service_type"],
            item_type=request.form["item_type"].strip(),
            quantity_estimate=request.form.get("quantity_estimate", "").strip() or None,
            size_estimate=request.form.get("size_estimate", "").strip() or None,
            planned_date=planned_date,
            notes=request.form.get("notes", "").strip() or None,
            photo_filename=saved_filename,
            status="pending",
        )
        db.session.add(submission)
        db.session.commit()
        return redirect(url_for("public.request_success", request_code=submission.request_code))

    return render_template("public/apply.html", form={})


@public_bp.route("/pengajuan-berhasil/<request_code>")
def request_success(request_code):
    submission = ServiceRequest.query.filter_by(request_code=request_code).first_or_404()
    return render_template("public/success.html", submission=submission)


@public_bp.route("/cek-pengajuan", methods=["GET", "POST"])
def check_request():
    submission = None
    if request.method == "POST":
        code = request.form.get("request_code", "").strip().upper()
        phone = normalize_phone(request.form.get("whatsapp", ""))
        submission = ServiceRequest.query.filter_by(request_code=code, whatsapp=phone).first()
        if not submission:
            flash("Kode pengajuan atau nomor WhatsApp tidak cocok.", "danger")
    return render_template("public/check_request.html", submission=submission)
