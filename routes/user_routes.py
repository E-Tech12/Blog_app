from flask import Blueprint,render_template
from flask_login import login_required,current_user
user_bp = Blueprint("user",__name__)
@user_bp.route("/user")
@login_required
def user_dashboard():
    return render_template("user.html", user=current_user)
