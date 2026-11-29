import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import pymysql
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# --- File Upload Configuration ---
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    return pymysql.connect(
        host='localhost',
        port=3307,
        user='root',
        password='Janaalaa2005',
        database='library_db',
        cursorclass=pymysql.cursors.DictCursor
    )

# --- AUTHENTICATION ROUTES ---

@app.route('/')
def home():
    if 'loggedin' in session:
        return redirect(url_for('library'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            flash('⚠️ Validation Error: All fields are required for login!', 'danger')
            return render_template('login.html')

        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('SELECT * FROM users WHERE username = %s AND password = %s', (username, password))
            account = cursor.fetchone()
        conn.close()

        if account:
            session['loggedin'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            flash('✨ Welcome back, ' + username + '!', 'success')
            return redirect(url_for('library'))
        else:
            flash('❌ Incorrect username or password! Please try again.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not email or not password:
            flash('⚠️ Validation Error: All fields are required for registration!', 'danger')
            return render_template('register.html')

        if len(password) < 4:
            flash('⚠️ Validation Error: Password must be at least 4 characters long!', 'danger')
            return render_template('register.html')

        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
            account = cursor.fetchone()
            if account:
                flash('⚠️ Validation Error: Username already exists! Choose another.', 'warning')
            else:
                cursor.execute('INSERT INTO users (username, email, password) VALUES (%s, %s, %s)', (username, email, password))
                conn.commit()
                flash('🎉 Successfully registered! Please log in.', 'success')
                conn.close()
                return redirect(url_for('login'))
        conn.close()

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('👋 You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

# --- DASHBOARD & CRUD ROUTES WITH FILESYSTEM SYNCHRONIZATION ---

@app.route('/library')
def library():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM author')
        authors = cursor.fetchall()
        for author in authors:
            if author['image']:
                full_path = os.path.join(app.config['UPLOAD_FOLDER'], author['image'])
                if not os.path.exists(full_path):
                    author['image'] = None

        cursor.execute('''
            SELECT book.*, author.name AS author_name 
            FROM book 
            LEFT JOIN author ON book.author_id = author.author_id
        ''')
        books = cursor.fetchall()
        for book in books:
            if book['image']:
                full_path = os.path.join(app.config['UPLOAD_FOLDER'], book['image'])
                if not os.path.exists(full_path):
                    book['image'] = None
                    
    conn.close()

    return render_template('library.html', authors=authors, books=books)

@app.route('/author/add', methods=['GET', 'POST'])
def add_author():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        author_id_str = request.form.get('author_id', '').strip()
        name = request.form.get('name', '').strip()
        country = request.form.get('country', '').strip()

        if not name:
            flash('⚠️ Validation Error: Author name cannot be empty!', 'danger')
            return render_template('add_author_2.html')

        if any(char.isdigit() for char in name):
            flash('❌ Validation Error: Author name cannot contain numbers!', 'danger')
            return render_template('add_author_2.html')

        author_id = None
        if author_id_str:
            try:
                author_id = int(author_id_str)
                if author_id < 0:
                    flash('❌ Validation Error: Author ID cannot be a negative number!', 'danger')
                    return render_template('add_author_2.html')
            except ValueError:
                flash('❌ Validation Error: Author ID must be a valid integer!', 'danger')
                return render_template('add_author_2.html')

        conn = get_db_connection()
        with conn.cursor() as cursor:
            if author_id is not None:
                cursor.execute('SELECT * FROM author WHERE author_id = %s', (author_id,))
                if cursor.fetchone():
                    flash('❌ Validation Error: Author ID already exists in database!', 'danger')
                    conn.close()
                    return render_template('add_author_2.html')

            image_filename = None
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    image_filename = filename

            if author_id is not None:
                cursor.execute(
                    'INSERT INTO author (author_id, name, country, image) VALUES (%s, %s, %s, %s)',
                    (author_id, name, country, image_filename)
                )
            else:
                cursor.execute(
                    'INSERT INTO author (name, country, image) VALUES (%s, %s, %s)',
                    (name, country, image_filename)
                )
            conn.commit()
        conn.close()
        flash('✨ Author added successfully!', 'success')
        return redirect(url_for('library'))

    return render_template('add_author_2.html')

@app.route('/author/edit/<int:id>', methods=['GET', 'POST'])
def edit_author(id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        country = request.form.get('country', '').strip()

        if not name:
            flash('⚠️ Validation Error: Author name cannot be empty!', 'danger')
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM author WHERE author_id = %s', (id,))
                author = cursor.fetchone()
            conn.close()
            return render_template('edit_author_2.html', author=author)

        if any(char.isdigit() for char in name):
            flash('❌ Validation Error: Author name cannot contain numbers!', 'danger')
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM author WHERE author_id = %s', (id,))
                author = cursor.fetchone()
            conn.close()
            return render_template('edit_author_2.html', author=author)

        with conn.cursor() as cursor:
            cursor.execute('SELECT image FROM author WHERE author_id = %s', (id,))
            existing = cursor.fetchone()
            image_filename = existing['image'] if existing else None

            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    image_filename = filename

            cursor.execute(
                'UPDATE author SET name = %s, country = %s, image = %s WHERE author_id = %s',
                (name, country, image_filename, id)
            )
            conn.commit()
        conn.close()
        flash('✨ Author updated successfully!', 'success')
        return redirect(url_for('library'))

    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM author WHERE author_id = %s', (id,))
        author = cursor.fetchone()
    conn.close()

    return render_template('edit_author_2.html', author=author)

@app.route('/author/delete/<int:id>')
def delete_author(id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT image FROM author WHERE author_id = %s', (id,))
        author = cursor.fetchone()
        if author and author['image']:
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], author['image'])
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                except Exception as e:
                    print(f"Error removing file: {e}")

        cursor.execute('DELETE FROM author WHERE author_id = %s', (id,))
        conn.commit()
    conn.close()
    flash('🗑️ Author and associated image deleted successfully.', 'info')
    return redirect(url_for('library'))

@app.route('/book/add', methods=['GET', 'POST'])
def add_book():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM author')
        authors = cursor.fetchall()
        cursor.execute('SELECT * FROM publisher')
        publishers = cursor.fetchall()
        cursor.execute('SELECT * FROM category')
        categories = cursor.fetchall()

    if request.method == 'POST':
        book_id_str = request.form.get('book_id', '').strip()
        title = request.form.get('title', '').strip()
        author_id = request.form.get('author_id')
        publisher_id = request.form.get('publisher_id') or None
        category_id = request.form.get('category_id') or None
        publish_year_str = request.form.get('publish_year', '').strip()
        price_str = request.form.get('price', '').strip()

        if not title:
            flash('⚠️ Validation Error: Book title cannot be empty!', 'danger')
            conn.close()
            return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)

        book_id = None
        if book_id_str:
            try:
                book_id = int(book_id_str)
                if book_id < 0:
                    flash('❌ Validation Error: Book ID cannot be negative!', 'danger')
                    conn.close()
                    return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)
            except ValueError:
                flash('❌ Validation Error: Book ID must be an integer!', 'danger')
                conn.close()
                return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)

        price = 0.0
        if price_str:
            try:
                price = float(price_str)
                if price < 0:
                    flash('❌ Validation Error: Book price cannot be a negative number!', 'danger')
                    conn.close()
                    return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)
            except ValueError:
                flash('❌ Validation Error: Price must be a valid number!', 'danger')
                conn.close()
                return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)
        else:
            flash('❌ Validation Error: Book price is required!', 'danger')
            conn.close()
            return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)

        publish_year = None
        if publish_year_str:
            try:
                publish_year = int(publish_year_str)
                if publish_year < 1000 or publish_year > 2030:
                    flash('❌ Validation Error: Please enter a valid publication year!', 'danger')
                    conn.close()
                    return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)
            except ValueError:
                flash('❌ Validation Error: Publication year must be an integer!', 'danger')
                conn.close()
                return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)

        with conn.cursor() as cursor:
            if book_id is not None:
                cursor.execute('SELECT * FROM book WHERE book_id = %s', (book_id,))
                if cursor.fetchone():
                    flash('❌ Validation Error: Book ID already exists!', 'danger')
                    conn.close()
                    return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)

            image_filename = None
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    image_filename = filename

            if book_id is not None:
                cursor.execute(
                    'INSERT INTO book (book_id, title, author_id, publisher_id, category_id, publish_year, price, image) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)',
                    (book_id, title, author_id, publisher_id, category_id, publish_year, price, image_filename)
                )
            else:
                cursor.execute(
                    'INSERT INTO book (title, author_id, publisher_id, category_id, publish_year, price, image) VALUES (%s, %s, %s, %s, %s, %s, %s)',
                    (title, author_id, publisher_id, category_id, publish_year, price, image_filename)
                )
            conn.commit()
        conn.close()
        flash('✨ Book added successfully!', 'success')
        return redirect(url_for('library'))

    conn.close()
    return render_template('add_book.html', authors=authors, publishers=publishers, categories=categories)

