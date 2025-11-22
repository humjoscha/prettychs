import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app_factory import create_app
from prettychs.db import db
from prettychs.models import ServiceType

app = create_app()

with app.app_context():
    services = [
        ("GL01", "General Landscaping"),
        ("PL02", "Plumbing Repair"),
        ("HVAC03", "HVAC Maintenance"),
        ("EL04", "Electrical Work"),
        ("CL05", "Cleaning Services"),
        ("PM06", "Pest Management"),
        ("RW07", "Roofing Work"),
        ("PA08", "Painting & Finishing"),
        ("IN09", "Interior Design"),
        ("EX10", "Exterior Remodeling")
    ]

    for code, name in services:
        service = ServiceType(name=name)
        db.session.add(service)

    db.session.commit()
    print("✅ Service types seeded successfully.")