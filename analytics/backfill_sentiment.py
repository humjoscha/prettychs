from app_factory import create_app, db
from sqlalchemy import text
from datetime import datetime

app = create_app()

def classify_sentiment(comment):
    comment = comment.lower()
    if any(word in comment for word in ["excellent", "great", "happy", "satisfied", "amazing", "helpful"]):
        return "Positive"
    elif any(word in comment for word in ["bad", "poor", "unhappy", "frustrated", "terrible", "slow"]):
        return "Negative"
    else:
        return "Neutral"

with app.app_context():
    feedbacks = db.session.execute(text("""
        SELECT id, comments FROM client_feedback
        WHERE sentiment IS NULL AND comments IS NOT NULL
    """)).fetchall()

    for f in feedbacks:
        sentiment = classify_sentiment(f.comments)
        db.session.execute(text("""
            UPDATE client_feedback SET sentiment = :sent WHERE id = :fid
        """), {"sent": sentiment, "fid": f.id})

    db.session.commit()
    print(f"✅ Sentiment backfilled for {len(feedbacks)} entries.")