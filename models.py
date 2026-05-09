from app import db
from datetime import datetime
from slugify import slugify


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)

    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.String(300))
    featured_image = db.Column(db.String(500))

    views = db.Column(db.Integer, default=0)
    published = db.Column(db.Boolean, default=False)

    # FOREIGN KEY TO CATEGORY
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    comments = db.relationship(
        'Comment',
        backref='post',
        lazy=True,
        cascade='all, delete-orphan'
    )

    def __init__(self, *args, **kwargs):
        super(Post, self).__init__(*args, **kwargs)

        if not self.slug and self.title:
            self.slug = slugify(self.title)

    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()

    def increment_views(self):
        self.views += 1
        db.session.commit()

    def __repr__(self):
        return f'<Post {self.title}>'


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    author = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))

    content = db.Column(db.Text, nullable=False)

    is_approved = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    post_id = db.Column(
        db.Integer,
        db.ForeignKey('post.id'),
        nullable=False
    )

    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()

    def __repr__(self):
        return f'<Comment by {self.author}>'


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False, unique=True)

    slug = db.Column(db.String(100), nullable=False, unique=True)

    description = db.Column(db.String(300))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # RELATIONSHIP TO POSTS
    posts = db.relationship(
        'Post',
        backref='category',
        lazy=True
    )

    def __init__(self, *args, **kwargs):
        super(Category, self).__init__(*args, **kwargs)

        if not self.slug and self.name:
            self.slug = slugify(self.name)

    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()

    def __repr__(self):
        return f'<Category {self.name}>'
    
# Add this to your models.py

class GuideCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    icon = db.Column(db.String(50), default='book')  # FontAwesome icon
    order = db.Column(db.Integer, default=0)
    
    def __init__(self, *args, **kwargs):
        super(GuideCategory, self).__init__(*args, **kwargs)
        if not self.slug and self.name:
            self.slug = slugify(self.name)

class GuideArticle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), nullable=False, unique=True)
    content = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('guide_category.id'))
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = db.relationship('GuideCategory', backref='articles')
    # Add this to your models.py

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    event_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime)
    location = db.Column(db.String(200))
    event_type = db.Column(db.String(50))  # academic, social, sports, religious
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def save(self):
        db.session.add(self)
        db.session.commit()
    
    def delete(self):
        db.session.delete(self)
        db.session.commit()


class PushSubscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    endpoint = db.Column(db.String(500), nullable=False, unique=True)
    p256dh = db.Column(db.String(200), nullable=False)
    auth = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_agent = db.Column(db.String(300))
    
    def save(self):
        db.session.add(self)
        db.session.commit()
    
    def delete(self):
        db.session.delete(self)
        db.session.commit()
        