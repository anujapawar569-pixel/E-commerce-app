from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

# Blueprint
auth_bp = Blueprint('auth', __name__, template_folder='../../templates/auth')

# Dummy users dictionary (use hashed passwords)
users = {
    "user@example.com": generate_password_hash("user123"),
    "seller@example.com": generate_password_hash("seller123"),
    "admin@example.com": generate_password_hash("admin123")
}

# -----------------------------
# Login
# -----------------------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users and check_password_hash(users[email], password):
            session['email'] = email
            # Assign role
            if email == "admin@example.com":
                session['role'] = 'admin'
                flash('Admin login successful!', 'success')
                return redirect(url_for('admin.admin_main_dashboard'))
            elif email == "seller@example.com":
                session['role'] = 'seller'
                flash('Seller login successful!', 'success')
                return redirect(url_for('seller.dashboard'))
            else:
                session['role'] = 'customer'
                flash('User login successful!', 'success')
                return redirect(url_for('customers.dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('auth.login'))

    return render_template('login.html')


# -----------------------------
# Registration
# -----------------------------
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users:
            flash("User already exists!", "danger")
            return redirect(url_for('auth.register'))

        users[email] = generate_password_hash(password)
        flash("Registered successfully! Please login.", "success")
        return redirect(url_for('auth.login'))

    return render_template('registration.html')


# -----------------------------
# Logout
# -----------------------------
@auth_bp.route('/logout')
def logout():
    session.pop('email', None)
    session.pop('role', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
