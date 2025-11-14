from flask import Flask, render_template, redirect, flash, request, url_for
from flask_sqlalchemy import SQLAlchemy 
from flask_login import LoginManager, login_required, login_user, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash 

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql://root:Adeoluwa2244@localhost/web"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "hello"

db = SQLAlchemy(app)

# ---------------- User Model ----------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer(), primary_key=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(1000), nullable=False)

# ---------------- Login Manager ----------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"  # Redirect unauthorized users here

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------------- Routes ----------------
@app.route("/")
def home():
    return render_template('base.html')

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        if role == "admin":
            if email == "admin@gmail.com" and password == "Admin":
                return redirect(url_for("admin_dashboard"))
            else:
                flash("Invalid admin credentials.")
                return redirect(url_for("login"))

        elif role == "user":
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password, password):
                login_user(user)  # Log the user in
                return redirect(url_for("user_dashboard"))
            else:
                flash("Invalid user credentials.")
                return redirect(url_for("login"))
    
    return render_template("login.html")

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

@app.route("/create_blog")
def create_blog():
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
