from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))
    dob = db.Column(db.Date)

    borrowings = db.relationship('Borrowing', back_populates='user', cascade="all, delete-orphan")
    waitlist_entries = db.relationship('Waitlist', back_populates='user', cascade="all, delete-orphan")
    ratings = db.relationship('Rating', back_populates='user', cascade="all, delete-orphan")
    wishlists = db.relationship('Wishlist', back_populates='user', cascade="all, delete-orphan")

    def set_password(self, password):
        """Generate secure password hash (portable PBKDF2)."""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        """Validate password hash safely."""
        return check_password_hash(self.password_hash, password) if self.password_hash else False


class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(200))
    genre = db.Column(db.String(100))
    status = db.Column(db.String(20), default='available')
    release_year = db.Column(db.Integer, nullable=True)  # NEW: for sorting

    borrowings = db.relationship('Borrowing', back_populates='book', cascade="all, delete-orphan")
    waitlist_entries = db.relationship('Waitlist', back_populates='book', cascade="all, delete-orphan")
    ratings = db.relationship('Rating', back_populates='book', cascade="all, delete-orphan")

    def average_rating(self):
        """Calculate average rating for this book"""
        ratings = Rating.query.filter_by(book_id=self.id).all()
        if not ratings:
            return 0.0
        valid_ratings = [r.book_rating for r in ratings if r.book_rating]
        if not valid_ratings:
            return 0.0
        return sum(valid_ratings) / len(valid_ratings)


class Borrowing(db.Model):
    __tablename__ = 'borrowings'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    borrow_date = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    return_date = db.Column(db.DateTime, nullable=True)

    user = db.relationship('User', back_populates='borrowings')
    book = db.relationship('Book', back_populates='borrowings')

    def is_overdue(self):
        """Check if this borrowing is past its due date."""
        return self.due_date and not self.return_date and datetime.utcnow() > self.due_date


class Waitlist(db.Model):
    __tablename__ = 'waitlist'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    position = db.Column(db.Integer)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    book = db.relationship('Book', back_populates='waitlist_entries')
    user = db.relationship('User', back_populates='waitlist_entries')


class Rating(db.Model):
    """NEW: Book ratings and reviews"""
    __tablename__ = 'ratings'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    book_rating = db.Column(db.Integer, nullable=True)  # 1-5 stars
    review = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='ratings')
    book = db.relationship('Book', back_populates='ratings')


class Wishlist(db.Model):
    """NEW: User book requests/wishlist"""
    __tablename__ = 'wishlists'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_title = db.Column(db.String(255), nullable=False)
    author_name = db.Column(db.String(150), nullable=True)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='wishlists')


def borrow_book(book: Book, user: User, days=14):
    """Create borrowing record and mark book as occupied."""
    existing = Borrowing.query.filter_by(book_id=book.id, user_id=user.id, return_date=None).first()
    if existing:
        return None

    book.status = 'occupied'
    new_borrow = Borrowing(
        user_id=user.id,
        book_id=book.id,
        borrow_date=datetime.utcnow(),
        due_date=datetime.utcnow() + timedelta(days=days)
    )
    db.session.add(new_borrow)
    db.session.commit()
    return new_borrow


def auto_return_overdue_books(max_days=21):
    """
    Automatically return books that are overdue beyond max_days.
    Returns the number of books auto-returned.
    """
    overdue_threshold = datetime.utcnow() - timedelta(days=max_days)

    # Find all active borrowings where borrow_date is older than threshold
    overdue_borrowings = Borrowing.query.filter(
        Borrowing.return_date.is_(None),
        Borrowing.borrow_date < overdue_threshold
    ).all()

    count = 0
    for borrowing in overdue_borrowings:
        # Auto-return the book
        borrowing.return_date = datetime.utcnow()
        borrowing.book.status = 'available'
        count += 1

        # Check for waitlist and auto-assign to next user
        next_wait = Waitlist.query.filter_by(book_id=borrowing.book_id).order_by(Waitlist.position).first()
        if next_wait:
            next_user = User.query.get(next_wait.user_id)
            borrow_book(borrowing.book, next_user)
            db.session.delete(next_wait)

    if count > 0:
        db.session.commit()

    return count