import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app_factory import create_app
from prettychs.db import db
from prettychs.models import Vendor, COIReminderLog
from scripts.email_utils import send_coi_reminder, send_summary_email
from datetime import datetime, timedelta

app = create_app()

def run_auto_reminders():
    with app.app_context():
        print("Running daily expiration check...")

        today = datetime.today().date()
        upcoming = today + timedelta(days=30)

        expiring_vendors = Vendor.query.filter(
            Vendor.coi_expiration <= upcoming,
            Vendor.coi_expiration >= today
        ).all()

        print(f"Found {len(expiring_vendors)} vendors with expiring COIs.")

        for vendor in expiring_vendors:
            send_coi_reminder(vendor)
            log_entry = COIReminderLog(
                vendor_id=vendor.id,
                reminder_sent_at=datetime.now(),
                status="sent",
                notes="Reminder email successfully sent to vendor."
            )
            db.session.add(log_entry)
            db.session.commit()

        summary_body = f"COI Reminder Summary:\n\nFound {len(expiring_vendors)} vendors with expiring COIs.\n\n"
        if expiring_vendors:
            for vendor in expiring_vendors:
                summary_body += f"- {vendor.company_name} ({vendor.email}) — expires {vendor.coi_expiration}\n"
        else:
            summary_body += "No vendors matched the expiration criteria today.\n"

        send_summary_email("Daily COI Reminder Summary", summary_body)

        print(summary_body)
if __name__ == "__main__":
    run_auto_reminders()