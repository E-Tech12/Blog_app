from flask import Flask, render_template, redirect, flash, request, url_for, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, login_user, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from datetime import datetime
import os
from models import User

app = Flask(__name__)

#---------------- Login Manager ----------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=True)
