from flask import Blueprint, request, jsonify, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from celery.result import AsyncResult
from models import db, User, TrekkerProfile, Trek, Booking
from decorators import role_required
from config import Config
from extensions import cache
from celery_app import celery
from tasks import export_booking_history_csv

trekker_bp = Blueprint("trekker", __name__, url_prefix="/api/trekker")

# Profile
@trekker_bp.route("/profile", methods=["GET"])
@role_required("trekker")
def get_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.trekker_profile 

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "date_of_birth": profile.date_of_birth,
        "phone_number": profile.phone_number,
        "emergency_contact_name": profile.emergency_contact_name,
        "emergency_contact_phone": profile.emergency_contact_phone,
        "fitness_level": profile.fitness_level,
        "medical_conditions": profile.medical_conditions,
        "treks_completed": profile.treks_completed,
        "preferred_difficulty": profile.preferred_difficulty
    }), 200


@trekker_bp.route("/profile", methods=["PUT"])
@role_required("trekker")
def update_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    profile = user.trekker_profile
    data = request.get_json() or {}

    if "name" in data:
        user.name = data["name"]

    for field in [
        "date_of_birth", "phone_number", "emergency_contact_name",
        "emergency_contact_phone", "fitness_level", "medical_conditions",
        "preferred_difficulty"
    ]:
        if field in data:
            setattr(profile, field, data[field])

    db.session.commit()
    return jsonify({"message": "Profile updated"}), 200


# Browsing, Searching, and Filtering of Treks
@trekker_bp.route("/treks", methods=["GET"])
@role_required("trekker")
@cache.cached(timeout=60, query_string=True)
def browse_treks():
    query = Trek.query.filter_by(status="Open")

    difficulty = request.args.get("difficulty")
    location = request.args.get("location")
    duration = request.args.get("duration")

    if difficulty:
        query = query.filter(Trek.difficulty.ilike(difficulty))
    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if duration:
        query = query.filter(Trek.duration == int(duration))

    treks = query.all()
    return jsonify([{
        "id": t.id,
        "name": t.name,
        "location": t.location,
        "difficulty": t.difficulty,
        "duration": t.duration,
        "available_slots": t.available_slots,
        "status": t.status,
        "start_date": t.start_date,
        "end_date": t.end_date
    } for t in treks]), 200


# Booking Treks
@trekker_bp.route("/treks/<int:trek_id>/book", methods=["POST"])
@role_required("trekker")
def book_trek(trek_id):
    user_id = int(get_jwt_identity())
    trek = Trek.query.get(trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    if trek.status != "Open":
        return jsonify({"error": "Trek is not open for booking"}), 400

    if trek.available_slots <= 0:
        return jsonify({"error": "No slots available"}), 400


    existing = Booking.query.filter(
        Booking.user_id == user_id,
        Booking.trek_id == trek_id,
        Booking.status.in_(["Booked", "Completed"])
    ).first()

    if existing:
        return jsonify({"error": "You already have an active booking for this trek"}), 409

    booking = Booking(
        user_id=user_id,
        trek_id=trek_id,
        status="Booked",
        payment_status="Pending"
    )
    trek.available_slots -= 1

    db.session.add(booking)
    db.session.commit()
    cache.clear()

    return jsonify({
        "message": "Trek booked successfully",
        "booking_id": booking.id
    }), 201


# Booking history
@trekker_bp.route("/bookings", methods=["GET"])
@role_required("trekker")
def my_bookings():
    user_id = int(get_jwt_identity())
    bookings = Booking.query.filter_by(user_id=user_id).all()

    return jsonify([{
        "booking_id": b.id,
        "trek_id": b.trek_id,
        "trek_name": b.trek.name,
        "location": b.trek.location,
        "start_date": b.trek.start_date,
        "end_date": b.trek.end_date,
        "booking_date": b.booking_date,
        "status": b.status,
        "payment_status": b.payment_status
    } for b in bookings]), 200


@trekker_bp.route("/bookings/<int:booking_id>/cancel", methods=["PUT"])
@role_required("trekker")
def cancel_booking(booking_id):
    user_id = int(get_jwt_identity())
    booking = Booking.query.filter_by(id=booking_id, user_id=user_id).first()

    if not booking:
        return jsonify({"error": "Booking not found"}), 404

    if booking.status != "Booked":
        return jsonify({"error": f"Cannot cancel a booking with status '{booking.status}'"}), 400

    booking.status = "Cancelled"
    booking.trek.available_slots += 1  # give the slot back

    db.session.commit()
    cache.clear()
    return jsonify({"message": "Booking cancelled"}), 200


# user-triggered async CSV export of booking history
@trekker_bp.route("/export-history", methods=["POST"])
@role_required("trekker")
def trigger_export_history():
    user_id = int(get_jwt_identity())
    task = export_booking_history_csv.delay(user_id)
    return jsonify({"message": "Export started", "task_id": task.id}), 202


@trekker_bp.route("/export-history/<task_id>", methods=["GET"])
@role_required("trekker")
def check_export_status(task_id):
    result = AsyncResult(task_id, app=celery)
    response = {"task_id": task_id, "state": result.state}
    if result.state == "SUCCESS":
        response["result"] = result.result
    elif result.state == "FAILURE":
        response["error"] = str(result.result)
    return jsonify(response), 200


@trekker_bp.route("/export-history/<task_id>/download", methods=["GET"])
@role_required("trekker")
def download_export(task_id):
    result = AsyncResult(task_id, app=celery)
    if result.state != "SUCCESS":
        return jsonify({"error": "Export not ready yet", "state": result.state}), 400
    filename = result.result.get("filename")
    if not filename:
        return jsonify({"error": "Export file not found"}), 404
    return send_from_directory(Config.EXPORTS_DIR, filename, as_attachment=True)