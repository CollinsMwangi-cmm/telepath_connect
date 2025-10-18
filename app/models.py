from datetime import datetime
from .extensions import db
from flask_login import UserMixin
from .extensions import login_manager

# simple User-like for patients (could extend to staff later)

class Patient(db.Model, UserMixin):
    __tablename__ = "patients"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    appointments = db.relationship("Appointment", back_populates="patient")

    def check_password(self, password, bcrypt):
        return bcrypt.check_password_hash(self.password_hash, password)

class Doctor(db.Model):
    __tablename__ = "doctors"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    specialty = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    # link to a health center (optional)
    health_center_id = db.Column(db.Integer, db.ForeignKey("health_centers.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    appointments = db.relationship("Appointment", back_populates="doctor")
    health_center = db.relationship("HealthCenter", back_populates="doctors")

class HealthCenter(db.Model):
    __tablename__ = "health_centers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.String(255))
    latitude = db.Column(db.Float)   # for nearby search
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    doctors = db.relationship("Doctor", back_populates="health_center")

class Appointment(db.Model):
    __tablename__ = "appointments"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    scheduled_at = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, default=30)
    reason = db.Column(db.String(255))
    status = db.Column(db.String(20), default="pending")  # pending, confirmed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship("Patient", back_populates="appointments")
    doctor = db.relationship("Doctor", back_populates="appointments")

# Login loader
@login_manager.user_loader
def load_user(user_id):
    return Patient.query.get(int(user_id))
