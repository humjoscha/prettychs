# -------------------------------
# 🌱 Register Vendor Script Setup
# -------------------------------

import sys
import os
import mysql.connector
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, request, redirect, render_template, Response

# ✅ Single source of truth for db and models
from prettychs.db import db
from prettychs.models import Vendor

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://prettychuks_user:Secure123@localhost:3306/prettychuks_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
with app.app_context():
    db.create_all()
app.template_folder = '../templates'

UPLOAD_FOLDER = 'uploads/coi_files'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Connect to your database
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='NewYrN3wgo@ls!',
        database='prettychs_db'
    )

from datetime import datetime, timedelta

def send_coi_alert(recipient_email, company_name, expiration_date):
    sender_email = "yourtestemail@gmail.com"
    sender_password = "your_app_password"  # Use Gmail App Password, not your real password

    subject = "COI Expiration Alert – PrettyCHS"
    body = f"""
    Hello {company_name},

    This is a reminder from PrettyCHS that your Certificate of Insurance (COI) is set to expire on {expiration_date}.
    Please renew your COI to maintain active status on our platform.

    You can renew it here: http://prettychs.com/renew

    Thank you,
    PrettyCHS Compliance Team
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"Alert sent to {recipient_email}")
    except Exception as e:
        print(f"Failed to send email to {recipient_email}: {e}")

@app.route('/admin/send_coi_alerts')
def send_coi_alerts():
    today = datetime.today().date()
    soon = today + timedelta(days=30)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, company_name, email, COI_expiration_date
        FROM Vendor2
        WHERE COI_uploaded = TRUE AND COI_expiration_date BETWEEN %s AND %s
    """, (today, soon))
    vendors = cursor.fetchall()
    cursor.close()
    conn.close()

    for v in vendors:
        send_coi_alert(v['email'], v['company_name'], v['COI_expiration_date'])

    return "COI alerts sent."

@app.route('/admin/vendors')
def admin_vendors():
    service_type_id = request.args.get('service_type_id')
    coi_only = request.args.get('coi_only')
    expiring_soon = request.args.get('expiring_soon')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM Vendor2 WHERE 1=1"
    params = []

    if service_type_id:
        query += " AND service_type_id = %s"
        params.append(service_type_id)

    if coi_only:
        query += " AND COI_uploaded = TRUE"

    today = datetime.today().date()
    soon = today + timedelta(days=30)

    if expiring_soon:
        query += " AND COI_expiration_date BETWEEN %s AND %s"
        params.extend([today, soon])

    query += " ORDER BY created_at DESC"

    cursor.execute(query, params)
    vendors = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('admin_vendors.html', vendors=vendors, now=today, soon=soon)

@app.route('/admin/update_statuses')
def update_statuses():
    today = datetime.today().date()
    soon = today + timedelta(days=30)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, COI_expiration_date, license_expiration_date FROM Vendor2")
    vendors = cursor.fetchall()

    for v in vendors:
        # COI Status
        if v['COI_expiration_date'] is None:
            coi_status = 'D'
        elif v['COI_expiration_date'] < today:
            coi_status = 'D'
        elif v['COI_expiration_date'] <= soon:
            coi_status = 'W'
        else:
            coi_status = 'A'

        # License Status
        if v['license_expiration_date'] is None:
            lic_status = 'D'
        elif v['license_expiration_date'] < today:
            lic_status = 'D'
        elif v['license_expiration_date'] <= soon:
            lic_status = 'W'
        else:
            lic_status = 'A'

        cursor.execute("""
            UPDATE Vendor2
            SET coi_status = %s, lic_status = %s
            WHERE id = %s
        """, (coi_status, lic_status, v['id']))

    conn.commit()
    cursor.close()
    conn.close()
    return "Vendor statuses updated."

from datetime import datetime, timedelta
import io
import csv
from flask import Response, request, redirect, url_for, send_file

# ✅ Store export metadata for success page and download
export_metadata = {}

