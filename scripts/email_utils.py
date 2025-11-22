import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

def get_smtp_connection():
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")

    if smtp_port == 465:
        server = smtplib.SMTP_SSL(smtp_server, smtp_port)
    else:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()

    server.login(smtp_user, smtp_pass)
    return server

def send_coi_reminder(vendor):
    smtp_user = os.getenv("SMTP_USER")
    recipient = vendor.email
    subject = f"COI Renewal Reminder for {vendor.company_name}"
    greeting = "Dear Contact Team at PrettyCHS,"  # or dynamically switch based on vendor type
    upload_url = "https://prettychs.com/vendor/upload-coi"

    body = f"""Dear Contact Team at PrettyCHS,

This is a friendly reminder that your Certificate of Insurance (COI) is set to expire on {vendor.coi_expiration.strftime('%Y-%m-%d')}.
Please upload a renewed COI to remain active in the PrettyCHS vendor registry.

Upload your COI here: {upload_url}

Thank you,
PrettyCHS Compliance Team
"""

    msg = MIMEMultipart()
    msg['From'] = smtp_user
    msg['To'] = recipient
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = get_smtp_connection()
        server.sendmail(smtp_user, recipient, msg.as_string())
        server.quit()
        print(f"Email sent to {recipient}")
        return True
    except Exception as e:
        print(f"Email to {recipient} failed: {e}")
        return False

def send_summary_email(subject: str, body: str) -> bool:
    smtp_user = os.getenv("SMTP_USER")
    admin_email = os.getenv("ADMIN_EMAIL")

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = smtp_user
    msg['To'] = admin_email

    try:
        server = get_smtp_connection()
        server.sendmail(smtp_user, admin_email, msg.as_string())
        server.quit()
        print(f"Summary email sent to {admin_email}")
        return True
    except Exception as e:
        print(f"Summary email failed: {e}")
        return False