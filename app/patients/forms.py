from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, IntegerField, DateTimeField, SelectField
from wtforms.validators import DataRequired

class AppointmentForm(FlaskForm):
    doctor_id = SelectField("Doctor", coerce=int, validators=[DataRequired()])
    scheduled_at = StringField("Date & Time (YYYY-MM-DD HH:MM)", validators=[DataRequired()])
    reason = TextAreaField("Reason", validators=[DataRequired()])
    submit = SubmitField("Book Appointment")
