from flask import Flask, render_template, redirect, url_for, request, flash, session
from models import db, User, Book, Borrowing, Waitlist, Rating, Wishlist, borrow_book, auto_return_overdue_books
from datetime import datetime, timedelta
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret-key')

# Database connection (adjust if needed)
# CREATE USER 'library_app_dev'@'localhost'
# IDENTIFIED WITH mysql_native_password BY '1234';
# GRANT ALL PRIVILEGES ON Online_Library.* TO 'library_app_dev'@'localhost';
# FLUSH PRIVILEGES;
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://library_app_dev:1234@localhost/Online_Library'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def login_required(fn):
    """Require user login to access route."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please sign in first.')
            return redirect(url_for('login'))
        return fn(*args, **kwargs)

    return wrapper


# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------
@app.route('/profile')
@login_required
def profile():
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)


@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        dob = request.form.get('dob') or None

        if not name:
            flash('Name cannot be empty.')
            return redirect(url_for('edit_profile'))

        user.name = name
        user.dob = dob
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('profile'))

    return render_template('edit_profile.html', user=user)


@app.route('/profile/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        current = request.form.get('current_password')
        new_pass = request.form.get('new_password')
        confirm_pass = request.form.get('confirm_password')

        # Check if all fields are filled
        if not current or not new_pass or not confirm_pass:
            flash('All fields are required.')
            return redirect(url_for('change_password'))

        # Verify current password
        if not user.check_password(current):
            flash('Current password is incorrect.')
            return redirect(url_for('change_password'))

        # Check new password confirmation
        if new_pass != confirm_pass:
            flash('New passwords do not match.')
            return redirect(url_for('change_password'))

        # Update password
        user.set_password(new_pass)
        db.session.commit()
        flash('Password changed successfully!')
        return redirect(url_for('profile'))

    return render_template('change_password.html', user=user)


@app.route('/')
def index():
    # Auto-return books that are overdue beyond 21 days
    auto_return_overdue_books(max_days=21)

    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    return render_template('index.html', user=user)


@app.route('/catalog')
def catalog():
    # Auto-return books that are overdue beyond 21 days
    auto_return_overdue_books(max_days=21)

    # Get search and filter parameters
    search = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', 'title')

    # Pagination
    page = request.args.get('page', 1, type=int)
    page_lmt = 10  # limit 10 books per tabular page

    # Start with all books
    query = Book.query

    # Apply search filter
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            db.or_(
                Book.title.like(search_filter),
                Book.author.like(search_filter),
                Book.genre.like(search_filter)
            )
        )

    # Apply sorting
    if sort_by == 'year':
        # Fixed: MySQL-compatible NULL handling
        query = query.order_by(Book.release_year.is_(None), Book.release_year.desc())
    elif sort_by == 'title':
        # sort by title (alphabetical order) by default
        query = query.order_by(Book.title)

        # Sort by rating if requested (done in Python since it's a computed field)
    if sort_by == 'rating':
        books = query.all()
        books = sorted(books, key=lambda b: b.average_rating(), reverse=True)

        # rating pagination must be manual because average_rating is a computed field
        total_books = len(books)
        start = (page - 1) * page_lmt
        end = start + page_lmt
        books = books[start:end]
        pages = (total_books + page_lmt - 1) // page_lmt

    else:
        books = query.all()
        pagination = query.paginate(page=page, per_page=page_lmt, error_out=False)
        books = pagination.items
        pages = pagination.pages
        total_books = pagination.total

    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])

    return render_template(
        'catalog.html',
        books=books,
        user=user,
        search=search,
        sort_by=sort_by,
        page=page,
        pages=pages,
        total_books=total_books)


@app.route('/borrow/<int:book_id>', methods=['POST'])
@login_required
def borrow(book_id):
    book = Book.query.get_or_404(book_id)
    user = User.query.get(session['user_id'])

    if book.status == 'available':
        borrow_book(book, user)
        flash(f'You borrowed "{book.title}".')
        return redirect(url_for('bookshelf'))
    else:
        existing_entry = Waitlist.query.filter_by(
            book_id=book.id,
            user_id=user.id
        ).first()

        if existing_entry:
            flash(f'You are already on the waitlist for "{book.title}" (position {existing_entry.position}).')
            return redirect(url_for('waitlist'))

        # User not on waitlist - add them
        last_pos = db.session.query(db.func.max(Waitlist.position)).filter_by(book_id=book.id).scalar() or 0
        new_pos = last_pos + 1
        entry = Waitlist(book_id=book.id, user_id=user.id, position=new_pos)
        db.session.add(entry)
        db.session.commit()
        flash(f'Book "{book.title}" is occupied – you joined the waitlist (position {new_pos}).')
        return redirect(url_for('waitlist'))


@app.route('/return/<int:borrowing_id>', methods=['GET', 'POST'])
@login_required
def return_book(borrowing_id):
    borrowing = Borrowing.query.get_or_404(borrowing_id)
    if borrowing.user_id != session['user_id']:
        flash('You cannot return this book.')
        return redirect(url_for('bookshelf'))

    # GET: Show rating form
    if request.method == 'GET':
        return render_template('return.html', borrowing=borrowing)

    # POST: Process return and rating
    borrowing.return_date = datetime.utcnow()
    borrowing.book.status = 'available'

    # Save rating if provided
    book_rating = request.form.get('book_rating')
    review = request.form.get('review', '').strip()

    if book_rating or review:
        rating = Rating(
            user_id=session['user_id'],
            book_id=borrowing.book_id,
            book_rating=int(book_rating) if book_rating else None,
            review=review if review else None
        )
        db.session.add(rating)

    db.session.commit()

    # Check for waitlist users
    next_wait = Waitlist.query.filter_by(book_id=borrowing.book_id).order_by(Waitlist.position).first()
    if next_wait:
        next_user = User.query.get(next_wait.user_id)
        borrow_book(borrowing.book, next_user)
        db.session.delete(next_wait)
        db.session.commit()
        flash(f'Book returned and assigned to next user: {next_user.name}')
    else:
        flash('Book returned successfully.')

    return redirect(url_for('bookshelf'))


@app.route('/bookshelf')
@login_required
def bookshelf():
    user = User.query.get(session['user_id'])

    # Check if this user has any overdue books that will be auto-returned
    overdue_threshold = datetime.utcnow() - timedelta(days=21)
    user_overdue = Borrowing.query.filter(
        Borrowing.user_id == user.id,
        Borrowing.return_date.is_(None),
        Borrowing.borrow_date < overdue_threshold
    ).count()

    # Auto-return all overdue books system-wide
    total_returned = auto_return_overdue_books(max_days=21)

    # Notify user if their books were auto-returned
    if user_overdue > 0:
        flash(f'⚠️ {user_overdue} of your books were automatically returned (overdue beyond 21 days).')

    borrowings = Borrowing.query.filter_by(user_id=user.id).filter(Borrowing.return_date.is_(None)).all()
    return render_template('bookshelf.html', borrowings=borrowings, user=user)


@app.route('/history')
@login_required
def history():
    user = User.query.get(session['user_id'])
    borrowings = Borrowing.query.filter_by(user_id=user.id).order_by(Borrowing.borrow_date.desc()).all()
    return render_template('history.html', borrowings=borrowings, user=user)


@app.route('/waitlist')
@login_required
def waitlist():
    user = User.query.get(session['user_id'])
    waitlist_entries = (
        Waitlist.query
        .filter_by(user_id=user.id)
        .join(Book)
        .order_by(Waitlist.joined_at)
        .all()
    )
    return render_template('waitlist.html', waitlist=waitlist_entries, user=user)


# ---------------------------------------------------------------------
# Wishlist Routes
# ---------------------------------------------------------------------
@app.route('/wishlist')
@login_required
def user_wishlist():
    """View user's book requests"""
    user = User.query.get(session['user_id'])

    if user.email == 'admin@gmail.com':
        # Admin sees all pending wishlist requests
        wishes = Wishlist.query.filter_by(status='pending').order_by(Wishlist.created_at.desc()).all()
        return render_template('admin_wishlist.html', wishes=wishes)

    wishes = Wishlist.query.filter_by(user_id=user.id).order_by(Wishlist.created_at.desc()).all()
    return render_template('user_wishlist.html', wishes=wishes, user=user)


