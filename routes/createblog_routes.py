from flask import Blueprint,request,render_template,current_app,redirect,url_for
from flask_login import login_required,current_user
import os
from models import db,Post
from werkzeug.utils import secure_filename
from datetime import datetime
blog_bp = Blueprint("Blog",__name__)

# CREATE BLOG
@blog_bp.route("/create_blog", methods=["GET", "POST"])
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
        return redirect(url_for("Blog.homee"))

    return render_template("create_blog.html")

