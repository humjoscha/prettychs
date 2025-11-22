violations = db.session.execute(text("""
    SELECT work_order_id, department, DATEDIFF(CURDATE(), work_order_date) AS days_open
    FROM work_orders
    WHERE status != 'Completed' AND DATEDIFF(CURDATE(), work_order_date) > 10
""")).fetchall()

for v in violations:
    db.session.execute(text("""
        INSERT INTO sla_escalation_log (work_order_id, department, days_open, escalated_to, timestamp)
        VALUES (:id, :dept, :days, 'admin@prettychs.com', :ts)
    """), {
        "id": v.work_order_id,
        "dept": v.department,
        "days": v.days_open,
        "ts": datetime.utcnow()
    })

    send_email("admin@prettychs.com", "🚨 SLA Escalation Alert",
        f"Work Order {v.work_order_id} is overdue by {v.days_open} days and has been escalated.")

db.session.commit()