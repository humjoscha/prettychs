# prettychs/jobs/document_checks.py
from prettychs.db import db
from prettychs.models import Document

def check_expiring_documents():
    """
    Daily job to check for expiring documents and trigger reminders.
    """
    with db.engine.connect() as conn:
        result = conn.execute(
            "SELECT id, name, expiration_date FROM documents WHERE expiration_date < NOW() + INTERVAL 30 DAY"
        )
        for row in result:
            # Here you’d trigger reminder emails or log alerts
            print(f"Document {row.name} (ID {row.id}) is expiring soon.")