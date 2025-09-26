# routes/products/products.py
from flask import Blueprint, request, render_template, redirect, url_for, flash
import pandas as pd
import os

# -----------------------------
# Blueprint define
# -----------------------------
products_bp = Blueprint('products', __name__)

# -----------------------------
# Excel file & sheet
# -----------------------------
DATA_FILE = "data_new.xlsx"
PRODUCT_SHEET = "Products"

# -----------------------------
# Helper functions
# -----------------------------
def read_products():
    df = pd.read_excel(DATA_FILE, sheet_name=PRODUCT_SHEET)
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    df.rename(columns=lambda x: x.strip().lower(), inplace=True)

    for col in ['id', 'name', 'price', 'rating', 'details']:
        if col not in df.columns:
            if col == 'id':
                df[col] = range(1, len(df) + 1)
            else:
                df[col] = ""
    return df

def write_products(df):
    with pd.ExcelWriter(DATA_FILE, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name=PRODUCT_SHEET, index=False)

# -----------------------------
# Routes (explicit URLs with leading slash)
# -----------------------------
@products_bp.route('/products/details')
def display_products():
    df = read_products()
    data = df.to_dict(orient='records')
    return render_template('products/details.html', products=data)

@products_bp.route('/products/buy/<int:id>', methods=['GET', 'POST'])
def buy_product(id):
    df = read_products()
    product_list = df[df['id'] == id].to_dict(orient='records')
    if not product_list:
        flash("❌ Product not found!", "error")
        return redirect(url_for('products.display_products'))

    product = product_list[0]

    if request.method == 'POST':
        quantity = request.form.get('quantity', '').strip()
        if not quantity.isdigit() or int(quantity) <= 0:
            flash("❌ Invalid quantity!", "error")
            return redirect(url_for('products.buy_product', id=id))

        flash(f"✅ You bought {quantity} of {product['name']} successfully!", "success")
        return redirect(url_for('products.display_products'))

    return render_template('products/buy.html', product=product)

@products_bp.route('/products/add', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        price = request.form.get('price', '').strip()
        rating = request.form.get('rating', '').strip()
        details = request.form.get('details', '').strip()

        df = read_products()
        new_id = int(df['id'].max() + 1) if not df.empty else 1
        row = pd.DataFrame([[new_id, name, price, rating, details]],
                           columns=['id', 'name', 'price', 'rating', 'details'])
        df = pd.concat([df, row], ignore_index=True)
        write_products(df)
        flash("✅ Product added successfully!", "success")
        return redirect(url_for('products.display_products'))

    return render_template('products/add.html')

@products_bp.route('/products/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    df = read_products()
    product_list = df[df['id'] == id].to_dict(orient='records')
    if not product_list:
        flash("❌ Product not found!", "error")
        return redirect(url_for('products.display_products'))

    product = product_list[0]

    if request.method == 'POST':
        df.loc[df['id'] == id, ['name', 'price', 'rating', 'details']] = [
            request.form.get('name', '').strip(),
            request.form.get('price', '').strip(),
            request.form.get('rating', '').strip(),
            request.form.get('details', '').strip()
        ]
        write_products(df)
        flash("✅ Product updated successfully!", "success")
        return redirect(url_for('products.display_products'))

    return render_template('products/edit.html', product=product)

@products_bp.route('/products/delete/<int:id>', methods=['POST'])
def delete_product(id):
    df = read_products()
    df = df[df['id'] != id]
    write_products(df)
    flash("✅ Product deleted successfully!", "success")
    return redirect(url_for('products.display_products'))
