from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Trek, Booking, User
from decorators import role_required
from extensions import cache

staff_bp = Blueprint("staff", __name__, url_prefix="/api/staff")

ALLOWED_STAFF_TRANSITIONS = {
    "Ongoing": ["Open", "Closed"],
    "Completed": ["Ongoing"],
}

ALLOWED_BOOKING_STATUS_UPDATES = ["Completed", "Cancelled"]


def _get_owned_trek_or_none(trek_id, staff_id):
    return Trek.query.filter_by(id=trek_id, assigned_staff_id=staff_id).first()


@staff_bp.route("/dashboard", methods=["GET"])
@role_required("staff")
def dashboard():
    staff_id = int(get_jwt_identity())
    treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()

    trek_list = []
    total_registered = 0
    for trek in treks:
        registered_count = len(trek.bookings)
        total_registered += registered_count
        trek_list.append({
            "id": trek.id,
            "name": trek.name,
            "location": trek.location,
            "difficulty": trek.difficulty,
            "duration": trek.duration,
            "available_slots": trek.available_slots,
            "status": trek.status,
            "start_date": trek.start_date.isoformat() if trek.start_date else None,
            "end_date": trek.end_date.isoformat() if trek.end_date else None,
            "registered_count": registered_count,
        })

    return jsonify({
        "total_treks": len(treks),
        "total_registered": total_registered,
        "treks": trek_list,
    }), 200


@staff_bp.route("/treks/<int:trek_id>", methods=["GET"])
@role_required("staff")
def get_trek(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _get_owned_trek_or_none(trek_id, staff_id)
    if not trek:
        return jsonify({"msg": "Trek not found or not assigned to you"}), 404

    return jsonify({
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "duration": trek.duration,
        "available_slots": trek.available_slots,
        "status": trek.status,
        "start_date": trek.start_date.isoformat() if trek.start_date else None,
        "end_date": trek.end_date.isoformat() if trek.end_date else None,
        "registered_count": len(trek.bookings),
    }), 200


@staff_bp.route("/treks/<int:trek_id>/slots", methods=["PUT"])
@role_required("staff")
def update_slots(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _get_owned_trek_or_none(trek_id, staff_id)
    if not trek:
        return jsonify({"msg": "Trek not found or not assigned to you"}), 404

    data = request.get_json() or {}
    if "available_slots" not in data:
        return jsonify({"msg": "available_slots is required"}), 400

    try:
        new_slots = int(data["available_slots"])
    except (ValueError, TypeError):
        return jsonify({"msg": "available_slots must be an integer"}), 400

    if new_slots < 0:
        return jsonify({"msg": "available_slots cannot be negative"}), 400

    trek.available_slots = new_slots
    db.session.commit()
    cache.clear()

    return jsonify({"msg": "Slots updated", "available_slots": trek.available_slots}), 200


@staff_bp.route("/treks/<int:trek_id>/status", methods=["PUT"])
@role_required("staff")
def update_status(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _get_owned_trek_or_none(trek_id, staff_id)
    if not trek:
        return jsonify({"msg": "Trek not found or not assigned to you"}), 404

    data = request.get_json() or {}
    new_status = data.get("status")

    if new_status not in ALLOWED_STAFF_TRANSITIONS:
        return jsonify({
            "msg": f"Staff can only set status to one of {list(ALLOWED_STAFF_TRANSITIONS.keys())}"
        }), 400

    allowed_current = ALLOWED_STAFF_TRANSITIONS[new_status]
    if trek.status not in allowed_current:
        return jsonify({
            "msg": (f"Cannot set status to '{new_status}' from current status "
                    f"'{trek.status}'. Trek must currently be one of {allowed_current}.")
        }), 400

    trek.status = new_status
    db.session.commit()
    cache.clear()

    return jsonify({"msg": "Status updated", "status": trek.status}), 200


@staff_bp.route("/treks/<int:trek_id>/participants", methods=["GET"])
@role_required("staff")
def list_participants(trek_id):
    staff_id = int(get_jwt_identity())
    trek = _get_owned_trek_or_none(trek_id, staff_id)
    if not trek:
        return jsonify({"msg": "Trek not found or not assigned to you"}), 404

    participants = []
    for booking in trek.bookings:
        trekker = booking.user
        participants.append({
            "booking_id": booking.id,
            "user_id": trekker.id,
            "name": trekker.name,
            "email": trekker.email,
            "booking_date": booking.booking_date.isoformat() if booking.booking_date else None,
            "status": booking.status,
            "payment_status": booking.payment_status,
        })

    return jsonify({"trek_id": trek.id, "participants": participants}), 200


@staff_bp.route("/treks/<int:trek_id>/participants/<int:booking_id>", methods=["PUT"])
@role_required("staff")
def update_participant_status(trek_id, booking_id):
    staff_id = int(get_jwt_identity())
    trek = _get_owned_trek_or_none(trek_id, staff_id)
    if not trek:
        return jsonify({"msg": "Trek not found or not assigned to you"}), 404

    booking = Booking.query.filter_by(id=booking_id, trek_id=trek.id).first()
    if not booking:
        return jsonify({"msg": "Booking not found for this trek"}), 404

    data = request.get_json() or {}
    new_status = data.get("status")

    if new_status not in ALLOWED_BOOKING_STATUS_UPDATES:
        return jsonify({
            "msg": f"Staff can only set booking status to one of {ALLOWED_BOOKING_STATUS_UPDATES}"
        }), 400

    booking.status = new_status
    db.session.commit()

    return jsonify({"msg": "Booking status updated", "status": booking.status}), 200