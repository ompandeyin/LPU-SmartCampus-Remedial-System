from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, DateTimeLocalField
from wtforms.validators import (
    DataRequired, Length, Email, Optional,
    EqualTo, ValidationError, Regexp
)


# ==========================
# Signup Form
# ==========================
class SignupForm(FlaskForm):

    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=80)
        ]
    )

    email = StringField(
        "Email",
        validators=[
            Optional(),
            Email(),
            Length(max=120)
        ]
    )

    role = SelectField(
        "Role",
        choices=[
            ("FACULTY", "Instructor"),
            ("STUDENT", "Student")
        ],
        validators=[DataRequired()]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=6, message="Password must be at least 6 characters long.")
        ]
    )

    confirm = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords do not match.")
        ]
    )


# ==========================
# Login Form
# ==========================
class LoginForm(FlaskForm):

    username = StringField(
        "Username",
        validators=[DataRequired()]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )


# ==========================
# Session Creation Form
# ==========================
class SessionForm(FlaskForm):

    title = StringField(
        "Session Title",
        validators=[
            DataRequired(),
            Length(max=200)
        ]
    )

    subject = StringField(
        "Subject",
        validators=[
            DataRequired(),
            Length(max=120)
        ]
    )

    section = StringField(
        "Section",
        validators=[
            DataRequired(),
            Length(max=30)
        ]
    )

    room = StringField(
        "Room Number",
        validators=[
            Optional(),
            Length(max=30)
        ]
    )

    start_time = DateTimeLocalField(
        "Start Time",
        format="%Y-%m-%dT%H:%M",
        validators=[DataRequired()]
    )

    end_time = DateTimeLocalField(
        "End Time",
        format="%Y-%m-%dT%H:%M",
        validators=[DataRequired()]
    )

    def validate_end_time(self, field):
        if self.start_time.data and field.data:
            if field.data <= self.start_time.data:
                raise ValidationError(
                    "End time must be later than start time."
                )


# ==========================
# Attendance Validation Form
# ==========================
class MarkAttendanceForm(FlaskForm):

    code = StringField(
        "Session Code",
        validators=[
            DataRequired(),
            Length(min=11, max=15),
            Regexp(
                r"^LPU[A-Z0-9]+$",
                message="Invalid code format. Must start with LPU."
            )
        ]
    )