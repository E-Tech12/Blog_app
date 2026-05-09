from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, jsonify
from app.models import Post, Comment
from app import db
from slugify import slugify
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from bleach import clean
from flask import jsonify
from flask import current_app

from app.models import PushSubscription

from pywebpush import webpush, WebPushException
import json
from app import app

bp = Blueprint('admin', __name__, url_prefix='/admin-panel')

# Simple admin check
ADMIN_SECRET = 'mysecretadminkey123'

def check_admin():
    secret = request.args.get('secret') or request.form.get('secret') or request.headers.get('X-Admin-Secret')
    if secret != ADMIN_SECRET:
        abort(404)

@bp.route('/', methods=['GET'])  # Make sure this is '/' not ''
def dashboard():
    check_admin()
    posts = Post.query.order_by(Post.created_at.desc()).all()
    comments = Comment.query.order_by(Comment.created_at.desc()).limit(20).all()
    total_posts = len(posts)
    published_posts = len([p for p in posts if p.published])
    total_views = sum(p.views for p in posts)
    pending_comments = Comment.query.filter_by(is_approved=False).count()
    
    return render_template('admin/dashboard.html', 
                         posts=posts,
                         comments=comments,
                         total_posts=total_posts,
                         published_posts=published_posts,
                         total_views=total_views,
                         pending_comments=pending_comments,
                         ADMIN_SECRET=ADMIN_SECRET)

@bp.route('/create', methods=['GET', 'POST'])
def create_post():
    check_admin()

    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        summary = request.form.get('summary')
        published = 'published' in request.form

        content = clean(
            content,
            tags=[
                'p', 'br', 'strong', 'em', 'u',
                'h1', 'h2', 'h3', 'h4',
                'ul', 'ol', 'li',
                'a', 'img',
                'pre', 'code', 'blockquote'
            ],
            attributes={
                'a': ['href', 'title'],
                'img': ['src', 'alt']
            }
        )

        post = Post(
            title=title,
            slug=slugify(title),
            content=content,
            summary=summary,
            published=published
        )

        # Handle image upload
        if 'featured_image' in request.files:
            file = request.files['featured_image']

            if file and file.filename:
                filename = secure_filename(
                    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
                )

                filepath = os.path.join('uploads', filename)
                full_path = os.path.join('app/static', filepath)

                os.makedirs(os.path.dirname(full_path), exist_ok=True)

                file.save(full_path)

                post.featured_image = f'/static/{filepath}'

        post.save()

        # SEND PUSH NOTIFICATIONS
        if published:
               subscriptions = PushSubscription.query.all()
        print(f"Sending notifications to {len(subscriptions)} subscribers")

        for sub in subscriptions:
            try:
                webpush(
                    subscription_info={
                        'endpoint': sub.endpoint,
                        'keys': {
                            'p256dh': sub.p256dh,
                            'auth': sub.auth
                        }
                    },
                    data=json.dumps({
                        'title': f'📝 New Post: {title[:50]}',
                        'body': (
                            f'{summary[:80]}...'
                            if summary
                            else f'Click to read {title[:50]}'
                        ),
                        'url': f'/post/{post.slug}',
                        'icon': '/static/favicon.ico'
                    }),
                    vapid_private_key=current_app.config['VAPID_PRIVATE_KEY'],
                    vapid_claims={
                        'sub': f'mailto:{current_app.config["VAPID_CLAIM_EMAIL"]}'
                    }
                )

                print(f"Notification sent")

            except WebPushException as e:

                if e.response and e.response.status_code == 410:
                    sub.delete()
                    print("Removed expired subscription")

                else:
                    print(f"Failed: {e}")

        flash('Post created successfully!', 'success')

        return redirect(
            url_for('admin.dashboard', secret=ADMIN_SECRET)
        )

    return render_template(
        'admin/create_post.html',
        ADMIN_SECRET=ADMIN_SECRET
    )
@bp.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
        check_admin()
        post = Post.query.get_or_404(post_id)
        
        if request.method == 'POST':
            post.title = request.form.get('title')
            post.content = clean(request.form.get('content'), tags=['p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'a', 'img', 'pre', 'code', 'blockquote'], attributes={'a': ['href', 'title'], 'img': ['src', 'alt']})
            post.summary = request.form.get('summary')
            post.published = 'published' in request.form
            post.slug = slugify(post.title)
            post.updated_at = datetime.utcnow()
            
            # Handle image upload
            if 'featured_image' in request.files:
                file = request.files['featured_image']
                if file and file.filename:
                    filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
                    filepath = os.path.join('uploads', filename)
                    full_path = os.path.join('app/static', filepath)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    file.save(full_path)
                    post.featured_image = f'/static/{filepath}'
            
            db.session.commit()
            flash('Post updated successfully!', 'success')
            return redirect(url_for('admin.dashboard', secret=ADMIN_SECRET))
        
        return render_template('admin/edit_post.html', post=post, ADMIN_SECRET=ADMIN_SECRET)

@bp.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    check_admin()
    post = Post.query.get_or_404(post_id)
    # Also delete all comments on this post
    Comment.query.filter_by(post_id=post_id).delete()
    post.delete()
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('admin.dashboard', secret=ADMIN_SECRET))

@bp.route('/upload-image', methods=['POST'])
def upload_image():
    check_admin()
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    if file:
        filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
        filepath = os.path.join('uploads', filename)
        full_path = os.path.join('app/static', filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        file.save(full_path)
        
        image_url = f'/static/{filepath}'
        return jsonify({'location': image_url})
    
    return jsonify({'error': 'Upload failed'}), 500

# ============ COMMENT MANAGEMENT ============

@bp.route('/delete-comment/<int:comment_id>', methods=['POST'])
def delete_comment(comment_id):
    check_admin()
    comment = Comment.query.get_or_404(comment_id)
    comment.delete()
    flash('Comment deleted successfully!', 'success')
    return redirect(url_for('admin.dashboard', secret=ADMIN_SECRET))

@bp.route('/approve-comment/<int:comment_id>', methods=['POST'])
def approve_comment(comment_id):
    check_admin()
    comment = Comment.query.get_or_404(comment_id)
    comment.is_approved = True
    db.session.commit()   
    flash('Comment approved!', 'success')
    return redirect(url_for('admin.dashboard', secret=ADMIN_SECRET))

