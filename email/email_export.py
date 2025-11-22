from app_factory import create_app, db, mail
from flask_mail import Message
from sqlalchemy import text
from datetime import datetime
import csv
import io
import os

app = create_app()

with app.app_context():
    # 📦 Pull work orders
    orders = db.session.execute(text("""
        SELECT country_code, state_code, county_code, vendor_initials, unique_number,
           service_type_id, other_service_input, estimated_cost, billing_status, submitted_at
        FROM work_order
    """)).fetchall()
    print(f"🔍 Total rows fetched: {len(orders)}")

    # 🧮 Build CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Work Order ID', 'Vendor', 'Services', 'Cost', 'Status', 'Date'])

    for o in orders:
        row = o._mapping  # Access fields as a dictionary

        wo_id = f"{row['country_code']}-{row['state_code']}-{row['county_code']}-{row['vendor_initials']}-{row['unique_number']}"
        services = row['other_service_input'] if row['other_service_input'] else row['service_type_id']
        cost = f"${row['estimated_cost']:.2f}" if row['estimated_cost'] is not None else "N/A"
        status = row['billing_status'] or "Unknown"
        date = row['submitted_at'].strftime('%Y-%m-%d') if row['submitted_at'] else "Missing"

        writer.writerow([wo_id, row['vendor_initials'], services, cost, status, date])
        print(f"✅ Exported: {wo_id} | {services} | {cost} | {status} | {date}")

    # 🕒 Timestamped filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"work_orders_export_{timestamp}.csv"
    filepath = os.path.join('static', 'exports', filename)

    # 📧 Send email
    msg = Message("Weekly Work Orders Export", sender=os.getenv("MAIL_USERNAME"), recipients=["admin@prettychs.com"])
    msg.body = "Attached is the latest Work Orders CSV export."
    msg.attach(filename, "text/csv", output.getvalue())
    mail.send(msg)

    # 🧾 Log export
    db.session.execute(text("""
        INSERT INTO export_log (filename, exported_by)
        VALUES (:fname, :user)
    """), {"fname": filename, "user": os.getenv("MAIL_USERNAME")})
    db.session.commit()

    print(f"✅ {filename} emailed and logged.")