from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..models import Doctor, Appointment, HealthCenter
from ..extensions import db
from .forms import AppointmentForm
from datetime import datetime, timedelta

patient_bp = Blueprint("patient", __name__, template_folder="templates")

@patient_bp.route("/dashboard")
@login_required
def dashboard():
    # show upcoming appointments and list of doctors
    upcoming = current_user.appointments
    doctors = Doctor.query.all()
    return render_template("patient/dashboard.html", appointments=upcoming, doctors=doctors)

@patient_bp.route("/book", methods=["GET", "POST"])
@login_required
def book_appointment():
    form = AppointmentForm()
    # populate doctor choices
    form.doctor_id.choices = [(d.id, f"{d.full_name} — {d.specialty or 'General'}") for d in Doctor.query.all()]

    if form.validate_on_submit():
        # parse datetime
        try:
            scheduled_at = datetime.strptime(form.scheduled_at.data, "%Y-%m-%d %H:%M")
        except ValueError:
            flash("Invalid datetime format. Use YYYY-MM-DD HH:MM", "danger")
            return render_template("patient/appointment_form.html", form=form)

        doctor = Doctor.query.get(form.doctor_id.data)
        if not doctor:
            flash("Doctor not found", "danger")
            return redirect(url_for("patient.book_appointment"))

        # check availability: simple no-overlap check for same doctor
        start = scheduled_at
        end = scheduled_at + timedelta(minutes=30)  # using default duration

        overlapping = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.status != 'cancelled',
            Appointment.scheduled_at < end,
            (Appointment.scheduled_at + db.literal_column("INTERVAL duration_minutes MINUTE")) > start
        ).first()

        # The db.literal_column on INTERVAL is sql-specific. Simpler approach: check by building Python times:
        if not overlapping:
            # fallback python check (safer)
            existing = Appointment.query.filter_by(doctor_id=doctor.id, status!='cancelled').all()
            conflict = False
            for ap in existing:
                ap_start = ap.scheduled_at
                ap_end = ap_start + timedelta(minutes=(ap.duration_minutes or 30))
                if not (end <= ap_start or start >= ap_end):
                    conflict = True
                    break
            if conflict:
                flash("Selected time conflicts with doctor's schedule. Choose another slot.", "warning")
                return render_template("patient/appointment_form.html", form=form)

        appt = Appointment(
            patient_id=current_user.id,
            doctor_id=doctor.id,
            scheduled_at=scheduled_at,
            duration_minutes=30,
            reason=form.reason.data,
            status="pending"
        )
        db.session.add(appt)
        db.session.commit()
        flash("Appointment requested. You will be notified when confirmed.", "success")
        return redirect(url_for("patient.dashboard"))

    return render_template("patient/appointment_form.html", form=form)

@patient_bp.route("/search-centers")
@login_required
def search_centers():
    # simple query to list health centers; add lat/lon filtering in next step
    q = request.args.get("q")
    if q:
        centers = HealthCenter.query.filter(HealthCenter.name.ilike(f"%{q}%") | HealthCenter.address.ilike(f"%{q}%")).all()
    else:
        centers = HealthCenter.query.all()
    return render_template("doctors/list.html", centers=centers)  # reuse template or make a new one
