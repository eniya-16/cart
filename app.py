from flask import Flask, request, redirect, url_for, session, render_template
from functools import wraps

app = Flask(__name__)
app.secret_key = "dev-secret-key"


USERS = {"admin": "password", "user": "1234","eniya":"12345"}

PRODUCTS = [
    {"id": 1, "name": "Laptop", "price": 800, "category": "Electronics", "image": "images/laptop.jpg"},
    {"id": 2, "name": "Phone", "price": 500, "category": "Electronics", "image": "images/phone.jpg"},
    {"id": 3, "name": "Headphones", "price": 100, "category": "Electronics", "image": "images/headphones.jpg"},
    {"id": 4, "name": "Blender", "price": 70, "category": "Kitchenwares", "image": "images/blender.png"},
    {"id": 5, "name": "Cookware Set", "price": 120, "category": "Kitchenwares", "image": "images/cookware.png"},
    {"id": 6, "name": "Chocolate Box", "price": 25, "category": "Food", "image": "images/chocolate.png"},
    {"id": 7, "name": "Perfume", "price": 60, "category": "Cosmetics", "image": "images/perfume.png"},
    {"id": 8, "name": "Notebook", "price": 10, "category": "Education", "image": "images/notebook.png"},
    {"id": 9, "name": "Pen Set", "price": 5, "category": "Education", "image": "images/pens.png"},
]


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def get_cart():
    return session.setdefault("cart", {})


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if USERS.get(username) == password:
            session.clear()
            session["user"] = username
            session["cart"] = {}
            return redirect(url_for("preferences"))  # go to preferences first
        else:
            error = "Invalid credentials"
    return render_template("login.html", error=error)

@app.route("/preferences", methods=["GET", "POST"])
@login_required
def preferences():
    categories = ["Electronics", "Kitchenwares", "Food", "Cosmetics", "Education"]
    if request.method == "POST":
        selected = request.form.getlist("category")
        if selected:
            session["preferred_categories"] = selected
            return redirect(url_for("products"))
    return render_template("preferences.html", categories=categories, selected=session.get("preferred_categories", []))

@app.route("/products")
@login_required
def products():
    cart = get_cart()
    selected_categories = session.get("preferred_categories", [])
    if selected_categories:
        filtered = [p for p in PRODUCTS if p["category"] in selected_categories]
    else:
        filtered = PRODUCTS
    return render_template("products.html", products=filtered, cart=cart, selected_category=None)

@app.route("/add/<int:product_id>")
@login_required
def add_to_cart(product_id):
    cart = get_cart()
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    session.modified = True
    return redirect(request.referrer or url_for("products"))


@app.route("/remove/<int:product_id>")
@login_required
def remove_from_cart(product_id):
    cart = get_cart()
    pid = str(product_id)
    if pid in cart:
        cart[pid] -= 1
        if cart[pid] <= 0:
            del cart[pid]
    session.modified = True
    return redirect(request.referrer or url_for("products"))

@app.route("/cart")
@login_required
def view_cart():
    cart = get_cart()
    items = []
    total = 0
    for p in PRODUCTS:
        qty = cart.get(str(p["id"]), 0)
        if qty > 0:
            subtotal = qty * p["price"]
            total += subtotal
            items.append({**p, "qty": qty, "subtotal": subtotal})
    return render_template("cart.html", items=items, total=total)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

#
if __name__ == "__main__":
    app.run(debug=True)
