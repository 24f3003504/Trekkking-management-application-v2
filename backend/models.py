from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)   # 'admin' / 'staff' / 'trekker'
    is_active = db.Column(db.Boolean, default=True)   # False = blacklisted
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    staff_profile = db.relationship("StaffProfile", backref="user", uselist=False)
    trekker_profile = db.relationship("TrekkerProfile", backref="user", uselist=False)
    bookings = db.relationship("Booking", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class StaffProfile(db.Model):
    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    date_of_birth = db.Column(db.Date)
    phone_number = db.Column(db.String(20))
    languages_spoken = db.Column(db.String(255))       # comma-separated, e.g. "Hindi, English"
    treks_completed = db.Column(db.Integer, default=0)
    years_of_experience = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)           # average rating from trekkers
    specialization = db.Column(db.String(255))          # e.g. "High altitude, jungle trails"
    joining_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(20), default="active")  # active / blacklisted

    def __repr__(self):
        return f"<StaffProfile user_id={self.user_id}>"


class TrekkerProfile(db.Model):
    __tablename__ = "trekker_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    date_of_birth = db.Column(db.Date)
    phone_number = db.Column(db.String(20))
    emergency_contact_name = db.Column(db.String(120))
    emergency_contact_phone = db.Column(db.String(20))
    fitness_level = db.Column(db.String(20))            # Beginner / Intermediate / Advanced
    medical_conditions = db.Column(db.Text)              # free text: allergies, conditions, etc.
    treks_completed = db.Column(db.Integer, default=0)
    preferred_difficulty = db.Column(db.String(20))      # Easy / Moderate / Hard

    def __repr__(self):
        return f"<TrekkerProfile user_id={self.user_id}>"


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)        # Easy / Moderate / Hard
    duration = db.Column(db.Integer, nullable=False)             # duration in days
    available_slots = db.Column(db.Integer, nullable=False)
    assigned_staff_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    status = db.Column(db.String(20), default="Pending")         # Pending/Approved/Open/Closed/Completed
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)

    assigned_staff = db.relationship("User", backref="assigned_treks")
    bookings = db.relationship("Booking", backref="trek", lazy=True)

    def __repr__(self):
        return f"<Trek {self.name}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(20), default="Booked")        # Booked / Cancelled / Completed
    payment_status = db.Column(db.String(20), default="Pending")

    def __repr__(self):
        return f"<Booking user_id={self.user_id} trek_id={self.trek_id}>"