@app.route('/book/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM book WHERE book_id = %s', (id,))
        book = cursor.fetchone()
        cursor.execute('SELECT * FROM author')
        authors = cursor.fetchall()
        cursor.execute('SELECT * FROM publisher')
        publishers = cursor.fetchall()
        cursor.execute('SELECT * FROM category')
        categories = cursor.fetchall()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author_id = request.form.get('author_id')
        publisher_id = request.form.get('publisher_id') or None
        category_id = request.form.get('category_id') or None
        publish_year_str = request.form.get('publish_year', '').strip()
        price_str = request.form.get('price', '').strip()

        book['title'] = title
        book['price'] = price_str
        book['publish_year'] = publish_year_str
        book['author_id'] = author_id
        book['publisher_id'] = publisher_id
        book['category_id'] = category_id

        if not title:
            flash('⚠️ Validation Error: Book title cannot be empty!', 'danger')
            conn.close()
            return render_template('edit_book.html', book=book, authors=authors, publishers=publishers, categories=categories)

        price = 0.0
        if price_str:
            try:
                price = float(price_str)
                if price < 0:
                    flash('❌ Validation Error: Price cannot be negative!', 'danger')
                    conn.close()
                    return render_template('edit_book.html', book=book, authors=authors, publishers=publishers, categories=categories)
            except ValueError:
                flash('❌ Validation Error: Invalid price format!', 'danger')
                conn.close()
                return render_template('edit_book.html', book=book, authors=authors, publishers=publishers, categories=categories)

        publish_year = None
        if publish_year_str:
            try:
                publish_year = int(publish_year_str)
                if publish_year < 1000 or publish_year > 2030:
                    flash('❌ Validation Error: Please enter a valid publication year!', 'danger')
                    conn.close()
                    return render_template('edit_book.html', book=book, authors=authors, publishers=publishers, categories=categories)
            except ValueError:
                flash('❌ Validation Error: Publication year must be an integer!', 'danger')
                conn.close()
                return render_template('edit_book.html', book=book, authors=authors, publishers=publishers, categories=categories)

        with conn.cursor() as cursor:
            cursor.execute('SELECT image FROM book WHERE book_id = %s', (id,))
            existing = cursor.fetchone()
            image_filename = existing['image'] if existing else None

            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    image_filename = filename

            cursor.execute(
                'UPDATE book SET title = %s, author_id = %s, publisher_id = %s, category_id = %s, publish_year = %s, price = %s, image = %s WHERE book_id = %s',
                (title, author_id, publisher_id, category_id, publish_year, price, image_filename, id)
            )
            conn.commit()
        conn.close()
        flash('✨ Book updated successfully!', 'success')
        return redirect(url_for('library'))

    conn.close()
    return render_template('edit_book.html', book=book, authors=authors, publishers=publishers, categories=categories)

