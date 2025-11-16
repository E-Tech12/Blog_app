from flask import Flask, render_template, redirect, flash, request, url_for, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, login_user, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))

if not os.path.exists(os.path.join(basedir, "instance")):
    os.makedirs(os.path.join(basedir, "instance"))

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "instance/site.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "hello"

db = SQLAlchemy(app)

# ---------------- User Model ----------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(1000), nullable=False)

# ---------------- Post Model ----------------
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    category = db.Column(db.String(50), nullable=False)
    tags = db.Column(db.String(200))
    image_file = db.Column(db.String(100))
    status = db.Column(db.String(20), nullable=False, default='draft')
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# ---------------- Login Manager ----------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return render_template("base.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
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
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if User.query.filter_by(email=email).first():
            flash("Email already exists.")
            return redirect(url_for("signup"))

        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully! Please log in.")
        return redirect(url_for("login"))

    return render_template("signup.html")


# CREATE BLOG
@app.route("/create_blog", methods=["GET", "POST"])
@login_required
def create_blog():
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("post")
        date_str = request.form.get("date")

        if date_str:
            try:
                date_posted = datetime.strptime(date_str, "%Y-%m-%d")  # convert string to datetime
            except ValueError:
                date_posted = datetime.utcnow()  # fallback if parsing fails
        else:
            date_posted = datetime.utcnow()  # default to now if no date provided

        category = request.form.get("category")
        tags = request.form.get("tags")
        status = request.form.get("status")

        # Handle Images
        photo = request.files.get("photo")
        image_filename = None

        if photo:
            filename = secure_filename(photo.filename)
            image_filename = filename
            save_path = os.path.join(current_app.root_path, "static/Uploads", filename)
            photo.save(save_path)

        new_post = Post(
            title=title,
            content=content,
            date_posted=date_posted,
            category=category,
            tags=tags,
            image_file=image_filename,
            status=status,
            author_id=current_user.id
        )

        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for("homee"))

    return render_template("create_blog.html")



@app.route("/home")
def homee():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/admin")
def admin_dashboard():
    return render_template("admin.html")


@app.route("/user")
@login_required
def user_dashboard():
    return render_template("user.html", user=current_user)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.")
    return redirect(url_for("login"))

# ---------------- Run App ----------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