@app.route('/admin/vendors/export/')
def export_vendor():
    service_type_id = request.args.get('service_type_id')
    coi_only = request.args.get('coi_only') == 'true'
    expiring_soon = request.args.get('expiring_soon') == 'true'

    print("Export route hit with params:",
          f"service_type_id={service_type_id},",
          f"coi_only={coi_only},",
          f"expiring_soon={expiring_soon}")

    # ✅ Build query
    query = Vendor.query
    if service_type_id:
        query = query.filter(Vendor.service_type_id == service_type_id)
    if coi_only:
        query = query.filter(Vendor.coi_uploaded == True)
    if expiring_soon:
        soon = datetime.today().date() + timedelta(days=90)
        query = query.filter(Vendor.coi_expiration <= soon)

    rows = query.all()
    print(f"Fetched rows: {len(rows)}")

    # ✅ Generate CSV
    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['Vendor Name', 'COI Expiration', 'Service Type'])

    for vendor in rows:
        writer.writerow([vendor.name, vendor.coi_expiration, vendor.service_type])

    # ✅ Save to persistent folder
    EXPORT_DIR = os.path.join(os.getcwd(), "exports")
    os.makedirs(EXPORT_DIR, exist_ok=True)

    filename = f"vendors_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)

    with open(filepath, "w", newline='', encoding="utf-8") as f:
        f.write(output.getvalue())

    export_metadata['filename'] = filepath

    # ✅ Store metadata for success page
    export_metadata['filename'] = filepath
    export_metadata['row_count'] = len(rows)

    print(f"CSV saved as {filename}. Redirecting to success page.")
    return redirect(url_for('export_success'))

@app.route('/admin/vendors/export/success')
def export_success():
    filename = export_metadata.get('filename', 'vendors_export.csv')
    row_count = export_metadata.get('row_count', 0)

    return f'''
        <html>
            <head><title>Export Complete</title></head>
            <body style="font-family: Arial; text-align: center; margin-top: 50px;">
                <h2>✅ Vendor Export Successful</h2>
                <p>Your CSV file <strong>{filename}</strong> has been generated.</p>
                <p><strong>{row_count}</strong> vendor records were exported.</p>
                <a href="/admin/vendors/export/download">Click here to download it</a>
            </body>
        </html>
    '''

@app.route('/admin/vendors/export/download')
def download_export():
    if not session.get('is_admin'):
        return "Unauthorized", 403

    filename = export_metadata.get('filename', 'vendors_export.csv')
    return send_file(export_metadata['filename'], as_attachment=True)
    
@app.route('/vendor_registration')
def vendor_registration():
    return render_template('vendor_registration.html')

