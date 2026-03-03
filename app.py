from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "cloudkitchen123"

# ---------- DATABASE INITIALIZATION ----------
def init_db():
    conn = sqlite3.connect("cloud_kitchen.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT,
        quantity INTEGER,
        total REAL,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid Credentials")

    return render_template("login.html")
# ---------- HOME PAGE ----------
@app.route("/")
def index():
    if "admin" not in session:
        return redirect("/login")
    conn = sqlite3.connect("cloud_kitchen.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    return render_template("index.html", items=items)


# ---------- ADD ITEM ----------
@app.route("/add", methods=["GET", "POST"])
def add_item():
    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]

        conn = sqlite3.connect("cloud_kitchen.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO items (name, price) VALUES (?, ?)", (name, price))
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add_item.html")


# ---------- PLACE ORDER ----------
@app.route("/order", methods=["GET", "POST"])
def place_order():
    conn = sqlite3.connect("cloud_kitchen.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()

    if request.method == "POST":
        item_id = request.form["item_id"]
        quantity = int(request.form["quantity"])

        cursor.execute("SELECT name, price FROM items WHERE id=?", (item_id,))
        item = cursor.fetchone()

        if item:
            subtotal = item[1] * quantity
            gst = subtotal * 0.05
            total = subtotal + gst
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                "INSERT INTO orders (item_name, quantity, total, date) VALUES (?, ?, ?, ?)",
                (item[0], quantity, total, date)
            )
            conn.commit()

        conn.close()
        return redirect("/orders")

    conn.close()
    return render_template("place_order.html", items=items)


# ---------- VIEW ORDERS ----------
@app.route("/orders")
def view_orders():
    conn = sqlite3.connect("cloud_kitchen.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    conn.close()
    return render_template("orders.html", orders=orders)


# ---------- DELETE ITEM ----------
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("cloud_kitchen.db")   # FIXED HERE
    cur = conn.cursor()
    cur.execute("DELETE FROM items WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")


# ---------- RUN APP ----------
if __name__ == "__main__":
    init_db()   # ensures tables are created
    app.run(debug=True)