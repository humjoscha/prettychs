from app_factory import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    results = db.session.execute(text("""
        SELECT department,
               COUNT(*) AS task_volume,
               AVG(response_time_minutes) AS avg_turnaround
        FROM support_tickets
        GROUP BY department
    """)).fetchall()

    for r in results:
        print(f"{r.department}: {r.task_volume} tasks, avg {round(r.avg_turnaround, 1)} min")