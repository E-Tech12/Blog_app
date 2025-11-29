from flask import Blueprint,render_template
dashboard_bp = Blueprint("dashboard",__name__)
@dashboard_bp.route("/")
def home():
    return render_template("base.html")

@dashboard_bp.route("/home")
def homee():
    return render_template("home.html")
