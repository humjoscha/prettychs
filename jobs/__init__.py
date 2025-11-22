"""
Jobs registry for PrettyCHS.
Centralizes recurring tasks for APScheduler.
"""

from prettychs.jobs.document_checks import check_expiring_documents
from prettychs.jobs.sla_alerts import monitor_sla
from prettychs.jobs.retention_emails import send_retention_emails
from prettychs.jobs.vendor_tiering import update_vendor_tiers

def register_jobs(scheduler):
    """
    Register all recurring jobs with the scheduler.
    """
    scheduler.add_job(
        func=check_expiring_documents,
        trigger="cron",
        hour=6,
        id="doc_expiration_check",
        replace_existing=True
    )

    scheduler.add_job(
        func=monitor_sla,
        trigger="interval",
        minutes=30,
        id="sla_monitor",
        replace_existing=True
    )

    scheduler.add_job(
        func=send_retention_emails,
        trigger="cron",
        day_of_week="mon",
        hour=9,
        id="retention_emails",
        replace_existing=True
    )

    scheduler.add_job(
        func=update_vendor_tiers,
        trigger="cron",
        day=1,
        hour=2,
        id="vendor_tiering",
        replace_existing=True
    )