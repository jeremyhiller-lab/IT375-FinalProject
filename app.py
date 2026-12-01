from flask import Flask, redirect, render_template, request

app = Flask(__name__)
notes = []  # Stored only in memory; resets when the app stops


@app.get("/")
def index():
    q = request.args.get("q", "").strip()
    if q:
        q_lower = q.lower()
        shown = [
            n for n in notes
            if q_lower in n["title"].lower() or q_lower in n["body"].lower()
        ]
    else:
        shown = notes
    return render_template("index.html", notes=reversed(shown), query=q)


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if title and body:
        notes.append({"title": title, "body": body})
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=False)