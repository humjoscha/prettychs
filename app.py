from flask import Flask, request, render_template, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import json
from io import BytesIO
from scripts.id_utils import generate_vendor_id_sequential as generate_vendor_id, format_coi
from scripts.duplicate_utils import is_duplicate
from scripts.file_utils import get_file_hash
from flask_mysqldb import MySQL
import random

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# ✅ MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'your_mysql_user'
app.config['MYSQL_PASSWORD'] = 'your_mysql_password'
app.config['MYSQL_DB'] = 'prettychs'

mysql = MySQL(app)

# ✅ Paths
VENDOR_DATA_PATH = 'data/vendor_data.json'
MERGE_LOG_PATH = 'data/merge_log.json'
RENEWAL_LOG_PATH = 'data/renewal_log.json'
COI_UPLOAD_DIR = os.path.join(app.config['UPLOAD_FOLDER'], 'coi_files')
LICENSE_UPLOAD_DIR = os.path.join(app.config['UPLOAD_FOLDER'], 'license_files')

# ✅ Ensure upload directories exist
os.makedirs(COI_UPLOAD_DIR, exist_ok=True)
os.makedirs(LICENSE_UPLOAD_DIR, exist_ok=True)

# ✅ Global lists for renewal tracking
uploaded_files = []
renewal_history = []

# ✅ Helper: Generate Payment ID
def generate_payment_id():
    return f"PAY{random.randint(100, 999)}"

@app.route('/vendor/register', methods=['GET', 'POST'])
def vendor_register():
    if request.method == 'POST':
        if os.path.exists(VENDOR_DATA_PATH):
            with open(VENDOR_DATA_PATH, 'r') as f:
                vendors = json.load(f)
        else:
            vendors = []

        new_vendor = {
            "company_name": request.form.get("company_name"),
            "contact_name": request.form.get("contact_name"),
            "email": request.form.get("email"),
            "phone": request.form.get("phone"),
            "service_type_id": request.form.get("service_type_id"),
            "service_regions": request.form.get("service_regions"),
            "opt_in_assistance": (request.form.get("opt_in_assistance") or "no").lower(),
            "preferred_contact_method": request.form.get("preferred_contact_method"),
            "tax_id": request.form.get("tax_id"),
            "business_license_number": request.form.get("business_license_number"),
            "license_expiration_date": request.form.get("license_expiration_date"),
            "coi_certificates": []
        }

        license_file = request.files.get("license_file")

        if new_vendor.get("business_license_number"):
            if not new_vendor.get("license_expiration_date") or not license_file:
                return "License expiration date and file are required when providing a license number", 400

        if not new_vendor.get("tax_id"):
            return "Tax ID is required for vendor registration", 400

        if new_vendor["opt_in_assistance"] == "yes":
            print(f"✅ Vendor '{new_vendor['company_name']}' opted in for PrettyCHS assistance.")

        print("Received Tax ID:", new_vendor.get("tax_id"))
        print("✅ Loaded vendors:", type(vendors))

        if isinstance(vendors, list):
            print("🔍 First vendor record:", vendors[0] if vendors else "No vendors yet")
        else:
            print("⚠️ Unexpected vendors format:", vendors)

        for coi_type in ['WC', 'GL', 'AL']:
            file = request.files.get(f"{coi_type.lower()}_coi")
            exp_date = request.form.get(f"{coi_type.lower()}_expiration")
            if file and exp_date:
                filename = f"{new_vendor['company_name'].replace(' ', '_')}_{coi_type}_COI_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secure_filename(file.filename)}"
                filepath = os.path.join(COI_UPLOAD_DIR, filename)
                file.save(filepath)
                new_vendor["coi_certificates"].append({
                    "type": coi_type,
                    "filename": filename,
                    "expiration_date": exp_date
                })
                try:
                    if datetime.strptime(exp_date, "%Y-%m-%d") < datetime.now():
                        print(f"⚠️ COI {coi_type} for {new_vendor['company_name']} is already expired.")
                except Exception as e:
                    print(f"⚠️ Error parsing COI expiration: {e}")

        license_file = request.files.get("license_file")
        if license_file:
            license_filename = f"{new_vendor['company_name'].replace(' ', '_')}_License_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secure_filename(license_file.filename)}"
            license_path = os.path.join(LICENSE_UPLOAD_DIR, license_filename)
            license_file.save(license_path)
            new_vendor["license_file"] = license_filename

        duplicates = [v for v in vendors if v["company_name"] == new_vendor["company_name"]]
        new_vendor["submission_type"] = "enhancement" if duplicates else "registration"

        if not duplicates:
            new_vendor["vendor_id"] = generate_vendor_id(vendors)

        if new_vendor["submission_type"] == "registration":
            if not new_vendor.get("contact_name") or not new_vendor.get("phone"):
                return "Contact Name and Phone are required for new vendor registration", 400

        if duplicates:
            existing = duplicates[0]
            if new_vendor == existing:
                print("✅ Auto-merge skipped—record already exists.")
            else:
                for key, value in new_vendor.items():
                    if value and not existing.get(key):
                        existing[key] = value
                existing["coi_certificates"].extend(new_vendor.get("coi_certificates", []))
                print(f"🔄 Merged new vendor data into existing record: {existing['vendor_id']}")

                merge_event = {
                    "timestamp": datetime.now().isoformat(),
                    "merged_into": existing["vendor_id"],
                    "fields_updated": [k for k in new_vendor if new_vendor[k] and not existing.get(k)],
                    "vendor_decision": "auto-merge",
                    "enhancement_type": "service_region or COI"
                }

                if os.path.exists(MERGE_LOG_PATH):
                    with open(MERGE_LOG_PATH, 'r') as f:
                        log = json.load(f)
                        if not isinstance(log, list):
                            log = []
                else:
                    log = []

                log.append(merge_event)

                with open(MERGE_LOG_PATH, 'w') as f:
                    json.dump(log, f, indent=2)
        else:
            vendors.append(new_vendor)
            print(f"✅ Registered new vendor: {new_vendor['vendor_id']}")

        with open(VENDOR_DATA_PATH, 'w') as f:
            json.dump(vendors, f, indent=2)

        return redirect(url_for('thank_you'))

    return render_template('vendor_registration.html')
	
	@app.route('/vendor/renew', methods=['GET', 'POST'])
