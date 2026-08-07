import os
from flask import Blueprint, request, jsonify, send_from_directory
from celery.result import AsyncResult
from models import db, User, StaffProfile, TrekkerProfile, Trek, Booking
from decorators import role_required
from datetime import datetime
from config import Config
from celery_app import celery
from tasks import send_daily_reminders, generate_monthly_report
from extensions import cache

admin_bp = Blueprint("admin_bp", __name__, url_prefix="/api/admin")


ALLOWED_ADMIN_TREK_TRANSITIONS = {
    "Pending": ["Approved"],
    "Approved": ["Open", "Pending"],
    "Open": ["Closed"],
    "Closed": ["Open"],
}
STAFF_ONLY_STATUSES = ["Ongoing", "Completed"]

# Dashboard
@admin_bp.route("/dashboard", methods=["GET"])
@role_required("admin")
def dashboard_stats():
    return jsonify({
        "total_treks": Trek.query.count(),
        "total_users": User.query.filter_by(role="trekker").count(),
        "total_staff": User.query.filter_by(role="staff").count(),
        "total_bookings": Booking.query.count()
    }), 200


# Treks CRUD
@admin_bp.route("/treks", methods=["GET"])  
@role_required("admin")
@cache.cached(timeout=15, query_string=True)
def list_treks():
    q = request.args.get("q", "").strip()
    query = Trek.query
    if q:
        if q.isdigit():
            query = query.filter(Trek.id == int(q))
        else:
            query = query.filter(Trek.name.ilike(f"%{q}%"))
    treks = query.all()
    return jsonify([{
        "id": t.id,
        "name": t.name,
        "location": t.location,
        "difficulty": t.difficulty,
        "duration": t.duration,
        "available_slots": t.available_slots,
        "assigned_staff_id": t.assigned_staff_id,
        "status": t.status,
        "start_date": t.start_date.isoformat() if t.start_date else None,
        "end_date": t.end_date.isoformat() if t.end_date else None
    } for t in treks]), 200


@admin_bp.route("/treks", methods=["POST"])
@role_required("admin")
def create_trek():
    data = request.get_json() or {}
    required = ["name", "location", "difficulty", "duration", "available_slots"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    status = data.get("status", "Pending")
    if status in STAFF_ONLY_STATUSES:
        return jsonify({"error": f"Cannot create a trek directly with status '{status}' — that's set by staff during execution"}), 400
    if status not in ALLOWED_ADMIN_TREK_TRANSITIONS and status != "Pending":
        return jsonify({"error": f"Invalid status '{status}'. Must be one of: Pending, Approved, Open, Closed"}), 400

    trek = Trek(
        name=data["name"],
        location=data["location"],
        difficulty=data["difficulty"],
        duration=data["duration"],
        available_slots=data["available_slots"],
        status=status,
        start_date=datetime.fromisoformat(data["start_date"]) if data.get("start_date") else None,
        end_date=datetime.fromisoformat(data["end_date"]) if data.get("end_date") else None
    )
    db.session.add(trek)
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Trek created", "id": trek.id}), 201


@admin_bp.route("/treks/<int:trek_id>", methods=["PUT"])
@role_required("admin")
def update_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json() or {}

    if "status" in data:
        new_status = data["status"]
        if new_status in STAFF_ONLY_STATUSES:
            return jsonify({"error": f"Cannot set status to '{new_status}' — that's staff-controlled (execution lifecycle)"}), 400
        allowed_next = ALLOWED_ADMIN_TREK_TRANSITIONS.get(trek.status, [])
        if new_status not in allowed_next:
            return jsonify({
                "error": f"Invalid status transition from '{trek.status}' to '{new_status}'",
                "allowed_transitions": allowed_next
            }), 400
        trek.status = new_status

    for field in ["name", "location", "difficulty", "duration", "available_slots"]:
        if field in data:
            setattr(trek, field, data[field])
    if "start_date" in data:
        trek.start_date = datetime.fromisoformat(data["start_date"]) if data["start_date"] else None
    if "end_date" in data:
        trek.end_date = datetime.fromisoformat(data["end_date"]) if data["end_date"] else None

    db.session.commit()
    cache.clear()
    return jsonify({"message": "Trek updated"}), 200


@admin_bp.route("/treks/<int:trek_id>", methods=["DELETE"])
@role_required("admin")
def delete_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404
    db.session.delete(trek)
    db.session.commit()
    cache.clear()
    return jsonify({"message": "Trek deleted"}), 200


@admin_bp.route("/treks/<int:trek_id>/assign", methods=["POST"])
@role_required("admin")
def assign_staff_to_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json() or {}
    staff_id = data.get("staff_id")
    if not staff_id:
        return jsonify({"error": "staff_id is required"}), 400

    staff = User.query.filter_by(id=staff_id, role="staff").first()
    if not staff:
        return jsonify({"error": "Staff member not found"}), 404
    if not staff.is_active:
        return jsonify({"error": "Cannot assign a deactivated staff member"}), 400

    trek.assigned_staff_id = staff.id
    db.session.commit()
    cache.clear()
    return jsonify({"message": f"Trek assigned to staff {staff.name}"}), 200


# Staff Management
@admin_bp.route("/staff", methods=["GET"])
@role_required("admin")
def list_staff():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="staff")
    if q:
        if q.isdigit():
            query = query.filter(User.id == int(q))
        else:
            query = query.filter(User.name.ilike(f"%{q}%"))
    staff_members = query.all()
    return jsonify([{
        "id": s.id,
        "name": s.name,
        "email": s.email,
        "is_active": s.is_active,
        "profile": {
            "phone_number": s.staff_profile.phone_number,
            "specialization": s.staff_profile.specialization,
            "years_of_experience": s.staff_profile.years_of_experience,
            "status": s.staff_profile.status
        } if s.staff_profile else None
    } for s in staff_members]), 200


