import pandas as pd
import json

def normalize_vendor_data(file_path):
    df = pd.read_excel(file_path)

    vendors = []

    for _, row in df.iterrows():
        vendor = {
            "company_name": row.get("Client Name") or row.get("Provider"),
            "contact_name": f"{row.get('Contact First Name', '')} {row.get('Contact Last Name', '')}".strip(),
            "email": extract_email(row.get("Contact Email", "")),
            "phone": row.get("Contact Phone") or row.get("Phone"),
            "tax_id_type": infer_tax_id_type(row.get("EIN") or row.get("SSN") or row.get("ITIN")),
            "tax_id_number": row.get("EIN") or row.get("SSN") or row.get("ITIN"),
            "street_address": row.get("Client Street Address"),
            "city": row.get("City"),
            "state": row.get("State"),
            "zip_code": str(row.get("Zip-Code")),
            "service_type": infer_service_type(row),
            "batch": "Fall2025",
            "coi_uploaded": True
        }
        vendors.append(vendor)

    return vendors

def extract_email(raw):
    if not isinstance(raw, str):
        return ""
    if "<" in raw and ">" in raw:
        return raw.split("<")[1].split(">")[0]
    return raw.strip()

def infer_tax_id_type(value):
    if not value:
        return ""
    if "-" in value and len(value) == 10:
        return "EIN"
    elif "-" in value and len(value) == 11:
        return "SSN"
    elif "ITIN" in str(value).upper():
        return "ITIN"
    return "EIN"

def infer_service_type(row):
    desc = str(row.get("Description", "")).lower()
    if "carpet" in desc:
        return "Carpet Cleaning"
    elif "paint" in desc:
        return "Painting"
    elif "handyman" in desc:
        return "Handyman"
    elif "landscaping" in desc:
        return "Landscaping"
    elif "pressure" in desc:
        return "Pressure Washing"
    return "General Services"

# Example usage
file_path = "vendors_raw_oct2025.xlsx"
output_path = "vendors_normalized_output.json"
normalized = normalize_vendor_data(file_path)

# Save to JSON
with open(output_path, "w") as f:
    json.dump(normalized, f, indent=2)

print("✅ Vendor data normalized and saved.")