@app.route('/wishlist/add', methods=['GET', 'POST'])
@login_required
def add_wishlist():
    """Request a new book"""
    if request.method == 'POST':
        book_title = request.form.get('book_title', '').strip()
        author_name = request.form.get('author_name', '').strip()
        reason = request.form.get('reason', '').strip()

        if not book_title:
            flash('Book title is required.')
            return redirect(url_for('add_wishlist'))

        wish = Wishlist(
            user_id=session['user_id'],
            book_title=book_title,
            author_name=author_name if author_name else None,
            reason=reason if reason else None,
            status='pending'
        )
        db.session.add(wish)
        db.session.commit()

        flash(f'Your request for "{book_title}" has been submitted!')
        return redirect(url_for('user_wishlist'))

    user = User.query.get(session['user_id'])
    return render_template('add_wishlist.html', user=user)


@app.route('/wishlist/delete/<int:wish_id>', methods=['POST'])
@login_required
def delete_wishlist(wish_id):
    """Cancel a pending wish"""
    wish = Wishlist.query.get_or_404(wish_id)

    if wish.status != 'pending':
        flash('Can only cancel pending requests.')
        return redirect(url_for('user_wishlist'))

    db.session.delete(wish)
    db.session.commit()
    flash('Request cancelled.')
    return redirect(url_for('user_wishlist'))


