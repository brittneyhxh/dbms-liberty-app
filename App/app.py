from flask import Flask, render_template, redirect, url_for, request, flash, session
from models import db, User, Book, Borrowing, Waitlist, borrow_book
from datetime import datetime
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret-key')

# ⚙️ Database connection (adjust if needed)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/Online_Library'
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
@app.route('/')
def index():
    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    return render_template('index.html', user=user)


@app.route('/catalog')
def catalog():
    books = Book.query.order_by(Book.title).all()
    user = None
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
    return render_template('catalog.html', books=books, user=user)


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
        # add user to waitlist
        last_pos = db.session.query(db.func.max(Waitlist.position)).filter_by(book_id=book.id).scalar() or 0
        new_pos = last_pos + 1
        entry = Waitlist(book_id=book.id, user_id=user.id, position=new_pos)
        db.session.add(entry)
        db.session.commit()
        flash(f'Book "{book.title}" is occupied — you joined the waitlist (position {new_pos}).')
        return redirect(url_for('waitlist'))


@app.route('/return/<int:borrowing_id>', methods=['POST'])
@login_required
def return_book(borrowing_id):
    borrowing = Borrowing.query.get_or_404(borrowing_id)
    if borrowing.user_id != session['user_id']:
        flash('You cannot return this book.')
        return redirect(url_for('bookshelf'))

    borrowing.return_date = datetime.utcnow()
    borrowing.book.status = 'available'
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
            flash('Email already registered — please log in.')
            return redirect(url_for('login'))

        new_user = User(name=name, email=email, dob=dob)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Signup successful — you can now log in.')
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
