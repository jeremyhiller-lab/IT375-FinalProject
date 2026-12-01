import os
import sqlite3
from flask import Flask, redirect, render_template, request

app = Flask(__name__)
DB_PATH = os.environ.get("NOTES_DB_PATH", "notes.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/")
def index():
    q = request.args.get("q", "").strip()
    conn = get_db_connection()
    try:
        if q:
            like_pattern = f"%{q}%"
            rows = conn.execute(
                """
                SELECT title, body
                FROM notes
                WHERE title LIKE ? OR body LIKE ?
                ORDER BY id DESC
                """,
                (like_pattern, like_pattern),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT title, body
                FROM notes
                ORDER BY id DESC
                """
            ).fetchall()
    finally:
        conn.close()

    shown = [{"title": row["title"], "body": row["body"]} for row in rows]
    return render_template("index.html", notes=shown, query=q)


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if title and body:
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO notes (title, body) VALUES (?, ?)",
                (title, body),
            )
            conn.commit()
        finally:
            conn.close()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=False)