from app_factory import create_app, db
from sqlalchemy import text
from datetime import datetime

app = create_app()

def generate_message(name):
    return f"""
Hi {name},

We noticed you haven’t been fully satisfied with your recent experience. We’re here to help.

If there’s anything we can do to improve your service or support your needs, please reply to this message or reach out directly.

Your feedback matters, and we’d love to make things right.

Warm regards,
PrettyCHS Support Team
"""

with app.app_context():
    clients = db.session.execute(text("""
        SELECT id, full_name, churn_risk FROM client
        WHERE churn_risk = 'High Risk'
    """)).fetchall()

    for c in clients:
        message = generate_message(c.full_name or "there")
        db.session.execute(text("""
            INSERT INTO retention_log (client_id, email_sent, message)
            VALUES (:cid, :sent, :msg)
        """), {"cid": c.id, "sent": True, "msg": message})

    db.session.commit()
    print("✅ Retention emails logged for High Risk clients.")