@admin_bp.route("/staff", methods=["POST"])
@role_required("admin")
def create_staff():
    data = request.get_json() or {}
    required = ["name", "email", "password"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    email = data["email"].strip().lower()

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(name=data["name"], email=email, role="staff")
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()  

    profile = StaffProfile(
        user_id=user.id,
        phone_number=data.get("phone_number"),
        specialization=data.get("specialization"),
        years_of_experience=data.get("years_of_experience"),
        languages_spoken=data.get("languages_spoken"),
        status=data.get("status", "Active")
    )
    db.session.add(profile)
    db.session.commit()
    return jsonify({"message": "Staff account created", "id": user.id}), 201


# Trekkers
@admin_bp.route("/users", methods=["GET"])
@role_required("admin")
def list_users():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="trekker")
    if q:
        if q.isdigit():
            query = query.filter(User.id == int(q))
        else:
            query = query.filter(User.name.ilike(f"%{q}%"))
    users = query.all()
    return jsonify([{
        "id": u.id,
        "name": u.name,
        "email": u.email,
        "is_active": u.is_active
    } for u in users]), 200

# Blacklist
@admin_bp.route("/accounts/<int:user_id>/toggle-active", methods=["POST"])
@role_required("admin")
def toggle_active(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    if user.role == "admin":
        return jsonify({"error": "Cannot deactivate an admin account"}), 400

    user.is_active = not user.is_active
    db.session.commit()
    return jsonify({
        "message": f"User {'activated' if user.is_active else 'deactivated'}",
        "is_active": user.is_active
    }), 200


# Bookings
@admin_bp.route("/bookings", methods=["GET"])
@role_required("admin")
def list_all_bookings():
    query = Booking.query

    status = request.args.get("status")
    if status:
        query = query.filter(Booking.status == status)

    user_id = request.args.get("user_id")
    if user_id:
        query = query.filter(Booking.user_id == user_id)

    trek_id = request.args.get("trek_id")
    if trek_id:
        query = query.filter(Booking.trek_id == trek_id)

    bookings = query.all()
    return jsonify([{
        "id": b.id,
        "user_id": b.user_id,
        "user_name": b.user.name if b.user else None,
        "trek_id": b.trek_id,
        "trek_name": b.trek.name if b.trek else None,
        "booking_date": b.booking_date.isoformat() if b.booking_date else None,
        "status": b.status,
        "payment_status": b.payment_status
    } for b in bookings]), 200


# Jobs
@admin_bp.route("/jobs/send-reminders", methods=["POST"])
@role_required("admin")
def trigger_reminders():
    task = send_daily_reminders.delay()
    return jsonify({"message": "Reminder job triggered", "task_id": task.id}), 202


@admin_bp.route("/jobs/generate-report", methods=["POST"])
@role_required("admin")
def trigger_report():
    task = generate_monthly_report.delay()
    return jsonify({"message": "Report generation triggered", "task_id": task.id}), 202


@admin_bp.route("/jobs/<task_id>", methods=["GET"])
@role_required("admin")
def check_job_status(task_id):
    result = AsyncResult(task_id, app=celery)
    response = {"task_id": task_id, "state": result.state}
    if result.state == "SUCCESS":
        response["result"] = result.result
    elif result.state == "FAILURE":
        response["error"] = str(result.result)
    return jsonify(response), 200


@admin_bp.route("/reports", methods=["GET"])
@role_required("admin")
def list_reports():
    files = sorted(os.listdir(Config.REPORTS_DIR), reverse=True)
    return jsonify(files), 200


@admin_bp.route("/reports/<filename>", methods=["GET"])
@role_required("admin")
def download_report(filename):
    return send_from_directory(Config.REPORTS_DIR, filename)