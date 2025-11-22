from app_factory import create_app, db
from sqlalchemy import text
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    clients = db.session.execute(text("""
        SELECT client_id,
               MAX(satisfaction) AS satisfaction,
               MAX(sentiment) AS sentiment,
               MAX(timestamp) AS last_feedback,
               COUNT(*) AS feedback_count
        FROM client_feedback
        GROUP BY client_id
    """)).fetchall()

    for c in clients:
        risk = "Low Risk"
        days_since = (datetime.utcnow() - c.last_feedback).days if c.last_feedback else 999

        if c.satisfaction <= 2 or c.sentiment == "Negative" or days_since > 90:
            risk = "High Risk"
        elif c.satisfaction == 3 or c.sentiment == "Neutral" or 30 < days_since <= 90:
            risk = "Medium Risk"

        db.session.execute(text("""
            UPDATE client SET churn_risk = :risk WHERE id = :cid
        """), {"risk": risk, "cid": c.client_id})

    db.session.commit()
    print("✅ Churn risk scoring complete.")