from flask import Blueprint,redirect,request,render_template,url_for,flash,current_app
from flask_login import login_manager,login_user,logout_user,current_user,login_required
from werkzeug.security import check_password_hash,generate_password_hash
auth_bp = Blueprint("auth",__name__)
from models import User,db,Post

@auth_bp.route("/login",method=["POST","GET"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        if role == "admin":
            if email == "admin@gmail.com" and password == "Admin":
                return redirect(url_for("admin_dashboard"))
            flash("Invalid admin credentials.")
            return redirect(url_for("login"))

        if role == "user":
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                login_user(user)
                return redirect(url_for("user_dashboard"))
            flash("Invalid user credentials.")
            return redirect(url_for("login"))

    return render_template("login.html")


# SIGNUP
@auth_bp.route("/signup",method=["POST","GET"])
def signup():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if User.query.filter_by(email=email).first():
            flash("User already exists,login!")
            return redirect(url_for("login"))
        else:
            hashed_password = generate_password_hash(password)
            new_user = User(email=email, password=hashed_password)
            db.session.add(new_user)
            db.session.commit()

            flash("Account created successfully! Please log in.")
        return redirect(url_for("auth.ogin"))

    return render_template("signup.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.")
    return redirect(url_for("auth.login"))
