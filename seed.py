from datetime import date, datetime, timedelta
from decimal import Decimal

from portal import create_app
from portal.extensions import db
from portal.models import InventoryTransaction, Invoice, LoadingRequest, Message, ServiceRequest, Tenant, User


app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    frontliner = User(
        username="frontliner",
        full_name="Frontliner Gudang KM 11",
        phone="6281953566860",
        role="frontliner",
        must_change_password=False,
    )
    frontliner.set_password("Frontliner123!")
    db.session.add(frontliner)
    db.session.flush()

    tenant = Tenant(
        tenant_code="TNT-DEMO-001",
        name="Ari Setiawan",
        company_name="PT Demo Logistik Jogja",
        phone="6281234567890",
        email="tenant@example.com",
        customer_type="Perusahaan",
        address="Yogyakarta",
    )
    db.session.add(tenant)
    db.session.flush()

    tenant_user = User(
        username="081234567890",
        full_name="Ari Setiawan",
        phone="6281234567890",
        role="tenant",
        tenant_id=tenant.id,
        must_change_password=False,
    )
    tenant_user.set_password("Tenant123!")
    db.session.add(tenant_user)
    db.session.flush()

    now = datetime.now()
    transactions = [
        InventoryTransaction(tenant_id=tenant.id, transaction_type="inbound", item_name="Sparepart Router", quantity=Decimal("80"), unit="karton", reference_no="BM-20260615-001", occurred_at=now - timedelta(days=4), created_by=frontliner.id),
        InventoryTransaction(tenant_id=tenant.id, transaction_type="outbound", item_name="Sparepart Router", quantity=Decimal("20"), unit="karton", reference_no="BK-20260617-001", occurred_at=now - timedelta(days=2), created_by=frontliner.id),
        InventoryTransaction(tenant_id=tenant.id, transaction_type="inbound", item_name="Material Instalasi", quantity=Decimal("15"), unit="set", reference_no="BM-20260618-003", occurred_at=now - timedelta(hours=20), created_by=frontliner.id),
        InventoryTransaction(tenant_id=tenant.id, transaction_type="outbound", item_name="Material Instalasi", quantity=Decimal("4"), unit="set", reference_no="DOBS2026061901", occurred_at=now - timedelta(hours=5), created_by=frontliner.id),
    ]
    db.session.add_all(transactions)

    db.session.add_all([
        Invoice(tenant_id=tenant.id, invoice_no="INV-DEMO-001", description="Sewa area gudang Juni 2026", amount=Decimal("1500000"), due_date=date.today() + timedelta(days=7), status="unpaid"),
        Invoice(tenant_id=tenant.id, invoice_no="INV-DEMO-000", description="Jasa bongkar muat", amount=Decimal("450000"), due_date=date.today() - timedelta(days=3), status="paid"),
    ])

    db.session.add(
        LoadingRequest(
            tenant_id=tenant.id,
            request_type="unloading",
            planned_at=now + timedelta(days=2),
            vehicle_info="Truk engkel AB 1234 XX",
            item_description="30 karton material instalasi",
            notes="Membutuhkan hand pallet",
            status="scheduled",
        )
    )

    db.session.add_all([
        Message(tenant_id=tenant.id, sender_user_id=tenant_user.id, body="Selamat siang, kami ingin konfirmasi jadwal unloading hari Minggu."),
        Message(tenant_id=tenant.id, sender_user_id=frontliner.id, body="Selamat siang. Jadwal sudah kami catat dan sementara berstatus terjadwal. Mohon kirim nomor plat kendaraan saat tersedia."),
    ])

    db.session.add_all([
        ServiceRequest(
            request_code="REQ-20260619-DEMO01",
            full_name="Sinta Maharani",
            company_name="CV Sinta Retail",
            whatsapp="628111222333",
            email="sinta@example.com",
            customer_type="UMKM",
            service_type="Penitipan Barang",
            item_type="Produk retail dalam karton",
            quantity_estimate="45 karton",
            size_estimate="10 m²",
            planned_date=date.today() + timedelta(days=5),
            notes="Membutuhkan jasa packing ulang.",
            status="pending",
        ),
        ServiceRequest(
            request_code="REQ-20260618-DEMO02",
            full_name="Budi Santoso",
            company_name=None,
            whatsapp="628222333444",
            customer_type="Pribadi",
            service_type="Penitipan Mobil",
            item_type="Toyota Alphard",
            quantity_estimate="1 unit",
            planned_date=date.today() + timedelta(days=2),
            status="processed",
            frontliner_note="Customer sudah dihubungi, menunggu konfirmasi durasi penitipan.",
        ),
    ])

    db.session.commit()

    print("Database demo berhasil dibuat.")
    print("Frontliner : frontliner / Frontliner123!")
    print("Tenant     : 081234567890 / Tenant123!")
