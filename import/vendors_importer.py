import sys
import os
sys.path.append(os.path.abspath(".."))  # Adds parent folder to Python path

import json
import math
from prettychs.db import db
from prettychs.models import Vendor
from flask import Flask

# Helper to sanitize NaN values
def sanitize(value):
    if isinstance(value, float) and math.isnan(value):
        return None
    return value

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://prettychs01db:S1mpL3gooD@localhost/prettychs'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    with open("vendors_normalized_output.json") as f:
        vendor_data = json.load(f)

    for data in vendor_data:
        vendor = Vendor(
            company_name=sanitize(data.get("company_name")),
            contact_name=sanitize(data.get("contact_name")),
            email=sanitize(data.get("email")),
            phone=sanitize(data.get("phone")),
            preferred_contact="email",  # default
            tax_id_type=sanitize(data.get("tax_id_type")),
            tax_id_number=sanitize(data.get("tax_id_number")),
            street_address=sanitize(data.get("street_address")),
            city=sanitize(data.get("city")),
            state=sanitize(data.get("state")),
            zip_code=sanitize(data.get("zip_code")),
            service_type=sanitize(data.get("service_type")),
            batch=sanitize(data.get("batch")),
            coi_uploaded=sanitize(data.get("coi_uploaded", False)),
            coi_expiration=sanitize(data.get("coi_expiration")),
            license_number=sanitize(data.get("license_number")),
            license_issue_date=sanitize(data.get("license_issue_date")),
            license_expiration_date=sanitize(data.get("license_expiration_date")),
            issue_state=sanitize(data.get("issue_state")),
            background_check_consent=sanitize(data.get("background_check_consent")),
            created_at=sanitize(data.get("created_at"))
        )
        db.session.add(vendor)

    db.session.commit()
    print("✅ Vendors imported successfully.")