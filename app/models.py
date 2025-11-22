# -------------------------------
# 🌱 Models Setup
# -------------------------------

from datetime import datetime
from .db import db
from flask_login import UserMixin
from sqlalchemy import Enum

# -------------------------------
# 🌱 Vendor ↔ ServiceType Relationship
# -------------------------------

class VendorServices(db.Model):
    __tablename__ = "vendor_services"

    vendor_id = db.Column(db.Integer, db.ForeignKey("vendors.id"), primary_key=True)
    service_type_id = db.Column(db.Integer, db.ForeignKey("service_types.id"), primary_key=True)

    vendor = db.relationship("Vendor", back_populates="services")
    service_type = db.relationship("ServiceTypes", back_populates="vendors")


class VendorStaging(db.Model):
    __tablename__ = "vendors_staging"   # plural to match MySQL
    id = db.Column(db.Integer, primary_key=True)
    vendor_name = db.Column(db.String(255))
    # add other fields


class Vendor(db.Model):
    __tablename__ = "vendors"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    company_name = db.Column(db.String(255))
    contact_name = db.Column(db.String(255))

    # Core info
    street_address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state_code = db.Column(db.String(10), nullable=False)
    county_id = db.Column(db.Integer, nullable=True)
    zip_code = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    preferred_contact_method = db.Column(db.String(20), nullable=True)

    # Licensing
    license_number = db.Column(db.String(50), nullable=True)
    issue_date = db.Column(db.Date, nullable=True)
    exp_date = db.Column(db.Date, nullable=True)
    issue_state = db.Column(db.String(10), nullable=True)

    # Background check
    background_check = db.Column(db.Boolean, default=False)
    background_consent = db.Column(db.Boolean, nullable=True)
    background_check_passed = db.Column(db.Boolean, default=False)
    background_check_date = db.Column(db.DateTime, nullable=True)

    # Tax info
    tax_id_type = db.Column(db.String(10), nullable=True)
    tax_id_number = db.Column(db.String(50), nullable=True)

    # Business license
    business_license_number = db.Column(db.String(50), nullable=True)
    business_license_expiration = db.Column(db.Date, nullable=True)
    business_license_file = db.Column(db.String(255), nullable=True)

    # Insurance
    wc_expiration = db.Column(db.Date, nullable=True)
    wc_file = db.Column(db.String(255), nullable=True)
    gl_expiration = db.Column(db.Date, nullable=True)
    gl_file = db.Column(db.String(255), nullable=True)
    auto_liability_expiration = db.Column(db.Date, nullable=True)
    al_file = db.Column(db.String(255), nullable=True)

    # Vendor lifecycle status
    vendor_status = db.Column(
        Enum("active", "pending", "inactive", name="vendor_status_enum"),
        default="active",
        nullable=False
    )

    # COI
    coi_uploaded = db.Column(db.Boolean, nullable=True)
    coi_expiration = db.Column(db.Date, nullable=True)
    coi_file_path = db.Column(db.String(255), nullable=True)

    # Audit timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to service types (through VendorServices)
    services = db.relationship("VendorServices", back_populates="vendor")

    def __repr__(self):
        return f"<Vendor id={self.id} email={self.email}>"

class COIRenewal(db.Model):
    __tablename__ = "coi_renewals"
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id"))
    expiry_date = db.Column(db.Date)
    batch = db.relationship("Batch", backref="coi_renewals")


class COIReminderLog(db.Model):
    __tablename__ = "coi_reminder_log"

    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendors.id"), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id"), nullable=False)
    sent_date = db.Column(db.Date)
    method = db.Column(db.String(50))
    status = db.Column(db.String(50))
    notes = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    vendor = db.relationship("Vendor", backref="coi_reminders")
    batch = db.relationship("Batch", backref="coi_reminder_logs")


class State(db.Model):
    __tablename__ = "states"
    id = db.Column(db.Integer, primary_key=True)
    state_code = db.Column(db.String(2), unique=True, nullable=False)
    state_name = db.Column(db.String(50), nullable=False)


class County(db.Model):
    __tablename__ = "counties"   # standardized to plural
    id = db.Column(db.Integer, primary_key=True)
    county_name = db.Column(db.String(100), nullable=False)
    county_fips = db.Column(db.String(10))
    population = db.Column(db.Integer)
    state_code = db.Column(db.String(10), db.ForeignKey("states.state_code"))


# -------------------------------
# 🌱 ServiceType
# -------------------------------

class ServiceTypes(db.Model):
    __tablename__ = "service_types"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    requires_certification = db.Column(db.Boolean, default=False)

    vendors = db.relationship("VendorServices", back_populates="service_type")


class Batch(db.Model):
    __tablename__ = "batches"
    id = db.Column(db.Integer, primary_key=True)
    batch_code = db.Column(db.String(50), unique=True, nullable=False)
    country_code = db.Column(db.String(2), nullable=False)
    state_code = db.Column(db.String(2), nullable=False)
    county_name = db.Column(db.String(100), nullable=False)
    vendor_initials = db.Column(db.String(10), nullable=False)
    sequence_number = db.Column(db.Integer, nullable=False)
    client_company = db.Column(db.String(100))


class Client(db.Model):
    __tablename__ = "clients"   # plural to match MySQL
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    company_name = db.Column(db.String(100))
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    state_code = db.Column(db.String(2), nullable=False)
    county = db.Column(db.String(100), nullable=False)
    zip_code = db.Column(db.String(10), nullable=False)
    client_type = db.Column(db.String(50), nullable=False)
    preferred_service = db.Column(db.String(10), nullable=False)


class User(db.Model, UserMixin):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'vendor', 'client'
    active = db.Column(db.Boolean, default=True)
    reset_token = db.Column(db.String(100), nullable=True)


class WorkOrders(db.Model):
    __tablename__ = "work_orders"

    id = db.Column(db.Integer, primary_key=True)
    country_code = db.Column(db.String(10))
    state_code = db.Column(db.String(10))
    county_code = db.Column(db.String(10))  # consider FK to counties.id
    vendor_initials = db.Column(db.String(10))
    unique_number = db.Column(db.String(20))
    service_type_id = db.Column(db.Integer, db.ForeignKey("service_types.id"))
    other_service_input = db.Column(db.Text)
    estimated_cost = db.Column(db.Numeric(10, 2))
    payment_method = db.Column(db.String(50))
    billing_status = db.Column(db.String(50))
    submitted_at = db.Column(db.DateTime)


class DocumentRenewal(db.Model):
    __tablename__ = "document_renewal"
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendors.id"))
    document_type = db.Column(db.String(100))
    expiration_date = db.Column(db.Date)
    status = db.Column(db.String(50))

    vendor = db.relationship("Vendor", backref="document_renewals")