@app.route('/wishlist/approve/<int:wish_id>', methods=['POST'])
@login_required
def approve_wishlist(wish_id):
    user = User.query.get(session['user_id'])
    if user.email != 'admin@gmail.com':
        flash('Access denied.')
        return redirect(url_for('user_wishlist'))

    wish = Wishlist.query.get_or_404(wish_id)

    # Only add a book if it hasn't been added already
    existing = Book.query.filter_by(title=wish.book_title, author=wish.author_name).first()
    if not existing:
        new_book = Book(
            title=wish.book_title,
            author=wish.author_name,
            status='available'
        )
        db.session.add(new_book)

    # Mark wish as approved
    wish.status = 'approved'
    db.session.commit()

    flash(f'Book "{wish.book_title}" added to catalog.')
    return redirect(url_for('user_wishlist'))


# ---------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name').strip()
        email = request.form.get('email').strip().lower()
        password = request.form.get('password')
        dob = request.form.get('dob') or None

        if not name or not email or not password:
            flash('All fields are required.')
            return redirect(url_for('signup'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered – please log in.')
            return redirect(url_for('login'))

        new_user = User(name=name, email=email, dob=dob)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Signup successful – you can now log in.')
        return redirect(url_for('login'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email').strip().lower()
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            flash(f'Welcome back, {user.name}!')
            return redirect(url_for('catalog'))
        flash('Invalid credentials.')
        return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully.')
    return redirect(url_for('index'))


@app.route('/system/auto-return-check')
def manual_auto_return():
    count = auto_return_overdue_books(max_days=21)
    if count > 0:
        flash(f'✅ System check complete: {count} overdue books were automatically returned.')
    else:
        flash('✅ System check complete: No overdue books found.')
    return redirect(request.referrer or url_for('index'))


@app.context_processor
def inject_now():
    from datetime import datetime
    return {'datetime': datetime}


# ---------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)