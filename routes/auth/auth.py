from flask import Blueprint, render_template, request, redirect, url_for, flash, session

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

# Dummy users list (replace with database/Excel if needed)
users = [
    {"email": "user@example.com", "password": "123", "role": "customer"},
    {"email": "seller@example.com", "password": "123", "role": "seller"},
    {"email": "admin@example.com", "password": "123", "role": "admin"}
]

# ----------------------
# LOGIN ROUTE
# ----------------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session.clear()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        user = next((u for u in users if u['email'] == email and u['password'] == password), None)

        if user:
            session['email'] = user['email']
            session['role'] = user['role']

            if user['role'] == 'customer':
                return redirect(url_for('customers.customer_dashboard'))
            elif user['role'] == 'seller':
                return redirect(url_for('seller.seller_dashboard'))
            elif user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
        else:
            flash("Invalid credentials", "danger")
            return redirect(url_for('auth.login'))

    return render_template('auth/login.html')


# ----------------------
# REGISTER ROUTE
# ----------------------
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        # Check if user already exists
        existing_user = next((u for u in users if u['email'] == email), None)
        if existing_user:
            flash("Email already registered!", "warning")
            return redirect(url_for('auth.register'))

        # Add new user to dummy list (default role = customer)
        users.append({"email": email, "password": password, "role": "customer"})
        flash("✅ Registration successful! Please login.", "success")
        return redirect(url_for('auth.login'))

    return render_template('auth/registration.html')


# ----------------------
# LOGOUT ROUTE
# ----------------------
@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for('auth.login'))
