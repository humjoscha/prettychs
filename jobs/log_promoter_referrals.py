from app_factory import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    promoters = db.session.execute(text("""
        SELECT cf.client_id, c.full_name
        FROM client_feedback cf
        JOIN client c ON cf.client_id = c.id
        WHERE cf.satisfaction >= 4 AND cf.sentiment = 'Positive'
    """)).fetchall()

    for p in promoters:
        message = f"Hi {p.full_name}, thanks for being a Promoter! Refer a friend and earn a bonus."
        db.session.execute(text("""
            INSERT INTO referral_log (client_id, message, sent)
            VALUES (:cid, :msg, TRUE)
        """), {"cid": p.client_id, "msg": message})

    db.session.commit()
    print("✅ Referral messages logged for Promoters.")