@app.route('/book/delete/<int:id>')
def delete_book(id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT image FROM book WHERE book_id = %s', (id,))
        book = cursor.fetchone()
        if book and book['image']:
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], book['image'])
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                except Exception as e:
                    print(f"Error removing file: {e}")

        cursor.execute('DELETE FROM book WHERE book_id = %s', (id,))
        conn.commit()
    conn.close()
    flash('🗑️ Book and associated cover deleted successfully.', 'info')
    return redirect(url_for('library'))

# --- LAB 4 SEARCH & ANALYTICS ROUTES WITH VALIDATIONS ---

@app.route('/search_books', methods=['GET', 'POST'])
def search_books():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM category')
        categories = cursor.fetchall()

        books = []
        validation_failed = False
        if request.method == 'POST':
            keyword = request.form.get('keyword', '').strip()
            min_price_str = request.form.get('min_price', '').strip()
            max_price_str = request.form.get('max_price', '').strip()
            category_id = request.form.get('category_id', '').strip()

            min_price = None
            max_price = None

            if min_price_str:
                try:
                    min_price = float(min_price_str)
                    if min_price < 0:
                        flash('❌ Validation Error: Minimum price cannot be negative!', 'danger')
                        validation_failed = True
                except ValueError:
                    flash('❌ Validation Error: Minimum price must be a valid number!', 'danger')
                    validation_failed = True

            if max_price_str:
                try:
                    max_price = float(max_price_str)
                    if max_price < 0:
                        flash('❌ Validation Error: Maximum price cannot be negative!', 'danger')
                        validation_failed = True
                except ValueError:
                    flash('❌ Validation Error: Maximum price must be a valid number!', 'danger')
                    validation_failed = True

            if not validation_failed:
                query = '''
                    SELECT b.*, a.name AS author_name, c.name AS category_name
                    FROM book b
                    LEFT JOIN author a ON b.author_id = a.author_id
                    LEFT JOIN category c ON b.category_id = c.category_id
                    WHERE 1=1
                '''
                params = []

                if keyword:
                    query += ' AND b.title LIKE %s'
                    params.append(f'%{keyword}%')

                if min_price is not None:
                    query += ' AND b.price >= %s'
                    params.append(min_price)

                if max_price is not None:
                    query += ' AND b.price <= %s'
                    params.append(max_price)

                if category_id:
                    query += ' AND b.category_id = %s'
                    params.append(int(category_id))

                query += ' ORDER BY b.price ASC'
                cursor.execute(query, params)
                books = cursor.fetchall()
                
    conn.close()
    return render_template('search_books.html', categories=categories, books=books, validation_failed=validation_failed)

