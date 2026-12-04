from functools import wraps
import os
import sqlite3
from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-change-this-secret-key")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Strict"

DB_PATH = os.environ.get("NOTES_DB_PATH", "notes.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))

            conn = get_db_connection()
            try:
                user = conn.execute(
                    "SELECT id, username, role FROM users WHERE id = ?",
                    (session["user_id"],),
                ).fetchone()
            finally:
                conn.close()

            if user is None:
                session.clear()
                return redirect(url_for("login"))

            if user["role"] not in allowed_roles:
                abort(403)

            return view(*args, **kwargs)
        return wrapped_view
    return decorator

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        try:
            user = conn.execute(
                """
                SELECT id, username, password_hash, role
                FROM users
                WHERE username = ?
                """,
                (username,),
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("index"))

        error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))

    q = request.args.get("q", "").strip()
    user_id = session["user_id"]
    conn = get_db_connection()
    try:
        if q:
            like_pattern = f"%{q}%"
            rows = conn.execute(
                """
                SELECT title, body
                FROM notes
                WHERE user_id = ? AND (title LIKE ? OR body LIKE ?)
                ORDER BY id DESC
                """,
                (user_id, like_pattern, like_pattern),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT title, body
                FROM notes
                WHERE user_id = ?
                ORDER BY id DESC
                """,
                (user_id,),
            ).fetchall()
    finally:
        conn.close()

    shown = [{"title": row["title"], "body": row["body"]} for row in rows]
    return render_template(
        "index.html",
        notes=shown,
        query=q,
        username=session.get("username"),
        role=session.get("role"),
    )


@app.post("/add")
def add():
    if "user_id" not in session:
        return redirect(url_for("login"))

    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if title and body:
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)",
                (session["user_id"], title, body),
            )
            conn.commit()
        finally:
            conn.close()
    return redirect("/")

@app.route("/admin")
@role_required("admin")
def admin_panel():
    conn = get_db_connection()
    try:
        users = conn.execute(
            "SELECT id, username, role FROM users ORDER BY id ASC"
        ).fetchall()
        all_notes = conn.execute(
            """
            SELECT notes.id, notes.title, notes.body, users.username
            FROM notes
            JOIN users ON notes.user_id = users.id
            ORDER BY notes.id DESC
            """
        ).fetchall()
    finally:
        conn.close()

    return render_template(
        "admin.html",
        username=session.get("username"),
        role=session.get("role"),
        users=users,
        notes=all_notes,
    )

@app.route("/admin/delete/<int:note_id>", methods=["POST"])
@role_required("admin")
def admin_delete_note(note_id):
    conn = get_db_connection()
    try:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for("admin_panel"))

@app.errorhandler(403)
def forbidden(error):
    return (
        "<h1>403 Forbidden</h1>"
        "<p>You do not have permission to access this page.</p>"
        f'<p><a href="{url_for("index")}">Return to Notes</a></p>',
        403,
    )

if __name__ == "__main__":
    app.run(debug=False)