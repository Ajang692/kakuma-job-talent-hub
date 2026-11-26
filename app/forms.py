from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length

from app.models import User


class RegisterForm(FlaskForm):
    role = SelectField(
        "I want to",
        choices=[("seeker", "Find a job (Job seeker)"),
                 ("employer", "Hire people (Employer / Organisation)")],
        validators=[DataRequired()],
    )
    full_name = StringField("Full name", validators=[DataRequired(), Length(max=120)])
    org_name = StringField("Organisation name (employers only)", validators=[Length(max=150)])
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password (at least 8 characters)",
                             validators=[DataRequired(), Length(min=8, max=128)])
    confirm = PasswordField("Repeat password",
                            validators=[DataRequired(), EqualTo("password", message="Passwords must match.")])
    submit = SubmitField("Create account")

    def validate(self, extra_validators=None):
        ok = super().validate(extra_validators)
        if not ok:
            return False
        if User.query.filter_by(email=self.email.data.strip().lower()).first():
            self.email.errors.append("This email is already registered. Try logging in.")
            return False
        if self.role.data == "employer" and not (self.org_name.data or "").strip():
            self.org_name.errors.append("Organisation name is required for employers.")
            return False
        return True


class LoginForm(FlaskForm):
    email = StringField("Email address", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")
