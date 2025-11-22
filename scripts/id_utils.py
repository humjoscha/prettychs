from datetime import datetime
import re

# ✅ Client ID: CCCSSSNNNNN
def generate_client_id(country_code, state_code, client_number):
    return f"{str(country_code).zfill(3)}{str(state_code).zfill(3)}{str(client_number).zfill(5)}"

# ✅ Vendor ID: VNDNNN (sequential)
def generate_vendor_id_sequential(existing_vendors):
    if not existing_vendors:
        return "VND001"

    existing_ids = [v["vendor_id"] for v in existing_vendors if "vendor_id" in v]
    last_num = max(int(v.replace("VND", "")) for v in existing_ids)
    new_id = f"VND{last_num + 1:03}"
    print(f"🆕 Generated vendor ID: {new_id}")
    return new_id

# ✅ Work Order ID: SSSHHHHHNNNNN
def generate_work_order(state_code, house_number, wo_number):
    return f"{str(state_code).zfill(3)}{str(house_number).zfill(5)}{str(wo_number).zfill(5)}"

# ✅ COI Format: TYPESSSYYYYMMDD
def format_coi(coi_type, state_code, exp_date):
    return f"{coi_type.upper()}{str(state_code).zfill(3)}{exp_date.strftime('%Y%m%d')}"

# ✅ License Format: SSSNDDDDDDDDDDDDDYYYYMMDD
def format_license(state_code, lic_type_code, lic_desc, exp_date):
    desc = lic_desc[:15].replace(' ', '_')
    return f"{str(state_code).zfill(3)}{str(lic_type_code)}{desc}{exp_date.strftime('%Y%m%d')}"

# ✅ Validation examples
def validate_client_id(client_id):
    return re.match(r'^\d{3}[A-Z0-9]{3}\d{5}$', client_id)

def validate_vendor_id(vendor_id):
    return re.match(r'^\d{3}[A-Z]{3}\d{5}$', vendor_id)

def validate_work_order(work_order_id):
    return re.match(r'^\d{3}\d{5}\d{5}$', work_order_id)

from prettychs.models import County, Vendor

def generate_batch_id(state_code, county_name, vendor_name):
    initials = ''.join([word[0].upper() for word in vendor_name.split() if word])

    county = County.query.filter_by(state_code=state_code, county_name=county_name).first()
    fips = county.county_fips if county else '00000'

    last_vendor = Vendor.query.order_by(Vendor.id.desc()).first()
    sequence = str((last_vendor.id + 1) if last_vendor else 1).zfill(4)

    batch_id = f"{state_code}-{fips}-{initials}-{sequence}"
    return batch_id