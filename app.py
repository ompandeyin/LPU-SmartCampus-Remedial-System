import os
from datetime import datetime
import secrets
import string

from flask import Flask, render_template, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

from forms import LoginForm, SignupForm, SessionForm, MarkAttendanceForm

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)

@app.context_processor
def inject_now():
    from datetime import datetime
    return {"datetime": datetime}

# Stronger Secret Key
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(32))

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


# ==============================
# Secure LPU Code Generator
# ==============================
def generate_code(length=8):
    prefix = "LPU"
    chars = string.ascii_uppercase + string.digits
    random_part = "".join(secrets.choice(chars) for _ in range(length))
    return prefix + random_part


# ==============================
# User Model
# ==============================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120))
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="STUDENT")

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

    @property
    def is_authenticated(self): return True

    @property
    def is_active(self): return True

    @property
    def is_anonymous(self): return False

    def get_id(self): return str(self.id)


# ==============================
# Make-Up Session Model
# ==============================
class MakeupSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(120), nullable=False)
    section = db.Column(db.String(30), nullable=False)
    room = db.Column(db.String(30))

    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)

    code = db.Column(db.String(15), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    faculty = db.relationship("User", backref="makeup_sessions")

    def expired(self):
        return (datetime.utcnow() > self.end_time) or (not self.is_active)

    def status_badge(self):
        now = datetime.utcnow()
        if self.expired():
            return "Closed"
        if now < self.start_time:
            return "Upcoming"
        return "Live"


# ==============================
# Attendance Model
# ==============================
class MakeupAttendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    session_id = db.Column(db.Integer, db.ForeignKey("makeup_session.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    marked_at = db.Column(db.DateTime, default=datetime.utcnow)

    session = db.relationship("MakeupSession", backref="attendance")
    student = db.relationship("User", backref="makeup_attendance")

    __table_args__ = (
        db.UniqueConstraint("session_id", "student_id", name="uniq_session_student"),
    )


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ==============================
# Role Restriction Decorator
# ==============================
def require_role(role):
    from functools import wraps

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("login"))
            if current_user.role != role:
                flash("Unauthorized access.", "danger")
                return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# ==============================
# Routes
# ==============================

@app.get("/")
def landing():
    return render_template("landing.html")


@app.route("/signup/", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = SignupForm()

    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data.strip()).first():
            flash("Username already exists.", "danger")
            return render_template("auth/signup.html", form=form)

        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip() if form.email.data else None,
            role=form.role.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash("Account successfully created. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("auth/signup.html", form=form)


@app.route("/login/", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()

        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("dashboard"))

        flash("Invalid credentials. Please try again.", "danger")

    return render_template("auth/login.html", form=form)


@app.get("/logout/")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.get("/dashboard/")
@login_required
def dashboard():

    if current_user.role == "FACULTY":
        total = MakeupSession.query.filter_by(faculty_id=current_user.id).count()
        live = (MakeupSession.query
                .filter_by(faculty_id=current_user.id, is_active=True)
                .filter(MakeupSession.end_time > datetime.utcnow())
                .count())

        return render_template("faculty/dashboard.html", total=total, live=live)

    total = MakeupAttendance.query.filter_by(student_id=current_user.id).count()

    recent = (MakeupAttendance.query
              .filter_by(student_id=current_user.id)
              .join(MakeupSession)
              .order_by(MakeupAttendance.marked_at.desc())
              .limit(5)
              .all())

    return render_template("student/dashboard.html", total=total, recent=recent)


# ==============================
# Faculty Routes
# ==============================

@app.get("/faculty/sessions/")
@login_required
@require_role("FACULTY")
def faculty_sessions():

    sessions = (MakeupSession.query
                .filter_by(faculty_id=current_user.id)
                .order_by(MakeupSession.start_time.desc())
                .all())

    return render_template("faculty/sessions.html", sessions=sessions)


@app.route("/faculty/sessions/create/", methods=["GET", "POST"])
@login_required
@require_role("FACULTY")
def create_session():
    form = SessionForm()

    if form.validate_on_submit():

        while True:
            code = generate_code()
            if not MakeupSession.query.filter_by(code=code).first():
                break

        session = MakeupSession(
            faculty_id=current_user.id,
            title=form.title.data.strip(),
            subject=form.subject.data.strip(),
            section=form.section.data.strip(),
            room=form.room.data.strip() if form.room.data else None,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            code=code,
            is_active=True
        )

        db.session.add(session)
        db.session.commit()

        flash(f"Session created successfully. Code: {session.code}", "success")
        return redirect(url_for("session_detail", session_id=session.id))

    return render_template("faculty/create_session.html", form=form)



@app.get("/faculty/sessions/<int:session_id>/")
@login_required
@require_role("FACULTY")
def session_detail(session_id):

    session = MakeupSession.query.filter_by(
        id=session_id,
        faculty_id=current_user.id
    ).first_or_404()

    records = (MakeupAttendance.query
               .filter_by(session_id=session.id)
               .join(User)
               .order_by(MakeupAttendance.marked_at.desc())
               .all())

    return render_template(
        "faculty/session_detail.html",
        session=session,
        records=records
    )




@app.route("/student/mark/", methods=["GET", "POST"])
@login_required
@require_role("STUDENT")
def mark_attendance():

    form = MarkAttendanceForm()

    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        session = MakeupSession.query.filter_by(code=code).first()

        if not session:
            flash("Invalid session code.", "danger")
            return redirect(url_for("mark_attendance"))

        if session.expired():
            flash("Session has expired or is closed.", "danger")
            return redirect(url_for("mark_attendance"))

        existing = MakeupAttendance.query.filter_by(
            session_id=session.id,
            student_id=current_user.id
        ).first()

        if existing:
            flash("Attendance already marked for this session.", "info")
            return redirect(url_for("my_attendance"))

        attendance = MakeupAttendance(
            session_id=session.id,
            student_id=current_user.id
        )

        db.session.add(attendance)
        db.session.commit()

        flash(f"Attendance successfully validated for {session.title}.", "success")
        return redirect(url_for("my_attendance"))

    return render_template("student/mark_attendance.html", form=form)


@app.get("/student/my-attendance/")
@login_required
@require_role("STUDENT")
def my_attendance():

    records = (MakeupAttendance.query
               .filter_by(student_id=current_user.id)
               .join(MakeupSession)
               .order_by(MakeupAttendance.marked_at.desc())
               .all())

    return render_template("student/my_attendance.html", records=records)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)