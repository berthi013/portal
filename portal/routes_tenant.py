from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func

from .extensions import db
from .models import InventoryTransaction, Invoice, LoadingRequest, Message
from .utils import generate_code, parse_local_datetime, role_required


tenant_bp = Blueprint("tenant", __name__, url_prefix="/tenant")


@tenant_bp.route("/")
@role_required("tenant")
def dashboard():
    tenant_id = current_user.tenant_id
    inbound_total = db.session.query(func.coalesce(func.sum(InventoryTransaction.quantity), 0)).filter_by(
        tenant_id=tenant_id, transaction_type="inbound"
    ).scalar()
    outbound_total = db.session.query(func.coalesce(func.sum(InventoryTransaction.quantity), 0)).filter_by(
        tenant_id=tenant_id, transaction_type="outbound"
    ).scalar()
    stored_total = max(float(inbound_total or 0) - float(outbound_total or 0), 0)
    recent_transactions = (
        InventoryTransaction.query.filter_by(tenant_id=tenant_id)
        .order_by(InventoryTransaction.occurred_at.desc())
        .limit(6)
        .all()
    )
    pending_loading = LoadingRequest.query.filter_by(tenant_id=tenant_id, status="pending").count()
    unpaid_invoices = Invoice.query.filter(
        Invoice.tenant_id == tenant_id,
        Invoice.status.in_(["unpaid", "overdue"]),
    ).all()
    unpaid_total = sum(float(item.amount) for item in unpaid_invoices)
    return render_template(
        "tenant/dashboard.html",
        inbound_total=inbound_total,
        outbound_total=outbound_total,
        stored_total=stored_total,
        recent_transactions=recent_transactions,
        pending_loading=pending_loading,
        unpaid_count=len(unpaid_invoices),
        unpaid_total=unpaid_total,
    )


@tenant_bp.route("/aktivitas")
@role_required("tenant")
def transactions():
    query = InventoryTransaction.query.filter_by(tenant_id=current_user.tenant_id)
    tx_type = request.args.get("type")
    if tx_type in {"inbound", "outbound"}:
        query = query.filter_by(transaction_type=tx_type)
    rows = query.order_by(InventoryTransaction.occurred_at.desc()).all()
    return render_template("tenant/transactions.html", rows=rows, selected_type=tx_type)


@tenant_bp.route("/loading", methods=["GET", "POST"])
@role_required("tenant")
def loading_requests():
    if request.method == "POST":
        try:
            planned_at = parse_local_datetime(request.form.get("planned_at", ""))
        except ValueError:
            flash("Tanggal dan jam rencana tidak valid.", "danger")
        else:
            item_description = request.form.get("item_description", "").strip()
            request_type = request.form.get("request_type", "")
            if request_type not in {"loading", "unloading"} or not item_description:
                flash("Jenis kegiatan dan deskripsi barang wajib diisi.", "danger")
            else:
                row = LoadingRequest(
                    tenant_id=current_user.tenant_id,
                    request_type=request_type,
                    planned_at=planned_at,
                    vehicle_info=request.form.get("vehicle_info", "").strip() or None,
                    item_description=item_description,
                    notes=request.form.get("notes", "").strip() or None,
                    status="pending",
                )
                db.session.add(row)
                db.session.commit()
                flash("Pengajuan loading/unloading berhasil dikirim.", "success")
                return redirect(url_for("tenant.loading_requests"))

    rows = (
        LoadingRequest.query.filter_by(tenant_id=current_user.tenant_id)
        .order_by(LoadingRequest.created_at.desc())
        .all()
    )
    return render_template("tenant/loading.html", rows=rows)


@tenant_bp.route("/tagihan")
@role_required("tenant")
def invoices():
    rows = Invoice.query.filter_by(tenant_id=current_user.tenant_id).order_by(Invoice.created_at.desc()).all()
    return render_template("tenant/invoices.html", rows=rows, today=date.today())


@tenant_bp.route("/chat", methods=["GET", "POST"])
@role_required("tenant")
def chat():
    if request.method == "POST":
        body = request.form.get("body", "").strip()
        if not body:
            flash("Pesan tidak boleh kosong.", "danger")
        elif len(body) > 2000:
            flash("Pesan terlalu panjang.", "danger")
        else:
            db.session.add(Message(tenant_id=current_user.tenant_id, sender_user_id=current_user.id, body=body))
            db.session.commit()
            return redirect(url_for("tenant.chat"))

    rows = Message.query.filter_by(tenant_id=current_user.tenant_id).order_by(Message.created_at.asc()).all()
    return render_template("tenant/chat.html", rows=rows)
