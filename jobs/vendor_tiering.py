from app_factory import create_app, db
from sqlalchemy import text
from datetime import datetime

app = create_app()

with app.app_context():
    vendors = db.session.execute(text("""
        SELECT v.id AS vendor_id,
           MAX(COALESCE(r.rating, 0)) AS rating,
           MAX(v.coi_expiration) AS coi_expiration,
           COUNT(b.id) AS completed_batches
        FROM vendor v
        LEFT JOIN vendor_rating r ON v.id = r.vendor_id
        LEFT JOIN batches b ON v.batch = b.batch_code
        WHERE b.status = 'Completed' OR b.status IS NULL
        GROUP BY v.id
    """)).fetchall()

    for v in vendors:
        tier = "Watchlist"
        if v.rating >= 4 and v.coi_expiration and v.coi_expiration > datetime.utcnow().date() and v.completed_batches >= 10:
            tier = "Gold"
        elif v.rating >= 3 and v.coi_expiration and v.coi_expiration > datetime.utcnow().date() and v.completed_batches >= 5:
            tier = "Silver"

        db.session.execute(text("""
            UPDATE vendor SET tier = :tier WHERE id = :vid
        """), {"tier": tier, "vid": v.vendor_id})

    db.session.commit()
    print("✅ Vendor tiering complete.")