import os
from flask import Flask, request, render_template, redirect, url_for, flash
import pandas as pd

# -----------------------------
# Excel file & sheet
# -----------------------------
DATA_FILE = "data_new.xlsx"
PRODUCT_SHEET = "Products"

# -----------------------------
# Flask app
# -----------------------------
template_path = os.path.join("C:/Anuja/E-commerce_flask/templates")
app = Flask(__name__, template_folder=template_path)
app.secret_key = "supersecretkey"

# -----------------------------
# Helper functions
# -----------------------------
def read_products():
    if not os.path.exists(DATA_FILE):
        # Create empty DataFrame with required columns if file doesn't exist
        df = pd.DataFrame(columns=['id', 'name', 'price', 'rating', 'description'])
        return df
    df = pd.read_excel(DATA_FILE, sheet_name=PRODUCT_SHEET)
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    df.rename(columns=lambda x: x.strip().lower(), inplace=True)

    # Ensure required columns exist
    for col in ['id', 'name', 'price', 'rating', 'description']:
        if col not in df.columns:
            if col == 'id':
                df[col] = range(1, len(df) + 1)
            else:
                df[col] = ""
    return df

def write_products(df):
    mode = "a" if os.path.exists(DATA_FILE) else "w"
    with pd.ExcelWriter(DATA_FILE, engine="openpyxl", mode=mode, if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name=PRODUCT_SHEET, index=False)

# -----------------------------
# Routes
# -----------------------------
@app.route('/products/details')
def display_products():
    df = read_products()
    data = df.to_dict(orient='records')
    return render_template('products/details.html', products=data)

@app.route('/products/buy/<int:id>', methods=['GET', 'POST'])
def buy_product(id):
    df = read_products()
    product_list = df[df['id'] == id].to_dict(orient='records')
    if not product_list:
        flash("❌ Product not found!", "error")
        return redirect(url_for('display_products'))

    product = product_list[0]

    if request.method == 'POST':
        quantity = request.form.get('quantity', '0').strip()
        if not quantity.isdigit() or int(quantity) <= 0:
            flash("❌ Invalid quantity!", "error")
            return redirect(url_for('buy_product', id=id))

        flash(f"✅ You bought {quantity} of {product['name']} successfully!", "success")
        return redirect(url_for('display_products'))

    return render_template('products/buy.html', product=product)

@app.route('/products/add', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        rating = request.form['rating']
        description = request.form['description']

        df = read_products()
        new_id = int(df['id'].max() + 1) if not df.empty else 1
        row = pd.DataFrame([[new_id, name, price, rating, description]],
                           columns=['id', 'name', 'price', 'rating', 'description'])
        df = pd.concat([df, row], ignore_index=True)
        write_products(df)
        flash("✅ Product added successfully!", "success")
        return redirect(url_for('display_products'))

    return render_template('products/add.html')

@app.route('/products/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    df = read_products()
    product_list = df[df['id'] == id].to_dict(orient='records')
    if not product_list:
        flash("❌ Product not found!", "error")
        return redirect(url_for('display_products'))

    product = product_list[0]

    if request.method == 'POST':
        df.loc[df['id'] == id, ['name', 'price', 'rating', 'description']] = [
            request.form['name'],
            request.form['price'],
            request.form['rating'],
            request.form['description']
        ]
        write_products(df)
        flash("✅ Product updated successfully!", "success")
        return redirect(url_for('display_products'))

    return render_template('products/edit.html', product=product)

@app.route('/products/delete/<int:id>', methods=['POST'])
def delete_product(id):
    df = read_products()
    if id not in df['id'].values:
        flash("❌ Product not found!", "error")
        return redirect(url_for('display_products'))

    df = df[df['id'] != id]
    write_products(df)
    flash("✅ Product deleted successfully!", "success")
    return redirect(url_for('display_products'))

# -----------------------------
# Run app
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
