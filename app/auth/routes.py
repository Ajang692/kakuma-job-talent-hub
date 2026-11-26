from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app import db
from app.forms import LoginForm, RegisterForm
from app.models import EmployerProfile, Notification, SeekerProfile, User
from app.utils import is_safe_next

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(email=form.email.data.strip().lower(),
                    full_name=form.full_name.data.strip(),
                    role=form.role.data)   # only "seeker" or "employer" allowed by the form
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()  # gives user.id

        if user.role == "employer":
            db.session.add(EmployerProfile(user_id=user.id, org_name=form.org_name.data.strip()))
            msg = "Welcome! Your organisation is awaiting verification by our team."
        else:
            db.session.add(SeekerProfile(user_id=user.id))
            msg = "Welcome! Complete your profile to get better job matches."
        db.session.add(Notification(user_id=user.id, message=msg))
        db.session.commit()

        login_user(user)
        flash("Your account has been created.", "success")
        return redirect(url_for("main.dashboard"))
    return render_template("auth/register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            if not user.active:
                flash("This account has been suspended. Please contact support.", "error")
                return render_template("auth/login.html", form=form)
            login_user(user)
            nxt = request.args.get("next")
            return redirect(nxt if is_safe_next(nxt) else url_for("main.dashboard"))
        flash("Incorrect email or password.", "error")  # same message for both cases
    return render_template("auth/login.html", form=form)


@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
