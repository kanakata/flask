from urllib.parse import urlparse

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.Services.AuthService import AuthError, AuthService

auth_bp = Blueprint("auth", __name__)
auth_service = AuthService()


def _safe_next_url(target: str | None) -> str:
    if not target:
        return url_for("index")
    parsed = urlparse(target)
    if parsed.netloc or parsed.scheme:
        return url_for("index")
    return target if target.startswith("/") else url_for("index")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        try:
            user = auth_service.create_user(email=email, password=password)
        except AuthError as exc:
            flash(str(exc), "error")
            return render_template("auth/register.html"), 400

        session["user_id"] = user["id"]
        session["user_email"] = user["email"]
        session["user_role"] = user["role"]
        flash("Account created.", "success")
        return redirect(url_for("index"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    next_url = _safe_next_url(request.args.get("next") or request.form.get("next"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        user = auth_service.login(email=email, password=password)
        if not user:
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html", next_url=next_url), 401

        session["user_id"] = user["id"]
        session["user_email"] = user["email"]
        session["user_role"] = user["role"]
        flash("Signed in.", "success")
        return redirect(next_url)from urllib.parse import urlparse

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.Services.AuthService import AuthError, AuthService

auth_bp = Blueprint("auth", __name__)
auth_service = AuthService()


def _safe_next_url(target: str | None) -> str:
    if not target:
        return url_for("index")
    parsed = urlparse(target)
    if parsed.netloc or parsed.scheme:
        return url_for("index")
    return target if target.startswith("/") else url_for("index")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        try:
            user = auth_service.create_user(email=email, password=password)
        except AuthError as exc:
            flash(str(exc), "error")
            return render_template("auth/register.html"), 400

        session["user_id"] = user["id"]
        session["user_email"] = user["email"]
        session["user_role"] = user["role"]
        flash("Account created.", "success")
        return redirect(url_for("index"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    next_url = _safe_next_url(request.args.get("next") or request.form.get("next"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        user = auth_service.login(email=email, password=password)
        if not user:
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html", next_url=next_url), 401

        session["user_id"] = user["id"]
        session["user_email"] = user["email"]
        session["user_role"] = user["role"]
        flash("Signed in.", "success")
        return redirect(next_url)

    return render_template("auth/login.html", next_url=next_url)


@auth_bp.post("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_email", None)
    session.pop("user_role", None)
    flash("Signed out.", "info")
    return redirect(url_for("index"))

    return render_template("auth/login.html", next_url=next_url)


@auth_bp.post("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_email", None)
    session.pop("user_role", None)
    flash("Signed out.", "info")
    return redirect(url_for("index"))