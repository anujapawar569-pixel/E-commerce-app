from flask import Flask, redirect, url_for
from routes.auth.auth import auth_bp
from routes.seller.seller import seller_bp
from routes.admin.admin import admin_bp
from routes.customers.customers import customers_bp

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(seller_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(customers_bp)

# Home Route
@app.route("/")
def home():
    return redirect(url_for('auth.login'))

# Error Handlers
@app.errorhandler(404)
def page_not_found(e):
    return "<h3>Page not found</h3><p>Go back <a href='/'>home</a>.</p>", 404

@app.errorhandler(500)
def internal_error(e):
    return "<h3>Internal Server Error</h3><p>Something went wrong. Go back <a href='/'>home</a>.</p>", 500

if __name__ == "__main__":
    app.run(debug=True)
