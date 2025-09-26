from flask import Blueprint, render_template, session, flash, redirect, url_for, request

# -----------------------------
# Admin Blueprint
# -----------------------------
admin_bp = Blueprint(
    'admin',
    __name__,
    url_prefix='/admin'
)

# -----------------------------
# Dummy data (in-memory)
# -----------------------------
users_list = [
    {"user_id": 1, "email": "user@example.com", "role": "customer"},
    {"user_id": 2, "email": "seller@example.com", "role": "seller"},
    {"user_id": 3, "email": "admin@example.com", "role": "admin"}
]

products_list = [
    {
        "product_id": 1,
        "name": "Chair",
        "price": 700,
        "stock": 10,
        "description": "Comfortable wooden chair",
        "seller_email": "seller@example.com"
    },
    {
        "product_id": 2,
        "name": "Table",
        "price": 1200,
        "stock": 5,
        "description": "Dining table",
        "seller_email": "seller@example.com"
    }
]

orders_list = [
    {"order_id": 1, "customer_email": "user@example.com", "product_name": "Chair", "quantity": 2},
    {"order_id": 2, "customer_email": "user@example.com", "product_name": "Table", "quantity": 1}
]

# -----------------------------
# Admin Dashboard
# -----------------------------
@admin_bp.route('/dashboard', endpoint='dashboard')
def dashboard():
    if 'role' in session and session['role'] == 'admin':
        email = session.get('email')
        return render_template(
            'admin/admin_dashboard.html',
            email=email,
            users=users_list,
            products=products_list,
            orders=orders_list
        )
    else:
        flash("Unauthorized! Please login as admin.", "danger")
        return redirect(url_for('auth.login'))

# -----------------------------
# User Management
# -----------------------------
@admin_bp.route('/manage-users')
def manage_users():
    if 'role' in session and session['role'] == 'admin':
        return render_template('admin/manage_users.html', users=users_list)
    else:
        flash("Unauthorized!", "danger")
        return redirect(url_for('auth.login'))

@admin_bp.route('/edit-user/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized!", "danger")
        return redirect(url_for('auth.login'))

    user = next((u for u in users_list if u['user_id'] == user_id), None)
    if not user:
        flash("User not found!", "danger")
        return redirect(url_for('admin.manage_users'))

    if request.method == 'POST':
        user['email'] = request.form.get('email', '').strip()
        user['role'] = request.form.get('role', '').strip()
        flash("User updated successfully!", "success")
        return redirect(url_for('admin.manage_users'))

    return render_template('admin/edit_user.html', user=user)

@admin_bp.route('/delete-user/<int:user_id>')
def delete_user(user_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized! Only admin can delete users.", "danger")
        return redirect(url_for('auth.login'))

    user = next((u for u in users_list if u['user_id'] == user_id), None)
    if user:
        users_list.remove(user)
        flash(f"User '{user['email']}' deleted successfully!", "success")
    else:
        flash("User not found!", "danger")

    return redirect(url_for('admin.manage_users'))

# -----------------------------
# Product Management
# -----------------------------
@admin_bp.route('/manage-products')
def manage_products():
    if 'role' in session and session['role'] == 'admin':
        return render_template('admin/manage_products.html', products=products_list)
    else:
        flash("Unauthorized!", "danger")
        return redirect(url_for('auth.login'))

@admin_bp.route('/add-product', methods=['POST'])
def add_product():
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized! Only admin can add products.", "danger")
        return redirect(url_for('auth.login'))

    name = request.form.get('name').strip()
    price = request.form.get('price')
    stock = request.form.get('stock')
    description = request.form.get('description').strip()
    seller_email = request.form.get('seller_email').strip()

    product_id = len(products_list) + 1

    products_list.append({
        "product_id": product_id,
        "name": name,
        "price": int(price),
        "stock": int(stock),
        "description": description,
        "seller_email": seller_email
    })

    flash(f'Product "{name}" added successfully!', "success")
    return redirect(url_for('admin.manage_products'))

@admin_bp.route('/edit-product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized!", "danger")
        return redirect(url_for('auth.login'))

    product = next((p for p in products_list if p['product_id'] == product_id), None)
    if not product:
        flash("Product not found!", "danger")
        return redirect(url_for('admin.manage_products'))

    if request.method == 'POST':
        product['name'] = request.form.get('name', '').strip()
        price = request.form.get('price')
        stock = request.form.get('stock')
        product['price'] = int(price) if price else product['price']
        product['stock'] = int(stock) if stock else product['stock']
        product['description'] = request.form.get('description', '').strip()
        flash("Product updated successfully!", "success")
        return redirect(url_for('admin.manage_products'))

    return render_template('admin/edit_product.html', product=product)

@admin_bp.route('/delete-product/<int:product_id>')
def delete_product(product_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized! Only admin can delete products.", "danger")
        return redirect(url_for('auth.login'))

    product = next((p for p in products_list if p['product_id'] == product_id), None)
    if product:
        products_list.remove(product)
        flash(f"Product '{product['name']}' deleted successfully!", "success")
    else:
        flash("Product not found!", "danger")

    return redirect(url_for('admin.manage_products'))

# -----------------------------
# Orders Management
# -----------------------------
@admin_bp.route('/view-orders')
def view_orders():
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized!", "danger")
        return redirect(url_for('auth.login'))

    return render_template('admin/view_order.html', orders=orders_list)

@admin_bp.route('/delete-order/<int:order_id>')
def delete_order(order_id):
    if 'role' not in session or session['role'] != 'admin':
        flash("Unauthorized! Only admin can delete orders.", "danger")
        return redirect(url_for('auth.login'))

    order = next((o for o in orders_list if o['order_id'] == order_id), None)
    if order:
        orders_list.remove(order)
        flash(f"Order {order['order_id']} deleted successfully!", "success")
    else:
        flash("Order not found!", "danger")

    return redirect(url_for('admin.view_orders'))
