# -------------------------------
# 🌱 Core Setup & Initialization
# -------------------------------
from flask import Flask, Blueprint, render_template, request, redirect, url_for, jsonify, make_response, send_from_directory, send_file, abort, flash
from flask_login import login_user, login_required, logout_user, current_user
from .models import Vendor, Client, ServiceTypes, State, County, User, VendorServices, DocumentRenewal, VendorStaging, WorkOrders, COIReminderLog
from .db import db
from werkzeug.utils import secure_filename
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import text
from datetime import datetime, timedelta
import os, json, pdfkit, MySQLdb, mysql.connector
from .utils import generate_pdf
        
# -------------------------------
# 🚀 Create Flask App
# -------------------------------
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'   # temporary for testing
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://prettychs_web:S1mpL3webAccess@localhost/prettychs"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# -------------------------------
# 🔑 Define Blueprints
# -------------------------------
vendor_bp = Blueprint('vendor', __name__, url_prefix='/vendor')
client_bp = Blueprint('client', __name__, url_prefix='/client')
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
lookup_bp = Blueprint('lookup', __name__, url_prefix='/lookup')
workorder_bp = Blueprint('workorder', __name__, url_prefix='/workorders')
document_bp = Blueprint('document', __name__, url_prefix='/document')

# -------------------------------
# 🚀 Register Blueprints
# -------------------------------
app.register_blueprint(vendor_bp)
app.register_blueprint(client_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(lookup_bp)
app.register_blueprint(workorder_bp)
app.register_blueprint(document_bp)

# Import routes so decorators attach before app runs
import prettychs.vendor.routes


# -------------------------------
# 👥 Client Routes
# -------------------------------
@client_bp.route('/register', methods=['GET', 'POST'])
def register_client():
    if request.method == 'POST':
        data = request.form.to_dict()
        new_client = Client(**data)
        db.session.add(new_client)
        db.session.commit()
        return redirect(url_for('client.client_dashboard'))
    return render_template('client_register.html')
    
# Terms of Service
@app.route("/terms")
def terms():
    return render_template("terms.html")

# Vendor Compliance Policy
@app.route("/vendor/compliance")
def vendor_compliance():
    return render_template("vendor_compliance.html")

# Vendor Conduct Policy
@app.route("/vendor/conduct")
def vendor_conduct():
    return render_template("vendor_conduct.html")

# Vendor Registration (if not already defined)
@app.route("/vendor/register")
def vendor_register():
    return render_template("register.html")
    
@client_bp.route('/preview')
def client_preview():
    clients = Client.query.all()
    return render_template('client_preview.html', clients=clients)

@client_bp.route('/<int:client_id>/onboarding.pdf')
def generate_client_pdf(client_id):
    client = Client.query.get_or_404(client_id)
    rendered = render_template('client_pdf_template.html', client=client)
    pdf = pdfkit.from_string(rendered, False)
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=client_{client_id}_onboarding.pdf'
    return response

@client_bp.route('/summary')
def client_summary():
    clients = Client.query.all()
    output = "Client ID, Name, Email\n"
    for c in clients:
        output += f"{c.id},{c.name},{c.email}\n"
    response = make_response(output)
    response.headers["Content-Disposition"] = "attachment; filename=client_summary.csv"
    response.headers["Content-type"] = "text/csv"
    return response

@client_bp.route('/dashboard')
def client_dashboard():
    clients = Client.query.all()
    return render_template('client_dashboard.html', clients=clients)

@client_bp.route('/')
def home():
    return render_template('index-live.html')

@client_bp.route('/send_email', methods=['POST'])
def send_email_to_client():
    client_id = request.form.get('client_id')
    subject = request.form.get('subject')
    message = request.form.get('message')
    client = Client.query.get(client_id)
    if not client or not client.email:
        return "❌ Invalid client or missing email", 400
    print(f"📧 Sending email to {client.email} — Subject: {subject}")
    return "✅ Email sent successfully"

# -------------------------------
# 📍 Lookup Routes
# -------------------------------
@lookup_bp.route('/get_counties/<state_code>')
def get_counties(state_code):
    counties = County.query.filter_by(state_code=state_code).order_by(County.county_name.asc()).all()
    county_list = [{
        'id': c.id,
        'county_name': c.county_name,
        'county_fips': c.county_fips,
        'population': c.population
    } for c in counties]
    return jsonify(county_list)

# -------------------------------
# 🧑 Vendor Routes
# -------------------------------
@vendor_bp.route('/register', endpoint='vendor_registration', methods=['GET', 'POST'])
def vendor_registration():
    if request.method == 'POST':
        # 🔹 Collect form data
        company_name = request.form.get('company_name')
        contact_name = request.form.get('contact_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        preferred_contact = request.form.get('preferred_contact_method')
        street = request.form.get('street_address')
        city = request.form.get('city')
        state_code = request.form.get('state_code')
        county_id = request.form.get('county_id')
        zip_code = request.form.get('zip_code')
        tax_id_type = request.form.get('tax_id_type')
        tax_id_number = request.form.get('tax_id_number')
        license_number = request.form.get('license_number')
        license_expiration = request.form.get('license_expiration')

        # ✅ Restore these
        service_types = request.form.getlist('service_types')
        other_service = request.form.get('other_service')

        uploads = {}
        for field in ['license_upload', 'wc_upload', 'gl_upload', 'al_upload']:
            file = request.files.get(field)
            if file and file.filename:
                filename = secure_filename(file.filename)
                path = os.path.join('uploads', filename)
                file.save(path)
                uploads[field] = path

        background_check = request.form.get('background_check')
        tos_agreed = request.form.get('vendorTOS')

        # ✅ Insert vendor
        insert_vendor = text("""
        INSERT INTO vendors (
            company_name, contact_name, email, phone,
            street_address, city, state_code, county_id, zip_code,
            preferred_contact_method, tax_id_type, tax_id_number,
            license_number, business_license_expiration,
            background_check, background_consent, vendor_status
        )
        VALUES (
            :company_name, :contact_name, :email, :phone,
            :street, :city, :state_code, :county_id, :zip_code,
            :preferred_contact, :tax_id_type, :tax_id_number,
            :license_number, :license_expiration,
            :background_check, :tos_agreed, 'active'
        )
        """)

        db.session.execute(insert_vendor, {
            "company_name": company_name,
            "contact_name": contact_name,
            "email": email,
            "phone": phone,
            "street": street,
            "city": city,
            "state_code": state_code,
            "county_id": county_id,
            "zip_code": zip_code,
            "preferred_contact": preferred_contact,
            "tax_id_type": tax_id_type,
            "tax_id_number": tax_id_number,
            "license_number": license_number,
            "license_expiration": license_expiration,
            "background_check": background_check,
            "tos_agreed": tos_agreed
        })
        db.session.commit()

        new_vendor_id = db.session.execute(text("SELECT LAST_INSERT_ID()")).scalar()

        # ✅ Insert vendor services
        for service_id in service_types:
            if service_id == 'ZOther' and other_service:
                db.session.execute(text("""
                    INSERT INTO service_types (name)
                    VALUES (:name)
                """), {"name": other_service})
                db.session.commit()
                new_service_id = db.session.execute(text("SELECT LAST_INSERT_ID()")).scalar()
                db.session.execute(text("""
                    INSERT INTO vendor_services (vendor_id, service_type_id)
                    VALUES (:vendor_id, :service_type_id)
                """), {"vendor_id": new_vendor_id, "service_type_id": new_service_id})
            elif service_id == 'ALL':
                all_services = db.session.execute(text("SELECT id FROM service_types")).fetchall()
                for s in all_services:
                    db.session.execute(text("""
                        INSERT INTO vendor_services (vendor_id, service_type_id)
                        VALUES (:vendor_id, :service_type_id)
                    """), {"vendor_id": new_vendor_id, "service_type_id": s.id})
            else:
                db.session.execute(text("""
                    INSERT INTO vendor_services (vendor_id, service_type_id)
                    VALUES (:vendor_id, :service_type_id)
                """), {"vendor_id": new_vendor_id, "service_type_id": service_id})
        db.session.commit()

        flash("Vendor registration submitted successfully!", "success")
        return redirect(url_for('vendor.vendor_registration'))

    # 🔹 GET: Load States and Services
    states = db.session.execute(text("""
        SELECT state_code, state_name
        FROM states
        ORDER BY state_name
    """)).mappings().all()

    raw_services = db.session.execute(text("""
        SELECT CASE WHEN name = 'ZOther' THEN 'Other' ELSE name END AS name, id
        FROM service_types
        ORDER BY CASE WHEN name = 'ZOther' THEN 1 ELSE 0 END, name
    """)).mappings().all()

    services = [{"name": "All Services", "id": "ALL"}] + raw_services

    return render_template('vendor_form.html', states=states, services=services)

# -------------------------------
# 🧾 COI Renewal & Upload
# -------------------------------
@vendor_bp.route('/renew', methods=['GET', 'POST'])
def renew_coi():
    vendor_name = request.form.get('vendor_name', 'Unknown_Vendor')
    vendor = {'company_name': vendor_name}

    if request.method == 'POST':
        coi_file = request.files.get('coi_file')
        new_expiration = request.form.get('COI_expiration_date')
        coi_type = request.form.get('coi_type', 'GEN')

        if not coi_file or not new_expiration:
            return "Missing file or expiration date", 400

        # 🧠 File handling logic goes here
        print(f"📁 Received COI file for {vendor_name} — Type: {coi_type}, Exp: {new_expiration}")

    return render_template('vendor_renewal.html', vendor=vendor)

# -------------------------------
# 🗃️ Vendor Archive & Staging Views
# -------------------------------
@vendor_bp.route('/archive')
def vendor_archive():
    archived_vendors = VendorArchive.query.all()
    return render_template('vendor_archive.html', vendors=archived_vendors)

@vendor_bp.route('/staging')
def vendor_staging():
    staged_vendors = VendorStaging.query.all()
    return render_template('vendor_staging.html', vendors=staged_vendors)

# -------------------------------
# 🧾 Work Orders
# -------------------------------
@workorder_bp.route('/submit', methods=['GET', 'POST'])
def submit_work_order():
    if request.method == 'POST':
        data = request.form.to_dict()
        vendor_id = data.get('vendor_id')
        client_id = data.get('client_id')
        service_type = data.get('service_type')
        description = data.get('description')
        scheduled_date = data.get('scheduled_date')

        new_order = WorkOrder(
            vendor_id=vendor_id,
            client_id=client_id,
            service_type=service_type,
            description=description,
            scheduled_date=scheduled_date,
            status='Pending'
        )
        db.session.add(new_order)
        db.session.commit()
        return redirect(url_for('workorder.view_work_orders'))

    vendors = Vendor.query.all()
    clients = Client.query.all()
    services = ServiceType.query.order_by(ServiceType.service_name.asc()).all()
    return render_template('submit_work_order.html', vendors=vendors, clients=clients, services=services)

@workorder_bp.route('/view')
def view_work_orders():
    orders = WorkOrder.query.order_by(WorkOrder.scheduled_date.desc()).all()
    return render_template('view_work_orders.html', orders=orders)

# -------------------------------
# 📤 Document / COI Management
# -------------------------------
@document_bp.route('/upload_coi', methods=['POST'])
def upload_coi():
    vendor_id = request.form.get('vendor_id')
    coi_file = request.files.get('coi_file')
    expiration_date = request.form.get('expiration_date')

    if not vendor_id or not coi_file or not expiration_date:
        return "Missing required fields", 400

    filename = secure_filename(coi_file.filename)
    save_path = os.path.join('uploads', filename)
    coi_file.save(save_path)

    print(f"📁 COI uploaded for Vendor {vendor_id} — File: {filename}, Exp: {expiration_date}")
    return "✅ COI uploaded successfully"

@document_bp.route('/check_coi_expiration')
def check_coi_expiration():
    today = datetime.today().date()
    expiring_soon = db.session.execute(text("""
        SELECT * FROM vendor
        WHERE COI_expiration_date IS NOT NULL
        AND COI_expiration_date <= :threshold
    """), {'threshold': today + timedelta(days=30)}).fetchall()
    return render_template('coi_expiration.html', vendors=expiring_soon)

@document_bp.route('/send_coi_reminder', methods=['POST'])
def send_coi_reminder():
    vendor_id = request.form.get('vendor_id')
    vendor = Vendor.query.get(vendor_id)
    if not vendor or not vendor.email:
        return "❌ Invalid vendor or missing email", 400
    print(f"📧 Sending COI reminder to {vendor.email}")
    log = COIReminderLog(vendor_id=vendor.id, sent_at=datetime.utcnow())
    db.session.add(log)
    db.session.commit()
    return "✅ COI reminder sent"

@document_bp.route('/coi/<filename>')
def serve_coi(filename):
    return send_from_directory('uploads', filename)

@document_bp.route('/renewal', methods=['GET', 'POST'])
def document_renewal():
    if request.method == 'POST':
        vendor_id = request.form.get('vendor_id')
        doc_type = request.form.get('document_type')
        file = request.files.get('document_file')
        if not vendor_id or not doc_type or not file:
            return "Missing required fields", 400
        filename = secure_filename(file.filename)
        save_path = os.path.join('uploads', filename)
        file.save(save_path)
        vendor = Vendor.query.get(vendor_id)
        if doc_type == 'coi':
            vendor.coi_file = filename
        elif doc_type == 'business_license':
            vendor.business_license_file = filename
        elif doc_type == 'drivers_license':
            vendor.drivers_license_file = filename
        db.session.commit()
        return "✅ Document renewed successfully"
    vendors = Vendor.query.order_by(Vendor.company_name.asc()).all()
    return render_template('document_renewal.html', vendors=vendors)

@document_bp.route('/view/<doc_type>/<int:vendor_id>')
def view_document(doc_type, vendor_id):
    vendor = Vendor.query.get_or_404(vendor_id)
    if doc_type == 'COI':
        file_path = vendor.coi_file_path
    elif doc_type == 'Business License':
        file_path = vendor.business_license_file
    elif doc_type == "Driver's License":
        file_path = vendor.drivers_license_file
    else:
        abort(404)
    if not file_path or not os.path.exists(file_path):
        abort(404)
    return send_file(file_path)

# -------------------------------
# 🛠️ Admin Dashboard & Analytics
# -------------------------------
@admin_bp.route('/dashboard')
def admin_dashboard():
    vendors = Vendor.query.all()
    clients = Client.query.all()
    return render_template('admin_dashboard.html', vendors=vendors, clients=clients)

@admin_bp.route('/upload_coi', methods=['POST'])
def admin_upload_coi():
    vendor_id = request.form.get('vendor_id')
    coi_file = request.files.get('coi_file')
    expiration_date = request.form.get('expiration_date')
    if not vendor_id or not coi_file or not expiration_date:
        return "Missing required fields", 400
    filename = secure_filename(coi_file.filename)
    save_path = os.path.join('uploads', filename)
    coi_file.save(save_path)
    print(f"📁 Admin uploaded COI for Vendor {vendor_id} — File: {filename}, Exp: {expiration_date}")
    return "✅ COI uploaded by admin"

@admin_bp.route('/email_history')
def email_history():
    logs = COIReminderLog.query.order_by(COIReminderLog.sent_at.desc()).all()
    return render_template('email_history.html', logs=logs)

@admin_bp.route('/analytics')
def analytics():
    vendor_count = Vendor.query.count()
    client_count = Client.query.count()
    work_order_count = WorkOrder.query.count()
    return render_template('analytics.html',
                           vendor_count=vendor_count,
                           client_count=client_count,
                           work_order_count=work_order_count)

@admin_bp.route('/filter_payments', methods=['GET', 'POST'])
def filter_payments():
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        payments = db.session.execute(text("""
            SELECT * FROM client_payments
            WHERE payment_date BETWEEN :start AND :end
        """), {'start': start_date, 'end': end_date}).fetchall()
        return render_template('filtered_payments.html', payments=payments)
    return render_template('filter_payments.html')

@admin_bp.route('/document_expiration')
def document_expiration():
    today = datetime.today().date()
    expiring_docs = db.session.execute(text("""
        SELECT * FROM vendor
        WHERE COI_expiration_date IS NOT NULL
        AND COI_expiration_date <= :threshold
    """), {'threshold': today + timedelta(days=30)}).fetchall()
    return render_template('document_expiration.html', vendors=expiring_docs)

# -------------------------------
# 🚀 Register Blueprints
# -------------------------------
app.register_blueprint(vendor_bp)
app.register_blueprint(client_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(lookup_bp)
app.register_blueprint(workorder_bp)
app.register_blueprint(document_bp)

# -------------------------------
# 🔄 Daily Expiration Check
# -------------------------------
def load_user(user_id):
    return None

def check_expiring_documents():
    # ... your expiration logic ...
    pass

# -------------------------------
# ⏰ Scheduler Activation
# -------------------------------
scheduler = BackgroundScheduler()
scheduler.add_job(check_expiring_documents, 'cron', hour=6)
scheduler.start()

# -------------------------------
# 📥 Import Routes (attach to blueprints)
# -------------------------------
import prettychs.vendor.routes
import prettychs.client.routes
import prettychs.admin.routes
import prettychs.lookup.routes
import prettychs.workorder.routes
import prettychs.document.routes

# -------------------------------
# 🚀 Entry Point
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
