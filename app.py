from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from urllib.parse import urlparse
from functools import wraps

# setup flask
app = Flask(__name__)
app.secret_key = 'laundry_secret_ta'

# connection to database
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="laundryy"
)
cursor = db.cursor(dictionary=True)

if db.is_connected():
    print("✅ Connection to database successful!")
else:
    print("❌ Connection to database unsuccessful!")

# Decorator untuk memastikan user sudah login
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user' not in session:
            flash("⚠️ Silakan login terlebih dahulu.", "warning")
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return wrapper

# ROUTES

@app.route('/')
def index():
    return redirect(url_for('login_page'))

@app.route('/login', methods=['GET'])
def login_page():
    if 'user' in session:
        return redirect(url_for('customers'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    # Deteksi apakah HTTP atau HTTPS (buat demo Wireshark)
    scheme = urlparse(request.url_root).scheme
    if scheme == 'https':
        print("🔒 Secure connection (HTTPS)")
    else:
        print("⚠️ Insecure Connection (HTTP)")

    # usn n pw check
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()

    if user:
        session['user'] = {
            'id': user['user_id'],
            'username': user['username'],
            'role': user['role']
        }
        flash(f"Login successfull! Welcome, {user['username']}", "success")
        return redirect(url_for('customers'))
    else:
        flash("Invalid login! Username or password invalid.", "danger")
        return redirect(url_for('login_page'))

@app.route('/logout')
def logout():
    session.clear()
    flash("you have logged out.", "info")
    return redirect(url_for('login_page'))

# CRUD CUSTOMERS

@app.route('/customers')
@login_required
def customers():
    cursor.execute("SELECT * FROM customers ORDER BY customer_id DESC")
    customers = cursor.fetchall()
    return render_template('customers.html', customers=customers, user=session['user'])

@app.route('/customers/add', methods=['POST'])
@login_required
def add_customer():
    name = request.form['name']
    address = request.form['address']
    phone = request.form['phone']
    cursor.execute("INSERT INTO customers (name, address, phone_number) VALUES (%s,%s,%s)",
                   (name, address, phone))
    db.commit()
    flash("Customer successfully added!", "success")
    return redirect(url_for('customers'))

@app.route('/customers/edit/<int:id>', methods=['POST'])
@login_required
def edit_customer(id):
    name = request.form['name']
    address = request.form['address']
    phone = request.form['phone']
    cursor.execute("UPDATE customers SET name=%s, address=%s, phone_number=%s WHERE customer_id=%s",
                   (name, address, phone, id))
    db.commit()
    flash("customer data updated.", "info")
    return redirect(url_for('customers'))

@app.route('/customers/delete/<int:id>', methods=['POST'])
@login_required
def delete_customer(id):
    cursor.execute("DELETE FROM customers WHERE customer_id=%s", (id,))
    db.commit()
    flash("Customer data deleted.", "danger")
    return redirect(url_for('customers'))

# RUN APP
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