@app.route('/renew_coi/<int:vendor_id>', methods=['GET', 'POST'])
def renew_coi(vendor_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        COI_file = request.files.get('COI_upload')
        if COI_file and COI_file.filename != '':
            ext = COI_file.filename.split('.')[-1]
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            COI_filename = f"Vendor{vendor_id}_Renewed_COI_{timestamp}.{ext}"
            upload_path = os.path.join(os.path.dirname(__file__), app.config['UPLOAD_FOLDER'])
            os.makedirs(upload_path, exist_ok=True)
            COI_file.save(os.path.join(upload_path, COI_filename))

            expiration_date = request.form.get('COI_expiration_date')

            cursor.execute("""
                UPDATE Vendor2
                SET COI_filename = %s,
                    COI_uploaded = TRUE,
                    COI_expiration_date = %s
                WHERE id = %s
            """, (COI_filename, expiration_date, vendor_id))
            conn.commit()
            print(f"Vendor {vendor_id} COI renewed: {COI_filename}, expires {expiration_date}")
            
            # Update COI status to 'R' (Restored)
            cursor.execute("""
                UPDATE Vendor2
                SET coi_status = 'R'
                WHERE id = %s
            """, (vendor_id,))
            conn.commit()
            print(f"Vendor {vendor_id} COI restored → Status set to 'R'")
            
            # Log renewal in COI_Renewals table
            cursor.execute("""
                INSERT INTO COI_Renewals (vendor_id, COI_filename, COI_expiration_date, renewal_timestamp)
                VALUES (%s, %s, %s, %s)
            """, (vendor_id, COI_filename, expiration_date, datetime.now()))
            conn.commit()
            print(f"Renewal logged for Vendor {vendor_id} → {COI_filename}, expires {expiration_date}")
            
            cursor.close()
            conn.close()
            return redirect('/admin/vendors')

    cursor.execute("SELECT * FROM Vendor2 WHERE id = %s", (vendor_id,))
    vendor = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('renew_coi.html', vendor=vendor)

@app.route('/admin/renewals')
def admin_renewals():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.*, v.company_name
        FROM COI_Renewals r
        JOIN Vendor2 v ON r.vendor_id = v.id
        ORDER BY r.renewal_timestamp DESC
    """)
    renewals = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin_renewals.html', renewals=renewals)

@app.route('/register_vendor', methods=['POST'])
def register_vendor():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Extract form data
    company_name = request.form['company_name']
    contact_name = request.form['contact_name']
    email = request.form['email']
    phone = request.form.get('phone')
    service_type_id = int(request.form['service_type_id'])
    COI_expiration_date = request.form.get('COI_expiration_date')
    assistance_opt_in = 'assistance_opt_in' in request.form
    business_license_number = request.form.get('business_license_number')
    service_regions = request.form.get('service_regions')
    preferred_contact_method = request.form.get('preferred_contact_method')
    created_at = datetime.today().strftime('%Y-%m-%d')
    license_expiration_date = request.form.get('license_expiration_date')

    # Handle COI file upload
    COI_uploaded = False
    COI_filename = None
    COI_file = request.files.get('COI_upload')
    if COI_file and COI_file.filename != '':
        COI_uploaded = True
        ext = COI_file.filename.split('.')[-1]
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        COI_filename = f"{company_name.replace(' ', '_')}_VendorCOI_{timestamp}.{ext}"
        upload_path = os.path.join(os.path.dirname(__file__), app.config['UPLOAD_FOLDER'])
        os.makedirs(upload_path, exist_ok=True)
        COI_file.save(os.path.join(upload_path, COI_filename))

    # Insert vendor data
    try:
        cursor.execute("""
            INSERT INTO Vendor2 (
                company_name, contact_name, email, phone, service_type_id,
                COI_uploaded, COI_filename, COI_expiration_date, assistance_opt_in,
                created_at, business_license_number, service_regions,
                preferred_contact_method, license_expiration_date
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
            company_name, contact_name, email, phone, service_type_id,
            COI_uploaded, COI_filename, COI_expiration_date, assistance_opt_in,
            created_at, business_license_number, service_regions,
            preferred_contact_method, license_expiration_date
        ))
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

    return redirect('/thank_you')

@app.route('/thank_you')
def thank_you():
    return render_template('thank_you.html')

from flask import send_from_directory

@app.route('/coi_files/<filename>')
def coi_file(filename):
    upload_path = os.path.join(os.path.dirname(__file__), app.config['UPLOAD_FOLDER'])
    return send_from_directory(upload_path, filename)

# 👇 This must be outside the function, at root level
def export_vendors_to_file(coi_only=False, expiring_soon=False):
    query = Vendor.query

    if coi_only:
        query = query.filter(Vendor.coi_uploaded == True)

    if expiring_soon:
        today = datetime.today().date()
        soon = today + timedelta(days=30)
        query = query.filter(Vendor.coi_expiration <= soon)

    rows = query.all()
    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['Vendor Name', 'COI Expiration', 'Service Type'])

    for vendor in rows:
        writer.writerow([vendor.name, vendor.coi_expiration, vendor.service_type])

    EXPORT_DIR = os.path.join(os.getcwd(), "exports")
    os.makedirs(EXPORT_DIR, exist_ok=True)

    filename = f"daily_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)

    with open(filepath, "w", newline='', encoding="utf-8") as f:
        f.write(output.getvalue())

    print(f"✅ Daily export saved as {filename} with {len(rows)} rows.")

# 👇 This stays at the bottom
if __name__ == '__main__':
    print("Flask app is starting...")
    app.run(debug=True)

print("Vendor model loaded:", Vendor.__tablename__)