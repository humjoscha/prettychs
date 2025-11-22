import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app_factory import create_app
from prettychs.db import db
from prettychs.models import Batch

app = create_app()

with app.app_context():
    batches = [
        ("US-TN-Williamson-ABC-0001", "US", "TN", "Williamson", "ABC", 1),
        ("US-TN-Davidson-XYZ-0002", "US", "TN", "Davidson", "XYZ", 2),
        ("US-TX-Travis-JKL-0003", "US", "TX", "Travis", "JKL", 3),
        ("US-FL-Miami-Dade-MNO-0004", "US", "FL", "Miami-Dade", "MNO", 4),
        ("US-CA-LosAngeles-PQR-0005", "US", "CA", "Los Angeles", "PQR", 5)
    ]

    for code, country, state, county, initials, seq in batches:
        batch = Batch(
            batch_code=code,
            country_code=country,
            state_code=state,
            county_name=county,
            vendor_initials=initials,
            sequence_number=seq
        )
        db.session.add(batch)

    db.session.commit()
    print("✅ Batch table seeded successfully.")