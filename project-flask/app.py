import csv
import io
import sqlite3
from datetime import date
from functools import wraps

from flask import (
    Flask,
    Response,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "change-this-secret-key-in-production"
DATABASE = "finance.db"


# --- DATABASE HELPERS ---
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                monthly_budget REAL DEFAULT 20000.0
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                amount REAL NOT NULL,
                tx_date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            );
            """
        )
        db.commit()


# --- AUTH DECORATOR ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


# --- AUTH ROUTES ---
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Username and password are required.", "danger")
            return redirect(url_for("register"))

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            db.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already taken.", "danger")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("login"))


# --- MAIN DASHBOARD & CRUD ROUTES ---
@app.route("/")
@login_required
def dashboard():
    db = get_db()
    user_id = session["user_id"]
    selected_category = request.args.get("category", "All")

    user = db.execute("SELECT monthly_budget FROM users WHERE id = ?", (user_id,)).fetchone()
    budget = user["monthly_budget"]

    if selected_category != "All":
        txs = db.execute(
            "SELECT * FROM transactions WHERE user_id = ? AND category = ? ORDER BY tx_date DESC, id DESC",
            (user_id, selected_category),
        ).fetchall()
    else:
        txs = db.execute(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY tx_date DESC, id DESC",
            (user_id,),
        ).fetchall()

    all_txs = db.execute("SELECT * FROM transactions WHERE user_id = ?", (user_id,)).fetchall()
    total_income = sum(t["amount"] for t in all_txs if t["type"] == "income")
    total_expense = sum(t["amount"] for t in all_txs if t["type"] == "expense")
    balance = total_income - total_expense
    budget_pct = min(round((total_expense / budget) * 100, 1), 100) if budget > 0 else 0

    category_rows = db.execute(
        """
        SELECT category, SUM(amount) as total
        FROM transactions
        WHERE user_id = ? AND type = 'expense'
        GROUP BY category
        ORDER BY total DESC
        """,
        (user_id,),
    ).fetchall()

    return render_template(
        "dashboard.html",
        transactions=txs,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        budget=budget,
        budget_pct=budget_pct,
        category_rows=category_rows,
        selected_category=selected_category,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
@login_required
def add_transaction():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "Other")
    tx_type = request.form.get("type", "expense")
    amount = float(request.form.get("amount", 0))
    tx_date = request.form.get("tx_date", date.today().isoformat())

    if title and amount > 0:
        db = get_db()
        db.execute(
            """
            INSERT INTO transactions (user_id, title, category, type, amount, tx_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session["user_id"], title, category, tx_type, amount, tx_date),
        )
        db.commit()
        flash("Transaction added.", "success")
    else:
        flash("Enter a valid title and positive amount.", "danger")

    return redirect(url_for("dashboard"))


@app.route("/update-budget", methods=["POST"])
@login_required
def update_budget():
    budget = float(request.form.get("budget", 0))
    if budget > 0:
        db = get_db()
        db.execute("UPDATE users SET monthly_budget = ? WHERE id = ?", (budget, session["user_id"]))
        db.commit()
        flash("Monthly budget updated.", "success")
    return redirect(url_for("dashboard"))


@app.route("/delete/<int:tx_id>", methods=["POST"])
@login_required
def delete_transaction(tx_id):
    db = get_db()
    db.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, session["user_id"]))
    db.commit()
    flash("Transaction deleted.", "info")
    return redirect(url_for("dashboard"))


@app.route("/export")
@login_required
def export_csv():
    db = get_db()
    rows = db.execute(
        "SELECT tx_date, title, category, type, amount FROM transactions WHERE user_id = ? ORDER BY tx_date DESC",
        (session["user_id"],),
    ).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Title", "Category", "Type", "Amount"])
    for r in rows:
        writer.writerow([r["tx_date"], r["title"], r["category"], r["type"], r["amount"]])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=transactions.csv"},
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)