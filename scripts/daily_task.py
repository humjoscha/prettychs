from prettychs.scripts.register_vendor import app, export_vendors_to_file
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

# ✅ Constants
LOCAL_URL = "http://127.0.0.1:5000"
REMOTE_URL = "https://prettychs.com"
log_path = "daily_task_log.txt"

# ✅ Logging
def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")

# ✅ Optional Email Alert
from email.mime.text import MIMEText
import smtplib

sender = "admin@prettychs.com"
recipient = "contact@prettychs.com"
msg = MIMEText("Export completed successfully.")
msg['Subject'] = "PrettyCHS Daily Export ✅"
msg['From'] = sender
msg['To'] = recipient

try:
    with smtplib.SMTP("mail.twc.com", 587) as server:
        server.starttls()
        server.login(sender, "S1mpl3@Good")
        server.sendmail(sender, [recipient], msg.as_string())
    log("✅ Email alert sent from admin@prettychs.com to contact@prettychs.com.")
except Exception as e:
    log(f"⚠️ Email alert failed: {e}")

# ✅ Run daily export with filters
with app.app_context():
    export_vendors_to_file(coi_only=True, expiring_soon=True)
log("✅ Daily export completed with COI-only and expiring-soon filters.")
# send_email_alert("PrettyCHS Daily Export ✅", "Export completed successfully.")