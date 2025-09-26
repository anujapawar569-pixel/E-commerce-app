# routes/customers/customers.py
import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
import pandas as pd

# -----------------------------
# Blueprint
# -----------------------------
customers_bp = Blueprint(
    'customers',
    __name__,
    url_prefix='/customers',
    template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'templates', 'customers')
)

# -----------------------------
# Dummy products (in-memory for demo)
# -----------------------------
products_list = [
    {"product_id": 1, "name": "Chair", "price": 700, "stock": 10, "description": "Comfortable wooden chair"},
    {"product_id": 2, "name": "Table", "price": 1200, "stock": 5, "description": "Large dining table"},
    {"product_id": 3, "name": "Sofa", "price": 5000, "stock": 2, "description": "Luxury 3-seater sofa"}
]

# -----------------------------
# Excel file & sheet
# -----------------------------
DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'data_new.xlsx')
CUSTOMER_SHEET = "Customers"

# -----------------------------
# Helper functions
# -----------------------------
def read_customers():
    if os.path.exists(DATA_FILE):
        df = pd.read_excel(DATA_FILE, sheet_name=CUSTOMER_SHEET)
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
        df.rename(columns=lambda x: x.strip().lower(), inplace=True)
        for col in ['id', 'name', 'email', 'phone_number', 'address']:
            if col not in df.columns:
                if col == 'id':
                    df[col] = range(1, len(df)+1)
                else:
                    df[col] = ""
        return df
    else:
        return pd.DataFrame(columns=['id', 'name', 'email', 'phone_number', 'address'])

def write_customers(df):
    with pd.ExcelWriter(DATA_FILE, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name=CUSTOMER_SHEET, index=False)

# -----------------------------
# Dashboard (products listing)
# -----------------------------
@customers_bp.route('/dashboard', methods=['GET'])
def customer_dashboard():
    if 'role' not in session or session['role'] != 'customer':
        flash("Unauthorized! Please login as customer.", "danger")
        return redirect(url_for('auth.login'))

    # Ensure description exists
    for p in products_list:
        if 'description' not in p or not p['description']:
            p['description'] = "No description available."

    return render_template('customers/customers_dashboard.html', products=products_list)

# -----------------------------
# Place Order
# -----------------------------
@customers_bp.route('/place_order/<int:product_id>', methods=['POST'])
def place_order(product_id):
    if 'role' not in session or session['role'] != 'customer':
        flash("Unauthorized! Please login as customer.", "danger")
        return redirect(url_for('auth.login'))

    product = next((p for p in products_list if p['product_id'] == product_id), None)
    if not product:
        flash("Product not found!", "danger")
        return redirect(url_for('customers.customer_dashboard'))

    try:
        quantity = int(request.form.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1 or quantity > product['stock']:
        flash(f"Invalid quantity! Available stock: {product['stock']}", "warning")
        return redirect(url_for('customers.customer_dashboard'))

    # Reduce stock (in-memory)
    product['stock'] -= quantity

    # Flash success message
    flash(f"🎉 Congratulations! Your order for {quantity} x '{product['name']}' has been placed successfully.", "success")
    return redirect(url_for('customers.customer_dashboard'))

# -----------------------------
# Customer management (optional)
# -----------------------------
@customers_bp.route('/details')
def display_details():
    df = read_customers()
    data = df.to_dict(orient='records')
    return render_template('customers/details.html', customers=data)

@customers_bp.route('/add', methods=['GET', 'POST'])
def add_customers():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone_number = request.form.get('phone_number', '').strip()
        address = request.form.get('address', '').strip()

        df = read_customers()
        new_id = int(df['id'].max() + 1) if not df.empty else 1
        row = pd.DataFrame([[new_id, name, email, phone_number, address]],
                           columns=['id', 'name', 'email', 'phone_number', 'address'])
        df = pd.concat([df, row], ignore_index=True)
        write_customers(df)
        flash("Customer added successfully!", "success")
        return redirect(url_for('customers.display_details'))

    return render_template('customers/add.html')

@customers_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_customer(id):
    df = read_customers()
    customer_list = df[df['id'] == id].to_dict(orient='records')
    if not customer_list:
        flash("Customer not found!", "error")
        return redirect(url_for('customers.display_details'))

    customer = customer_list[0]

    if request.method == 'POST':
        df.loc[df['id'] == id, ['name', 'email', 'phone_number', 'address']] = [
            request.form.get('name', '').strip(),
            request.form.get('email', '').strip(),
            request.form.get('phone_number', '').strip(),
            request.form.get('address', '').strip()
        ]
        write_customers(df)
        flash("Customer updated successfully!", "success")
        return redirect(url_for('customers.display_details'))

    return render_template('customers/edit.html', customer=customer)

@customers_bp.route('/delete/<int:id>', methods=['POST'])
def delete_customer(id):
    df = read_customers()
    df = df[df['id'] != id]
    write_customers(df)
    flash("Customer deleted successfully!", "success")
    return redirect(url_for('customers.display_details'))
