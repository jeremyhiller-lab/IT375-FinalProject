from functools import wraps
import re
import secrets
import os
import sqlite3
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from crypto_utils import decrypt_body, encrypt_body
from error_utils import register_error_handlers

app = Flask(__name__)
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY environment variable is not set")
app.secret_key = SECRET_KEY

# Week 4: Set session cookie attributes A07 Authentication Failures
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Strict"

# Week 6: Central error handling and logging A09 Security Logging and Alerting Failures A10 Mishandling Exception Conditions
register_error_handlers(app)

# A02 Security Misconfiguration: Use environment variable for database path
DB_PATH = os.environ.get("NOTES_DB_PATH", "notes.db")

# A03 Sofware Supply Chain Failures
REQUIRED_PACKAGES = ["flask", "werkzeug", "cryptography"]


def get_csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@app.context_processor
def inject_csrf_token():
    return {"csrf_token": get_csrf_token}


def require_csrf_token():
    expected = session.get("_csrf_token")
    submitted = request.form.get("csrf_token", "")
    if not expected or not secrets.compare_digest(submitted, expected):
        abort(400)


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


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
        require_csrf_token()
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

        # Week 4: Login Password Verification using Wekzeug's check_password_hash to verify the password against the stored hash
        # A04 Cryptographic Failures
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("index"))

        error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.post("/logout")
def logout():
    require_csrf_token()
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
        # Week 3: Parameterized query to prevent SQL injection A10 Mishandling Exception Conditions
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

    shown = []
    q_lower = q.lower()
    for row in rows:
        title = row["title"]
        decrypted_body = decrypt_body(row["body"])
        if not q or (q_lower in title.lower() or q_lower in decrypted_body.lower()):
            shown.append({"title": title, "body": decrypted_body})

    return render_template(
        "index.html",
        notes=shown,
        query=q,
        username=session.get("username"),
        role=session.get("role"),
    )


MAX_TITLE_LEN = 200
MAX_BODY_LEN = 5000


@app.post("/add")
def add():
    if "user_id" not in session:
        return redirect(url_for("login"))

    require_csrf_token()
    raw_title = request.form.get("title")
    raw_body = request.form.get("body")

    # Week 3: Server-side validation to check type, length and presence of title and body A05 Injection
    if not isinstance(raw_title, str) or not isinstance(raw_body, str):
        return redirect("/")

    title = raw_title.strip()
    body = raw_body.strip()

    if not title or not body:
        return redirect("/")
    if len(title) > MAX_TITLE_LEN or len(body) > MAX_BODY_LEN:
        return redirect("/")

    # Week 7: Encrypt sensitive note body at rest before insert into database A04 Cytpographic Failures
    encrypted_body = encrypt_body(body)
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)",
            (session["user_id"], title, encrypted_body),
        )
        conn.commit()
    finally:
        conn.close()
    return redirect("/")

# Week 5: Role based access control for admin panel and account creation A01 Broken Access Control
@app.route("/admin")
@role_required("admin")
def admin_panel():
    conn = get_db_connection()
    try:
        users = conn.execute(
            "SELECT id, username, role FROM users ORDER BY id ASC"
        ).fetchall()
        raw_notes = conn.execute(
            """
            SELECT notes.id, notes.title, notes.body, users.username
            FROM notes
            JOIN users ON notes.user_id = users.id
            ORDER BY notes.id DESC
            """
        ).fetchall()
    finally:
        conn.close()

    notes = [
        {
            "id": row["id"],
            "title": row["title"],
            "body": decrypt_body(row["body"]),
            "username": row["username"],
        }
        for row in raw_notes
    ]

    return render_template(
        "admin.html",
        username=session.get("username"),
        role=session.get("role"),
        users=users,
        notes=notes,
    )


@app.post("/admin/users")
@role_required("admin")
def admin_add_user():
    require_csrf_token()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    password_confirmation = request.form.get("password_confirmation", "")

    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", username):
        flash("Username must be 3-32 characters and use only letters, numbers, '.', '_' or '-'.", "error")
        return redirect(url_for("admin_panel"))
    if not 12 <= len(password) <= 128:
        flash("Password must be between 12 and 128 characters.", "error")
        return redirect(url_for("admin_panel"))
    if password != password_confirmation:
        flash("Passwords do not match.", "error")
        return redirect(url_for("admin_panel"))

    conn = get_db_connection()
    try:
        conn.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, 'user')
            """,
            (
                username,
                generate_password_hash(password, method="pbkdf2:sha256"),
            ),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        flash("That username is already in use.", "error")
    else:
        flash("User account created.", "success")
    finally:
        conn.close()
    return redirect(url_for("admin_panel"))


@app.route("/admin/delete/<int:note_id>", methods=["POST"])
@role_required("admin")
def admin_delete_note(note_id):
    require_csrf_token()
    conn = get_db_connection()
    try:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for("admin_panel"))

if __name__ == "__main__":
    app.run(debug=False)