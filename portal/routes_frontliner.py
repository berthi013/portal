from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func, or_

from .extensions import db
from .models import InventoryTransaction, Invoice, LoadingRequest, Message, ServiceRequest, Tenant, User, utcnow
from .utils import generate_code, normalize_phone, parse_local_datetime, role_required


frontliner_bp = Blueprint("frontliner", __name__, url_prefix="/frontliner")


@frontliner_bp.route("/")
@role_required("frontliner")
def dashboard():
    counts = {
        "pending": ServiceRequest.query.filter_by(status="pending").count(),
        "processed": ServiceRequest.query.filter_by(status="processed").count(),
        "approved": ServiceRequest.query.filter_by(status="approved").count(),
        "tenants": Tenant.query.filter_by(is_active=True).count(),
    }
    recent_requests = ServiceRequest.query.order_by(ServiceRequest.created_at.desc()).limit(8).all()
    loading_queue = (
        LoadingRequest.query.filter(LoadingRequest.status.in_(["pending", "scheduled"]))
        .order_by(LoadingRequest.planned_at.asc())
        .limit(8)
        .all()
    )
    return render_template(
        "frontliner/dashboard.html", counts=counts, recent_requests=recent_requests, loading_queue=loading_queue
    )


@frontliner_bp.route("/pengajuan")
@role_required("frontliner")
def applications():
    query = ServiceRequest.query
    selected_status = request.args.get("status")
    keyword = request.args.get("q", "").strip()
    if selected_status in {"pending", "processed", "approved", "rejected", "revision"}:
        query = query.filter_by(status=selected_status)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            or_(
                ServiceRequest.request_code.ilike(like),
                ServiceRequest.full_name.ilike(like),
                ServiceRequest.company_name.ilike(like),
                ServiceRequest.whatsapp.ilike(like),
            )
        )
    rows = query.order_by(ServiceRequest.created_at.desc()).all()
    return render_template(
        "frontliner/applications.html", rows=rows, selected_status=selected_status, keyword=keyword
    )


@frontliner_bp.route("/pengajuan/<int:request_id>", methods=["GET", "POST"])
@role_required("frontliner")
def application_detail(request_id):
    submission = ServiceRequest.query.get_or_404(request_id)
    generated_credentials = None

    if request.method == "POST":
        status = request.form.get("status", "")
        if status not in {"pending", "processed", "approved", "rejected", "revision"}:
            flash("Status tidak valid.", "danger")
            return redirect(url_for("frontliner.application_detail", request_id=request_id))

        submission.status = status
        submission.frontliner_note = request.form.get("frontliner_note", "").strip() or None

        if status == "approved" and not submission.tenant_id:
            username = request.form.get("username", "").strip() or normalize_phone(submission.whatsapp)
            initial_password = request.form.get("initial_password", "")
            tenant_name = request.form.get("tenant_name", "").strip() or submission.full_name
            tenant_code = request.form.get("tenant_code", "").strip().upper() or generate_code("TNT")

            if len(initial_password) < 8:
                flash("Untuk persetujuan pertama, password awal minimal 8 karakter.", "danger")
                return render_template("frontliner/application_detail.html", submission=submission), 400
            if User.query.filter_by(username=username).first():
                flash("Username tersebut sudah digunakan.", "danger")
                return render_template("frontliner/application_detail.html", submission=submission), 400
            if Tenant.query.filter_by(tenant_code=tenant_code).first():
                flash("ID Tenant tersebut sudah digunakan.", "danger")
                return render_template("frontliner/application_detail.html", submission=submission), 400

            tenant = Tenant(
                tenant_code=tenant_code,
                name=tenant_name,
                company_name=submission.company_name,
                phone=submission.whatsapp,
                email=submission.email,
                customer_type=submission.customer_type,
                approved_at=utcnow(),
            )
            db.session.add(tenant)
            db.session.flush()

            user = User(
                username=username,
                full_name=tenant_name,
                phone=submission.whatsapp,
                role="tenant",
                tenant_id=tenant.id,
                must_change_password=True,
            )
            user.set_password(initial_password)
            db.session.add(user)
            submission.tenant_id = tenant.id
            generated_credentials = {
                "username": username,
                "password": initial_password,
                "tenant_code": tenant_code,
            }

        db.session.commit()
        flash("Pengajuan berhasil diperbarui.", "success")
        return render_template(
            "frontliner/application_detail.html",
            submission=submission,
            generated_credentials=generated_credentials,
        )

    return render_template("frontliner/application_detail.html", submission=submission)


@frontliner_bp.route("/tenant")
@role_required("frontliner")
def tenants():
    keyword = request.args.get("q", "").strip()
    query = Tenant.query
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            or_(
                Tenant.tenant_code.ilike(like),
                Tenant.name.ilike(like),
                Tenant.company_name.ilike(like),
                Tenant.phone.ilike(like),
            )
        )
    rows = query.order_by(Tenant.approved_at.desc()).all()
    return render_template("frontliner/tenants.html", rows=rows, keyword=keyword)


