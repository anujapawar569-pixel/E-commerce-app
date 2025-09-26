from flask import Blueprint, render_template, request, redirect, url_for, flash, session

# -----------------------------
# Blueprint
# -----------------------------
seller_bp = Blueprint(
    'seller',
    __name__,
    url_prefix='/seller',
    template_folder='../../templates/seller'
)

# -----------------------------
# Example in-memory products
# -----------------------------
products_list = [
    {"id": 1, "name": "Chair", "price": 700, "stock": 10, "description": "Comfortable wooden chair"},
    {"id": 2, "name": "Table", "price": 1500, "stock": 5, "description": "Large dining table"}
]

# -----------------------------
# Seller Dashboard
# -----------------------------
@seller_bp.route('/dashboard', endpoint='seller_dashboard')
def dashboard():
    if 'role' in session and session['role'] == 'seller':
        # Ensure each product has description key
        for p in products_list:
            if 'description' not in p:
                p['description'] = 'No description available.'
        return render_template('seller_dashboard.html', email=session['email'], products=products_list)
    else:
        flash("Unauthorized! Please login as seller.", "danger")
        return redirect(url_for('auth.login'))

# -----------------------------
# Add Product
# -----------------------------
@seller_bp.route('/add', methods=['GET', 'POST'], endpoint='add_product')
def add_product():
    if 'role' in session and session['role'] == 'seller':
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            price = request.form.get('price', '0').strip()
            stock = request.form.get('stock', '0').strip()
            description = request.form.get('description', '').strip() or "No description available."

            new_id = max([p['id'] for p in products_list]) + 1 if products_list else 1
            products_list.append({
                "id": new_id,
                "name": name,
                "price": int(price) if price.isdigit() else 0,
                "stock": int(stock) if stock.isdigit() else 0,
                "description": description
            })

            flash(f"Product '{name}' added at ₹{price}", "success")
            return redirect(url_for('seller.seller_dashboard'))

        return render_template('add_product.html')
    else:
        flash("Unauthorized! Please login as seller.", "danger")
        return redirect(url_for('auth.login'))

# -----------------------------
# Edit Product
# -----------------------------
@seller_bp.route('/edit/<int:product_id>', methods=['GET', 'POST'], endpoint='edit_product')
def edit_product(product_id):
    if 'role' in session and session['role'] == 'seller':
        product = next((p for p in products_list if p['id'] == product_id), None)
        if not product:
            flash("Product not found!", "danger")
            return redirect(url_for('seller.seller_dashboard'))

        if request.method == 'POST':
            product['name'] = request.form.get('name', '').strip()
            price = request.form.get('price', '0').strip()
            stock = request.form.get('stock', '0').strip()
            product['price'] = int(price) if price.isdigit() else 0
            product['stock'] = int(stock) if stock.isdigit() else 0
            product['description'] = request.form.get('description', '').strip() or "No description available."
            flash(f"Product '{product['name']}' updated!", "success")
            return redirect(url_for('seller.seller_dashboard'))

        return render_template('edit_product.html', product=product)
    else:
        flash("Unauthorized! Please login as seller.", "danger")
        return redirect(url_for('auth.login'))

# -----------------------------
# Delete Product
# -----------------------------
@seller_bp.route('/delete/<int:product_id>', endpoint='delete_product')
def delete_product(product_id):
    if 'role' in session and session['role'] == 'seller':
        product = next((p for p in products_list if p['id'] == product_id), None)
        if product:
            products_list.remove(product)
            flash(f"Product '{product['name']}' deleted successfully!", "success")
        else:
            flash("Product not found!", "danger")
        return redirect(url_for('seller.seller_dashboard'))
    else:
        flash("Unauthorized! Please login as seller.", "danger")
        return redirect(url_for('auth.login'))
