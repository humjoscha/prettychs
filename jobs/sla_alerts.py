from datetime import datetime
from sqlalchemy import text
from prettychs.app_factory import create_app, db
from prettychs import mail
from email_utils import send_email  # adjust import if needed

app = create_app()

department_leads = {
    "Finance": "finance@prettychs.com",
    "HR": "hr@prettychs.com",
    "IT": "it@prettychs.com",
    "Marketing": "marketing@prettychs.com"
}

with app.app_context():
    violations = db.session.execute(text("""
        SELECT work_order_id, department, work_order_date,
               DATEDIFF(CURDATE(), work_order_date) AS days_open
        FROM work_orders
        WHERE status != 'Completed' AND DATEDIFF(CURDATE(), work_order_date) > 5
    """)).fetchall()

    for v in violations:
        db.session.execute(text("""
            INSERT INTO sla_violation_log (work_order_id, department, days_open, timestamp)
            VALUES (:id, :dept, :days, :ts)
        """), {
            "id": v.work_order_id,
            "dept": v.department,
            "days": v.days_open,
            "ts": datetime.utcnow()
        })

        send_email(department_leads[v.department], "SLA Violation Alert",
            f"Work Order {v.work_order_id} is overdue by {v.days_open} days.")

    db.session.commit()
    print(f"✅ SLA alerts sent: {len(violations)} violations logged.")