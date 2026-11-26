from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.constants import CATEGORIES, LOCATIONS
from app.models import EmployerProfile, Job, User
from app.utils import role_required

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    latest_jobs = (Job.query.filter_by(status="active")
                   .order_by(Job.created_at.desc()).limit(6).all())
    featured_orgs = (EmployerProfile.query.filter_by(verification_status="verified")
                     .limit(6).all())
    stats = {
        "seekers": User.query.filter_by(role="seeker").count(),
        "employers": EmployerProfile.query.filter_by(verification_status="verified").count(),
        "jobs": Job.query.filter_by(status="active").count(),
    }
    return render_template("index.html", jobs=latest_jobs, orgs=featured_orgs,
                           stats=stats, categories=CATEGORIES, locations=LOCATIONS)


@bp.route("/dashboard")
@login_required
def dashboard():
    target = {"seeker": "main.seeker_dashboard",
              "employer": "main.employer_dashboard",
              "admin": "main.admin_dashboard"}[current_user.role]
    return redirect(url_for(target))


# Temporary dashboards. They already enforce roles; real content arrives in later phases.
@bp.route("/seeker")
@role_required("seeker")
def seeker_dashboard():
    return render_template("placeholder.html", title="Job Seeker Dashboard",
                           text="Your profile, recommended jobs and applications will appear here (Phases 3-4).")


@bp.route("/employer")
@role_required("employer")
def employer_dashboard():
    return render_template("placeholder.html", title="Employer Dashboard",
                           text="Posting jobs and managing applicants arrives in Phases 2 and 4.")


@bp.route("/admin")
@role_required("admin")
def admin_dashboard():
    return render_template("placeholder.html", title="Administrator Dashboard",
                           text="Verification, reports and statistics arrive in Phase 5.")