@app.route('/catalogue')
def catalogue():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT b.book_id, b.title, b.price, b.publish_year,
                   a.name AS author_name,
                   p.name AS publisher_name,
                   c.name AS category_name
            FROM book b
            JOIN author a ON b.author_id = a.author_id
            JOIN publisher p ON b.publisher_id = p.publisher_id
            JOIN category c ON b.category_id = c.category_id
            ORDER BY b.book_id ASC
        ''')
        books = cursor.fetchall()
    conn.close()
    return render_template('catalogue.html', books=books)

@app.route('/reports')
def reports():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT c.name AS category_name, COUNT(b.book_id) AS book_count, ROUND(AVG(b.price), 2) AS avg_price
            FROM category c
            LEFT JOIN book b ON c.category_id = b.category_id
            GROUP BY c.category_id, c.name
        ''')
        category_stats = cursor.fetchall()

        cursor.execute('''
            SELECT a.name AS author_name, COUNT(b.book_id) AS book_count
            FROM author a
            JOIN book b ON a.author_id = b.author_id
            GROUP BY a.author_id, a.name
            HAVING COUNT(b.book_id) >= 2
        ''')
        prolific_authors = cursor.fetchall()

        cursor.execute('SELECT SUM(price) AS total_price, MIN(price) AS min_price, MAX(price) AS max_price FROM book')
        library_totals = cursor.fetchone()
    conn.close()
    return render_template('reports.html', category_stats=category_stats, prolific_authors=prolific_authors, library_totals=library_totals)

