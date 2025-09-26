import os
from flask import Blueprint, request, render_template, redirect, url_for, flash
import pandas as pd
from datetime import datetime

# -----------------------------
# Excel file & sheet
# -----------------------------
DATA_FILE = "data_new.xlsx"
ORDER_SHEET = "Orders"

# -----------------------------
# Blueprint setup
# -----------------------------
template_path = os.path.join("C:/Anuja/E-commerce_flask/templates/orders")
orders_bp = Blueprint(
    'orders',
    __name__,
    template_folder=template_path
)

# -----------------------------
# Import helper functions from other modules
# -----------------------------
from routes.customers.customers import read_customers  # should return list of dicts
from routes.products.products import read_products    # should return list of dicts

# -----------------------------
# Helper functions for orders
# -----------------------------
def read_orders():
    try:
        if not os.path.exists(DATA_FILE):
            return pd.DataFrame(columns=['id', 'date', 'customer_id', 'product_id', 'quantity'])
        df = pd.read_excel(DATA_FILE, sheet_name=ORDER_SHEET)
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
        # Ensure required columns exist
        for col in ['id', 'date', 'customer_id', 'product_id', 'quantity']:
            if col not in df.columns:
                df[col] = ""
        return df
    except Exception as e:
        # Cannot use flash() here, so just return empty DataFrame
        print(f"Error reading orders: {e}")
        return pd.DataFrame(columns=['id', 'date', 'customer_id', 'product_id', 'quantity'])

def write_orders(df):
    try:
        mode = "a" if os.path.exists(DATA_FILE) else "w"
        with pd.ExcelWriter(DATA_FILE, engine="openpyxl", mode=mode, if_sheet_exists="replace") as writer:
            df.to_excel(writer, sheet_name=ORDER_SHEET, index=False)
    except Exception as e:
        print(f"Error saving orders: {e}")
        # flash() not used here to avoid context issues

# -----------------------------
# Routes
# -----------------------------
@orders_bp.route('/details')
def display_orders():
    df = read_orders()
    data = df.to_dict(orient='records')
    return render_template('orders/details.html', orders=data)

@orders_bp.route('/add', methods=['GET', 'POST'])
def add_order():
    customers = read_customers()
    products = read_products()

    if request.method == 'POST':
        customer_id = request.form.get('customer_id', '').strip()
        product_id = request.form.get('product_id', '').strip()
        quantity = request.form.get('quantity', '0').strip()

        if not customer_id or not product_id or not quantity.isdigit():
            flash("❌ Invalid input! Please fill all fields correctly.", "error")
            return redirect(url_for('orders.add_order'))

        quantity = int(quantity)
        df = read_orders()
        new_id = int(df['id'].max() + 1) if not df.empty else 1
        new_row = pd.DataFrame([[new_id, datetime.now().strftime('%Y-%m-%d'), customer_id, product_id, quantity]],
                               columns=['id', 'date', 'customer_id', 'product_id', 'quantity'])
        df = pd.concat([df, new_row], ignore_index=True)
        write_orders(df)
        flash("✅ Order added successfully!", "success")
        return redirect(url_for('orders.display_orders'))

    return render_template('orders/add.html', customers=customers, products=products)

@orders_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_order(id):
    df = read_orders()
    order_list = df[df['id'] == id].to_dict(orient='records')
    if not order_list:
        flash("❌ Order not found!", "error")
        return redirect(url_for('orders.display_orders'))

    order = order_list[0]
    customers = read_customers()
    products = read_products()

    if request.method == 'POST':
        customer_id = request.form.get('customer_id', '').strip()
        product_id = request.form.get('product_id', '').strip()
        quantity = request.form.get('quantity', '').strip()

        if not customer_id or not product_id or not quantity.isdigit():
            flash("❌ Invalid input! Please fill all fields correctly.", "error")
            return redirect(url_for('orders.edit_order', id=id))

        df.loc[df['id'] == id, ['customer_id', 'product_id', 'quantity']] = [
            customer_id,
            product_id,
            int(quantity)
        ]
        write_orders(df)
        flash("✅ Order updated successfully!", "success")
        return redirect(url_for('orders.display_orders'))

    return render_template('orders/edit.html', order=order, customers=customers, products=products)

@orders_bp.route('/delete/<int:id>', methods=['POST'])
def delete_order(id):
    df = read_orders()
    if id not in df['id'].values:
        flash("❌ Order not found!", "error")
        return redirect(url_for('orders.display_orders'))

    df = df[df['id'] != id]
    write_orders(df)
    flash("✅ Order deleted successfully!", "success")
    return redirect(url_for('orders.display_orders'))
