from app_factory import create_app, db
from sqlalchemy import text
from datetime import datetime

app = create_app()

def score_loyalty(satisfaction, sentiment, feedback_count):
    if satisfaction >= 4 and sentiment == "Positive" and feedback_count >= 2:
        return "Promoter"
    elif satisfaction >= 3 and sentiment == "Neutral":
        return "Passive"
    else:
        return "At-Risk"

with app.app_context():
    clients = db.session.execute(text("""
        SELECT client_id
        FROM client_feedback
        GROUP BY client_id
    """)).fetchall()

    for c in clients:
        stats = db.session.execute(text("""
            SELECT ROUND(AVG(satisfaction), 2) AS avg_satisfaction,
                   sentiment,
                   COUNT(*) AS feedback_count
            FROM client_feedback
            WHERE client_id = :cid
            GROUP BY sentiment
            ORDER BY COUNT(*) DESC
            LIMIT 1
        """), {"cid": c.client_id}).fetchone()

        if stats:
            loyalty = score_loyalty(stats.avg_satisfaction, stats.sentiment, stats.feedback_count)
            db.session.execute(text("""
                UPDATE client SET loyalty_status = :loyalty WHERE id = :cid
            """), {"loyalty": loyalty, "cid": c.client_id})

    db.session.commit()
    print("✅ Loyalty scoring complete for all clients.")