from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Tenant(db.Model):
    __tablename__ = "tenants"

    id = db.Column(db.Integer, primary_key=True)
    tenant_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    company_name = db.Column(db.String(160))
    phone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(160))
    customer_type = db.Column(db.String(50), nullable=False, default="Pribadi")
    address = db.Column(db.Text)
    approved_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    users = db.relationship("User", back_populates="tenant", lazy=True)
    transactions = db.relationship("InventoryTransaction", back_populates="tenant", lazy=True)
    loading_requests = db.relationship("LoadingRequest", back_populates="tenant", lazy=True)
    invoices = db.relationship("Invoice", back_populates="tenant", lazy=True)
    messages = db.relationship("Message", back_populates="tenant", lazy=True)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    role = db.Column(db.String(30), nullable=False, default="tenant")
    tenant_id = db.Column(db.Integer, db.ForeignKey("tenants.id"), nullable=True, index=True)
    is_active_account = db.Column(db.Boolean, default=True, nullable=False)
    must_change_password = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    tenant = db.relationship("Tenant", back_populates="users")
    sent_messages = db.relationship("Message", back_populates="sender", lazy=True)

    @property
    def is_active(self):
        return self.is_active_account

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class ServiceRequest(db.Model):
    __tablename__ = "service_requests"

    id = db.Column(db.Integer, primary_key=True)
    request_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    company_name = db.Column(db.String(160))
    whatsapp = db.Column(db.String(30), nullable=False, index=True)
    email = db.Column(db.String(160))
    customer_type = db.Column(db.String(50), nullable=False)
    service_type = db.Column(db.String(80), nullable=False)
    item_type = db.Column(db.String(160), nullable=False)
    quantity_estimate = db.Column(db.String(80))
    size_estimate = db.Column(db.String(120))
    planned_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    photo_filename = db.Column(db.String(255))
    status = db.Column(db.String(30), nullable=False, default="pending", index=True)
    frontliner_note = db.Column(db.Text)
    tenant_id = db.Column(db.Integer, db.ForeignKey("tenants.id"), nullable=True, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    tenant = db.relationship("Tenant")


class InventoryTransaction(db.Model):
    __tablename__ = "inventory_transactions"

    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True)
    transaction_type = db.Column(db.String(20), nullable=False, index=True)  # inbound / outbound
    item_name = db.Column(db.String(180), nullable=False)
    quantity = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    unit = db.Column(db.String(30), nullable=False, default="unit")
    reference_no = db.Column(db.String(80))
    occurred_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    tenant = db.relationship("Tenant", back_populates="transactions")


class LoadingRequest(db.Model):
    __tablename__ = "loading_requests"

    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True)
    request_type = db.Column(db.String(20), nullable=False)  # loading / unloading
    planned_at = db.Column(db.DateTime(timezone=True), nullable=False)
    vehicle_info = db.Column(db.String(160))
    item_description = db.Column(db.String(200), nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(30), nullable=False, default="pending", index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    tenant = db.relationship("Tenant", back_populates="loading_requests")


class Invoice(db.Model):
    __tablename__ = "invoices"

    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True)
    invoice_no = db.Column(db.String(60), unique=True, nullable=False, index=True)
    description = db.Column(db.String(220), nullable=False)
    amount = db.Column(db.Numeric(14, 2), nullable=False)
    due_date = db.Column(db.Date)
    status = db.Column(db.String(30), nullable=False, default="unpaid", index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    tenant = db.relationship("Tenant", back_populates="invoices")


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, db.ForeignKey("tenants.id"), nullable=False, index=True)
    sender_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    tenant = db.relationship("Tenant", back_populates="messages")
    sender = db.relationship("User", back_populates="sent_messages")
