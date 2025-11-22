import mysql.connector
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText

# Connect to your MySQL database
db = mysql.connector.connect(
    host="localhost",
    user="your_db_user",
    password="your_db_password",
    database="prettychs"
)

cursor = db.cursor(dictionary=True)

def send_email(email, name, expiration_date):
    subject = "Your Certificate of Insurance (COI) Is About to Expire"
    body = f"""
    Hello {name},

    Our records show your COI expires on {expiration_date.strftime('%B %d, %Y')}.
    Please upload your renewed COI to avoid service interruptions.

    🔗 Upload here: [Secure Upload Link]

    — The PrettyCHS Team
    """
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = 'noreply@prettychs.com'
    msg['To'] = email

    # Replace with your SMTP setup
    with smtplib.SMTP('smtp.yourprovider.com', 587) as server:
        server.starttls()
        server.login('your_email', 'your_password')
        server.sendmail(msg['From'], [msg['To']], msg.as_string())

def check_expiring_cois():
    today = datetime.today()
    warning_window = today + timedelta(days=30)

    query = """
    SELECT vendor_id, business_name, email, coi_expiration_date
    FROM vendors
    WHERE coi_expiration_date <= %s AND coi_notification_sent = 0
    """
    cursor.execute(query, (warning_window,))
    vendors = cursor.fetchall()

    for vendor in vendors:
        send_email(vendor['email'], vendor['business_name'], vendor['coi_expiration_date'])

        update_query = """
        UPDATE vendors
        SET coi_notification_sent = 1,
            coi_last_notified_date = %s
        WHERE vendor_id = %s
        """
        cursor.execute(update_query, (today, vendor['vendor_id']))
        db.commit()

if __name__ == "__main__":
    check_expiring_cois()
    cursor.close()
    db.close()