@app.route('/loans_report')
def loans_report():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT l.loan_id, b.title AS book_title, m.name AS member_name, l.loan_date
            FROM loan l
            JOIN book b ON l.book_id = b.book_id
            JOIN member m ON l.member_id = m.member_id
            WHERE l.return_date IS NULL
        ''')
        active_loans = cursor.fetchall()

        cursor.execute('''
            SELECT m.member_id, m.name, m.email, m.join_date
            FROM member m
            LEFT JOIN loan l ON m.member_id = l.member_id
            WHERE l.loan_id IS NULL
        ''')
        inactive_members = cursor.fetchall()

        cursor.execute('''
            SELECT b.book_id, b.title, b.price, b.publish_year
            FROM book b
            LEFT JOIN loan l ON b.book_id = l.book_id
            WHERE l.loan_id IS NULL
        ''')
        unborrowed_books = cursor.fetchall()
    conn.close()
    return render_template('loans_report.html', active_loans=active_loans, inactive_members=inactive_members, unborrowed_books=unborrowed_books)

@app.route('/top_borrowed')
def top_borrowed():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT b.title, COUNT(l.loan_id) AS loan_count
            FROM book b
            JOIN loan l ON b.book_id = l.book_id
            GROUP BY b.book_id, b.title
            ORDER BY loan_count DESC
            LIMIT 3
        ''')
        top_books = cursor.fetchall()

        cursor.execute('''
            SELECT m.name, COUNT(l.loan_id) AS loan_count
            FROM member m
            JOIN loan l ON m.member_id = l.member_id
            GROUP BY m.member_id, m.name
            ORDER BY loan_count DESC
            LIMIT 1
        ''')
        top_member = cursor.fetchone()
    conn.close()
    return render_template('top_borrowed.html', top_books=top_books, top_member=top_member)

@app.route('/f2_1_above_average')
def f2_1_above_average():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT title,
                   price,
                   (SELECT AVG(price) FROM book) AS avg_library_price
            FROM book_details
            WHERE price > (SELECT AVG(price) FROM book)
            ORDER BY price DESC
        ''')
        books = cursor.fetchall()
    conn.close()
    return render_template('f2_1_above_average.html', books=books)

@app.route('/f2_2_never_borrowed')
def f2_2_never_borrowed():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT b.book_id, b.title, b.price, b.publish_year
            FROM book b
            WHERE NOT EXISTS (
                SELECT 1 FROM loan l WHERE l.book_id = b.book_id
            )
        ''')
        books = cursor.fetchall()

        cursor.execute('''
            SELECT m.member_id, m.name, m.email, m.join_date
            FROM member m
            WHERE NOT EXISTS (
                SELECT 1 FROM loan l WHERE l.member_id = m.member_id
            )
        ''')
        members = cursor.fetchall()
    conn.close()
    return render_template('f2_2_never_borrowed.html', books=books, members=members)