@frontliner_bp.route("/tenant/<int:tenant_id>", methods=["GET", "POST"])
@role_required("frontliner")
def tenant_detail(tenant_id):
    tenant = Tenant.query.get_or_404(tenant_id)

    if request.method == "POST":
        action = request.form.get("action")

        if action == "transaction":
            try:
                quantity = Decimal(request.form.get("quantity", "0"))
                occurred_at = parse_local_datetime(request.form.get("occurred_at", ""))
            except (InvalidOperation, ValueError):
                flash("Jumlah atau waktu aktivitas tidak valid.", "danger")
            else:
                transaction_type = request.form.get("transaction_type")
                item_name = request.form.get("item_name", "").strip()
                if transaction_type not in {"inbound", "outbound"} or not item_name or quantity <= 0:
                    flash("Lengkapi data aktivitas barang dengan benar.", "danger")
                else:
                    db.session.add(
                        InventoryTransaction(
                            tenant_id=tenant.id,
                            transaction_type=transaction_type,
                            item_name=item_name,
                            quantity=quantity,
                            unit=request.form.get("unit", "unit").strip() or "unit",
                            reference_no=request.form.get("reference_no", "").strip() or None,
                            occurred_at=occurred_at,
                            notes=request.form.get("notes", "").strip() or None,
                            created_by=current_user.id,
                        )
                    )
                    db.session.commit()
                    flash("Aktivitas barang berhasil ditambahkan.", "success")
                    return redirect(url_for("frontliner.tenant_detail", tenant_id=tenant.id))

        elif action == "invoice":
            try:
                amount = Decimal(request.form.get("amount", "0"))
                due_date = datetime.strptime(request.form.get("due_date", ""), "%Y-%m-%d").date()
            except (InvalidOperation, ValueError):
                flash("Nominal atau tanggal jatuh tempo tidak valid.", "danger")
            else:
                description = request.form.get("description", "").strip()
                invoice_no = request.form.get("invoice_no", "").strip().upper() or generate_code("INV")
                if not description or amount <= 0:
                    flash("Deskripsi dan nominal invoice wajib diisi.", "danger")
                elif Invoice.query.filter_by(invoice_no=invoice_no).first():
                    flash("Nomor invoice sudah digunakan.", "danger")
                else:
                    db.session.add(
                        Invoice(
                            tenant_id=tenant.id,
                            invoice_no=invoice_no,
                            description=description,
                            amount=amount,
                            due_date=due_date,
                            status="unpaid",
                        )
                    )
                    db.session.commit()
                    flash("Invoice berhasil dibuat.", "success")
                    return redirect(url_for("frontliner.tenant_detail", tenant_id=tenant.id))

        elif action == "message":
            body = request.form.get("body", "").strip()
            if not body:
                flash("Pesan tidak boleh kosong.", "danger")
            else:
                db.session.add(Message(tenant_id=tenant.id, sender_user_id=current_user.id, body=body))
                db.session.commit()
                return redirect(url_for("frontliner.tenant_detail", tenant_id=tenant.id, tab="chat"))

    transactions = (
        InventoryTransaction.query.filter_by(tenant_id=tenant.id)
        .order_by(InventoryTransaction.occurred_at.desc())
        .limit(20)
        .all()
    )
    invoices = Invoice.query.filter_by(tenant_id=tenant.id).order_by(Invoice.created_at.desc()).all()
    loading_rows = LoadingRequest.query.filter_by(tenant_id=tenant.id).order_by(LoadingRequest.created_at.desc()).all()
    messages = Message.query.filter_by(tenant_id=tenant.id).order_by(Message.created_at.asc()).all()
    return render_template(
        "frontliner/tenant_detail.html",
        tenant=tenant,
        transactions=transactions,
        invoices=invoices,
        loading_rows=loading_rows,
        messages=messages,
        active_tab=request.args.get("tab", "activity"),
    )


@frontliner_bp.route("/loading/<int:loading_id>/status", methods=["POST"])
@role_required("frontliner")
def update_loading_status(loading_id):
    row = LoadingRequest.query.get_or_404(loading_id)
    status = request.form.get("status", "")
    if status not in {"pending", "scheduled", "approved", "completed", "rejected", "cancelled"}:
        flash("Status loading/unloading tidak valid.", "danger")
    else:
        row.status = status
        db.session.commit()
        flash("Status loading/unloading diperbarui.", "success")
    return redirect(request.referrer or url_for("frontliner.dashboard"))


@frontliner_bp.route("/invoice/<int:invoice_id>/status", methods=["POST"])
@role_required("frontliner")
def update_invoice_status(invoice_id):
    row = Invoice.query.get_or_404(invoice_id)
    status = request.form.get("status", "")
    if status not in {"unpaid", "paid", "overdue", "cancelled"}:
        flash("Status invoice tidak valid.", "danger")
    else:
        row.status = status
        db.session.commit()
        flash("Status invoice diperbarui.", "success")
    return redirect(request.referrer or url_for("frontliner.dashboard"))