def vendor_renew():
    vendor_name = request.form.get('vendor_name', 'Unknown_Vendor')
    vendor = {'company_name': vendor_name}

    if request.method == 'POST':
        coi_file = request.files.get('coi_file')
        new_expiration = request.form.get('COI_expiration_date')
        coi_type = request.form.get('coi_type', 'GEN')

        if not coi_file or not new_expiration:
            return "Missing file or expiration date", 400

        exp_date_obj = datetime.strptime(new_expiration, "%Y-%m-%d")
        if exp_date_obj < datetime.now():
            print(f"⚠️ Warning: Renewal COI ({coi_type}) for {vendor_name} is already expired.")

        formatted_name = format_coi(coi_type, 174, exp_date_obj)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        original_name = secure_filename(coi_file.filename)
        file_data = coi_file.read()
        coi_file.seek(0)
        file_size = len(file_data)
        file_hash = get_file_hash(BytesIO(file_data))

        filename = f"{formatted_name}_{vendor_name.replace(' ', '_')}_{timestamp}_{original_name}"
        coi_path = os.path.join(COI_UPLOAD_DIR, filename)

        is_duplicate = False
        for entry in uploaded_files:
            match_count = sum([
                entry['original_name'] == original_name,
                entry['size'] == file_size,
                entry['hash'] == file_hash
            ])
            if match_count >= 2:
                is_duplicate = True
                print(f"⚠️ Duplicate detected: {original_name} with {match_count}/3 match.")
                break

        uploaded_files.append({
            'hash': file_hash,
            'original_name': original_name,
            'size': file_size
        })

        coi_file.save(coi_path)

        renewal_entry = {
            'vendor': vendor_name,
            'coi_type': coi_type,
            'filename': filename if not is_duplicate else original_name,
            'expiration': new_expiration,
            'renewed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'Saved' if not is_duplicate else 'Pattern-Based Duplicate - Not Saved'
        }

        renewal_history.append(renewal_entry)
        print("✅ Appended renewal entry:", renewal_entry)

        if os.path.exists(RENEWAL_LOG_PATH):
            try:
                with open(RENEWAL_LOG_PATH, 'r') as f:
                    existing_renewals = json.load(f)
            except Exception as e:
                print(f"⚠️ Error loading renewal log: {e}")
                existing_renewals = []
        else:
            existing_renewals = []

        existing_renewals.append(renewal_entry)

        with open(RENEWAL_LOG_PATH, 'w') as f:
            json.dump(existing_renewals, f, indent=2)

        print(f"✅ Renewal saved for {vendor_name}: {renewal_entry['filename']}")

        return redirect(url_for('thank_you'))

    return render_template('renew_coi.html', vendor=vendor)

@app.route('/admin/vendors')
def admin_vendors():
    try:
        with open(VENDOR_DATA_PATH, 'r') as f:
            vendors = json.load(f)
    except Exception as e:
        print(f"⚠️ Error loading vendor data: {e}")
        vendors = []
    return render_template('admin_vendors.html', vendors=vendors)

@app.route('/admin/renewals')
def admin_renewals():
    try:
        with open(RENEWAL_LOG_PATH, 'r') as f:
            renewals = json.load(f)
    except Exception as e:
        print(f"⚠️ Error loading renewal log: {e}")
        renewals = []

    expired = []
    active = []

    for r in renewals:
        try:
            exp = datetime.strptime(r['expiration'], "%Y-%m-%d")
            if exp < datetime.now():
                expired.append(r)
            else:
                active.append(r)
        except Exception as e:
            print(f"⚠️ Error parsing expiration date: {e}")

    return render_template('admin_renewals.html', renewals=renewals, expired=expired, active=active)

@app.route('/thank_you')
def thank_you():
    return render_template('thank_you.html')

# -----------------------------
# ✅ New Route: Submit Client Payment
# -----------------------------
@app.route("/submit_payment", methods=["POST"])
def submit_payment():
    data = request.form
    payment_id = generate_payment_id()

    query = """
        INSERT INTO client_payments (
            payment_id, client_id, work_order_id, payment_date,
            amount, method, status, notes
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        payment_id,
        data.get("client_id"),
        data.get("work_order_id"),
        data.get("payment_date"),
        float(data.get("amount")),
        data.get("method"),
        data.get("status") or "Pending",
        data.get("notes") or ""
    )

    cursor = mysql.connection.cursor()
    cursor.execute(query, values)
    mysql.connection.commit()
    cursor.close()

    return jsonify({"message": "Payment recorded", "payment_id": payment_id})

# -----------------------------
# ✅ New Route: View Client Payments
# -----------------------------
@app.route("/payments", methods=["GET"])
def view_payments():
    cursor = mysql.connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM client_payments ORDER BY payment_date DESC")
    payments = cursor.fetchall()
    cursor.close()
    return jsonify(payments)

# -----------------------------
# ✅ Run the Flask App
# -----------------------------
if __name__ == '__main__':
    print("✅ PrettyCHS backend is starting...")
    app.run(debug=True)