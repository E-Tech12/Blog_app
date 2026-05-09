from datetime import datetime

from flask import Blueprint, jsonify, render_template, request, abort, redirect, url_for, flash
from app.models import Event, Event, Post, Comment, Category
from app import db

from app.models import Post, Comment, Category, PushSubscription
from pywebpush import webpush, WebPushException
import json


bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 9
    
    posts = Post.query.filter_by(published=True)\
        .order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    popular_posts = Post.query.filter_by(published=True)\
        .order_by(Post.views.desc())\
        .limit(5)\
        .all()
    
    categories = Category.query.all()
    
    return render_template('index.html', 
                         posts=posts.items, 
                         pagination=posts,
                         popular_posts=popular_posts,
                         categories=categories)

@bp.route('/categories')
def categories():
    all_categories = Category.query.all()
    
    # Get post count for each category
    for cat in all_categories:
        cat.post_count = Post.query.filter_by(category_id=cat.id, published=True).count()
    
    return render_template('categories.html', categories=all_categories)

@bp.route('/category/<slug>')
def category_posts(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()
    
    page = request.args.get('page', 1, type=int)
    per_page = 9
    
    posts = Post.query.filter_by(category_id=category.id, published=True)\
        .order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('category_posts.html', category=category, posts=posts, pagination=posts)

@bp.route('/about')
def about():
    return render_template('about.html')

@bp.route('/post/<slug>', methods=['GET', 'POST'])
def view_post(slug):
    post = Post.query.filter_by(slug=slug, published=True).first_or_404()
    post.increment_views()
    
    # Handle comment submission
    if request.method == 'POST':
        author = request.form.get('author')
        email = request.form.get('email')
        content = request.form.get('content')
        
        if not author or not content:
            flash('Please fill in all required fields', 'error')
        else:
            comment = Comment(
                author=author,
                email=email,
                content=content,
                post_id=post.id,
                is_approved=False  # Comments require admin approval
            )
            comment.save()
            flash('Your comment has been submitted and will appear after approval!', 'success')
        
        return redirect(url_for('main.view_post', slug=post.slug))
    
    # Get approved comments only
    comments = Comment.query.filter_by(post_id=post.id, is_approved=True).order_by(Comment.created_at.desc()).all()
    
    return render_template('post.html', post=post, comments=comments)

@bp.route('/search')
def search():
    query = request.args.get('q', '').strip()
    
    if not query:
        return render_template('search.html', posts=[], query='')
    
    posts = Post.query.filter(
        Post.published == True,
        (Post.title.contains(query) | Post.content.contains(query))
    ).order_by(Post.created_at.desc()).all()
    
    return render_template('search.html', posts=posts, query=query)

# Add these routes

@bp.route('/freshers-guide')
def freshers_guide():
    return render_template('freshers_guide.html')

@bp.route('/events')
def events():
    events = Event.query.filter(Event.event_date >= datetime.utcnow()).order_by(Event.event_date).all()
    return render_template('events.html', events=events)

# Add this to your routes.py

@bp.route('/api/latest-post')
def latest_post():
    """API endpoint for checking new posts (for auto-notifications)"""
    latest = Post.query.filter_by(published=True).order_by(Post.created_at.desc()).first()
    if latest:
        return jsonify({
            'last_post_time': latest.created_at.timestamp(),
            'title': latest.title,
            'slug': latest.slug
        })
    return jsonify({'last_post_time': 0})


@bp.route('/api/subscribe', methods=['POST'])
def subscribe_push():
    data = request.get_json()

    endpoint = data.get('endpoint')
    keys = data.get('keys', {})

    if not endpoint:
        return jsonify({'error': 'No endpoint'}), 400

    existing = PushSubscription.query.filter_by(endpoint=endpoint).first()

    if not existing:
        sub = PushSubscription(
            endpoint=endpoint,
            p256dh=keys.get('p256dh'),
            auth=keys.get('auth')
        )
        db.session.add(sub)
        db.session.commit()

    return jsonify({'status': 'subscribed'})

@bp.route('/api/unsubscribe', methods=['POST'])
def unsubscribe():
    data = request.get_json()
    subscription = PushSubscription.query.filter_by(endpoint=data.get('endpoint')).first()
    if subscription:
        subscription.delete()
    
    return jsonify({'status': 'success'})