@app.route('/f2_3_best_category')
def f2_3_best_category():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT bd.category_name, bd.title, bd.price
            FROM book_details bd
            WHERE bd.price = (
                SELECT MAX(bd2.price)
                FROM book_details bd2
                WHERE bd2.category_id = bd.category_id
            )
        ''')
        top_books = cursor.fetchall()

        cursor.execute('''
            SELECT bd.category_name, bd.title, bd.price
            FROM book_details bd
            WHERE bd.price > (
                SELECT AVG(bd2.price)
                FROM book_details bd2
                WHERE bd2.category_id = bd.category_id
            )
        ''')
        above_cat_avg = cursor.fetchall()
    conn.close()
    return render_template('f2_3_best_category.html', top_books=top_books, above_cat_avg=above_cat_avg)

@app.route('/f2_4_active_members')
def f2_4_active_members():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT AVG(total_loans) AS avg_loans_per_member
            FROM (
                SELECT COUNT(l.loan_id) AS total_loans
                FROM member m2
                LEFT JOIN loan l ON m2.member_id = l.member_id
                GROUP BY m2.member_id
            ) member_totals
        ''')
        avg_row = cursor.fetchone()
        avg_loans = avg_row['avg_loans_per_member'] if avg_row else 0

        cursor.execute('''
            SELECT m.member_id, m.name, COALESCE(lc.loan_count, 0) AS loan_count
            FROM member m
            LEFT JOIN (
                SELECT member_id, COUNT(*) AS loan_count
                FROM loan
                GROUP BY member_id
            ) lc ON m.member_id = lc.member_id
            WHERE COALESCE(lc.loan_count, 0) > (
                SELECT AVG(total_loans)
                FROM (
                    SELECT COUNT(l.loan_id) AS total_loans
                    FROM member m2
                    LEFT JOIN loan l ON m2.member_id = l.member_id
                    GROUP BY m2.member_id
                ) member_totals
            )
        ''')
        above_avg_members = cursor.fetchall()

        cursor.execute('''
            SELECT a.author_id, a.name, a.country
            FROM author a
            WHERE EXISTS (
                SELECT 1
                FROM book b
                JOIN loan l ON b.book_id = l.book_id
                WHERE b.author_id = a.author_id
            )
        ''')
        active_authors = cursor.fetchall()
    conn.close()
    return render_template(
        'f2_4_active_members.html',
        avg_loans=avg_loans,
        above_avg_members=above_avg_members,
        active_authors=active_authors
    )

@app.route('/f2_5_reviews')
def f2_5_reviews():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT b.book_id,
                   b.title,
                   COUNT(r.review_id) AS review_count,
                   COALESCE(ROUND(AVG(r.rating), 2), 0) AS avg_rating,
                   CASE
                       WHEN COUNT(r.review_id) = 0 THEN 'No review'
                       WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
                       WHEN AVG(r.rating) >= 3.5 THEN 'Good'
                       ELSE 'Fair'
                   END AS rating_label
            FROM book b
            LEFT JOIN review r ON b.book_id = r.book_id
            GROUP BY b.book_id, b.title
        ''')
        book_reviews = cursor.fetchall()

        cursor.execute('''
            SELECT b.book_id,
                   b.title,
                   ROUND(AVG(r.rating), 2) AS avg_rating
            FROM book b
            JOIN review r ON b.book_id = r.book_id
            GROUP BY b.book_id, b.title
            HAVING AVG(r.rating) > (SELECT AVG(rating) FROM review)
        ''')
        above_avg_books = cursor.fetchall()
    conn.close()
    return render_template('f2_5_reviews.html', book_reviews=book_reviews, above_avg_books=above_avg_books)

@app.route('/f2_6_countries_people')
def f2_6_countries_people():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT country FROM author WHERE country IS NOT NULL
            UNION
            SELECT country FROM publisher WHERE country IS NOT NULL
        ''')
        all_countries = cursor.fetchall()

        cursor.execute('''
            SELECT DISTINCT country FROM author WHERE country IS NOT NULL
            INTERSECT
            SELECT DISTINCT country FROM publisher WHERE country IS NOT NULL
        ''')
        shared_countries = cursor.fetchall()

        cursor.execute('''
            SELECT DISTINCT country FROM author WHERE country IS NOT NULL
            EXCEPT
            SELECT DISTINCT country FROM publisher WHERE country IS NOT NULL
        ''')
        author_only_countries = cursor.fetchall()

        cursor.execute('''
            SELECT name, 'Author' AS type FROM author
            UNION ALL
            SELECT name, 'Member' AS type FROM member
            ORDER BY name ASC
        ''')
        people = cursor.fetchall()
    conn.close()
    return render_template(
        'f2_6_countries_people.html',
        all_countries=all_countries,
        shared_countries=shared_countries,
        author_only_countries=author_only_countries,
        people=people
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)