from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="seeker")  # seeker | employer | admin
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    seeker_profile = db.relationship("SeekerProfile", backref="user", uselist=False,
                                     cascade="all, delete-orphan")
    employer_profile = db.relationship("EmployerProfile", backref="user", uselist=False,
                                       cascade="all, delete-orphan")
    notifications = db.relationship("Notification", backref="user", lazy="dynamic",
                                    cascade="all, delete-orphan")

    @property
    def is_active(self):  # used by Flask-Login
        return self.active

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class SeekerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    phone = db.Column(db.String(30))
    location = db.Column(db.String(100))
    headline = db.Column(db.String(150))          # e.g. "Community health worker"
    bio = db.Column(db.Text)
    education_level = db.Column(db.String(80))
    experience_level = db.Column(db.String(50))
    skills = db.Column(db.Text)                   # comma separated: "Excel, Teaching, Arabic"
    cv_filename = db.Column(db.String(255))       # stored (random) name of the main CV

    educations = db.relationship("Education", backref="profile", cascade="all, delete-orphan")
    experiences = db.relationship("Experience", backref="profile", cascade="all, delete-orphan")
    documents = db.relationship("Document", backref="profile", cascade="all, delete-orphan")
    saved_jobs = db.relationship("SavedJob", backref="profile", cascade="all, delete-orphan")


class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("seeker_profile.id"), nullable=False)
    institution = db.Column(db.String(150), nullable=False)
    qualification = db.Column(db.String(150), nullable=False)
    year_completed = db.Column(db.String(10))


class Experience(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("seeker_profile.id"), nullable=False)
    organisation = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(150), nullable=False)
    start_year = db.Column(db.String(10))
    end_year = db.Column(db.String(10))
    description = db.Column(db.Text)


class Document(db.Model):
    """Certificates and other private files."""
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("seeker_profile.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    stored_name = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class EmployerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    org_name = db.Column(db.String(150), nullable=False)
    sector = db.Column(db.String(100))
    description = db.Column(db.Text)
    website = db.Column(db.String(200))
    location = db.Column(db.String(100))
    phone = db.Column(db.String(30))
    # pending | verified | rejected
    verification_status = db.Column(db.String(20), default="pending", nullable=False)

    jobs = db.relationship("Job", backref="employer", lazy="dynamic", cascade="all, delete-orphan")

    @property
    def is_verified(self):
        return self.verification_status == "verified"


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey("employer_profile.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text)
    category = db.Column(db.String(80), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    employment_type = db.Column(db.String(40), nullable=False)
    experience_level = db.Column(db.String(50))
    skills = db.Column(db.Text)                   # comma separated
    deadline = db.Column(db.Date)
    # active | closed | removed
    status = db.Column(db.String(20), default="active", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    applications = db.relationship("Application", backref="job", lazy="dynamic",
                                   cascade="all, delete-orphan")
    reports = db.relationship("Report", backref="job", lazy="dynamic",
                              cascade="all, delete-orphan")


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    seeker_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    cover_letter = db.Column(db.Text)
    cv_filename = db.Column(db.String(255))       # CV used for this application
    status = db.Column(db.String(30), default="Submitted", nullable=False)
    employer_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    seeker = db.relationship("User", backref="applications")
    __table_args__ = (db.UniqueConstraint("job_id", "seeker_id", name="one_application_per_job"),)


class SavedJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("seeker_profile.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    job = db.relationship("Job")


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.String(300), nullable=False)
    link = db.Column(db.String(200))
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)


class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    reporter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    reason = db.Column(db.String(300), nullable=False)
    resolved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
