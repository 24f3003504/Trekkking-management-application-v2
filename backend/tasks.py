import csv
import os
from datetime import datetime, timedelta, timezone

import requests
from flask import current_app

from celery_app import celery
from models import db, Trek, Booking, User


# Job 1: Daily reminder for upcoming treks (Google Chat webhook)
# Runs automatically every day at 8:00 AM via Celery Beat (see celery_app.py)
@celery.task(name="tasks.send_daily_reminders")
def send_daily_reminders():
    webhook_url = current_app.config.get("GCHAT_WEBHOOK_URL")

    now = datetime.now(timezone.utc)
    window_end = now + timedelta(hours=48)

    upcoming_treks = Trek.query.filter(
        Trek.start_date.isnot(None),
        Trek.start_date >= now,
        Trek.start_date <= window_end,
        Trek.status.in_(["Open", "Closed", "Ongoing"])
    ).all()

    sent_count = 0
    skipped = []

    for trek in upcoming_treks:
        bookings = Booking.query.filter_by(trek_id=trek.id, status="Booked").all()
        if not bookings:
            continue

        names = ", ".join(b.user.name for b in bookings if b.user)
        message_text = (
            f"Reminder: {trek.name} ({trek.location}) starts on "
            f"{trek.start_date.strftime('%d %b %Y')}.\n"
            f"Registered trekkers ({len(bookings)}): {names}"
        )

        if not webhook_url:
            skipped.append(f"{trek.name} (no webhook configured)")
            continue

        try:
            resp = requests.post(webhook_url, json={"text": message_text}, timeout=10)
            resp.raise_for_status()
            sent_count += 1
        except requests.RequestException as e:
            skipped.append(f"{trek.name} (error: {e})")

    return {
        "checked_treks": len(upcoming_treks),
        "reminders_sent": sent_count,
        "skipped": skipped,
        "webhook_configured": bool(webhook_url)
    }



# Job 2: Monthly activity report for Admin (HTML, saved to reports/ folder)
# Runs automatically on the 1st of every month at 00:05 via Celery Beat
@celery.task(name="tasks.generate_monthly_report")
def generate_monthly_report():
    now = datetime.now(timezone.utc)
    # Report covers the PREVIOUS calendar month.
    first_of_this_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    last_month_end = first_of_this_month - timedelta(seconds=1)
    last_month_start = last_month_end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    treks_conducted = Trek.query.filter(
        Trek.status == "Completed",
        Trek.end_date.isnot(None),
        Trek.end_date >= last_month_start,
        Trek.end_date <= last_month_end
    ).all()

    trek_ids = [t.id for t in treks_conducted]
    bookings_in_period = Booking.query.filter(
        Booking.trek_id.in_(trek_ids),
        Booking.status == "Completed"
    ).all() if trek_ids else []

    participant_count = len(bookings_in_period)

    popular = sorted(treks_conducted, key=lambda t: len(t.bookings), reverse=True)[:5]

    rows_html = "".join(
        f"<tr><td>{t.name}</td><td>{t.location}</td><td>{len(t.bookings)}</td></tr>"
        for t in popular
    ) or "<tr><td colspan='3'>No treks completed this period</td></tr>"

    html = f"""<!DOCTYPE html>
                <html>
                <head><meta charset="utf-8"><title>Monthly Trekking Report - {last_month_start.strftime('%B %Y')}</title></head>
                <body style="font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto;">
                <h1>Monthly Trekking Activity Report</h1>
                <h2>{last_month_start.strftime('%B %Y')}</h2>
                <p><strong>Treks conducted:</strong> {len(treks_conducted)}</p>
                <p><strong>Participants:</strong> {participant_count}</p>
                <h3>Popular Treks</h3>
                <table border="1" cellpadding="6" cellspacing="0">
                <tr><th>Trek Name</th><th>Location</th><th>Total Bookings</th></tr>
                {rows_html}
                </table>
                <p style="color:#888; font-size: 12px;">Generated automatically by Trekking Management System.</p>
                </body>
                </html>"""

    filename = f"report_{last_month_start.strftime('%Y_%m')}.html"
    filepath = os.path.join(current_app.config["REPORTS_DIR"], filename)
    with open(filepath, "w") as f:
        f.write(html)

    return {
        "filename": filename,
        "treks_conducted": len(treks_conducted),
        "participants": participant_count
    }


# Job 3: User-triggered async CSV export of booking history
@celery.task(name="tasks.export_booking_history_csv", bind=True)
def export_booking_history_csv(self, user_id):
    user = User.query.get(user_id)
    if not user:
        return {"error": "User not found"}

    bookings = Booking.query.filter_by(user_id=user_id).all()

    filename = f"booking_history_user{user_id}_{self.request.id}.csv"
    filepath = os.path.join(current_app.config["EXPORTS_DIR"], filename)

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["User ID", "Trek Name", "Location", "Booking Status", "Booking Date", "Start Date", "End Date"])
        for b in bookings:
            writer.writerow([
                user_id,
                b.trek.name if b.trek else "",
                b.trek.location if b.trek else "",
                b.status,
                b.booking_date.isoformat() if b.booking_date else "",
                b.trek.start_date.isoformat() if b.trek and b.trek.start_date else "",
                b.trek.end_date.isoformat() if b.trek and b.trek.end_date else "",
            ])

    return {"filename": filename, "row_count": len(bookings)}