import sqlite3
import secrets
import hmac

from flask import (
    Flask,
    request,
    session,
    render_template_string,
    redirect,
    abort
)

app = Flask(__name__)

app.secret_key = secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)


HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Security Lab</title>
</head>
<body>

    <h1>Security Lab</h1>

    <h2>User search</h2>

    <form method="GET" action="/">
        <input name="name" placeholder="User name">
        <button type="submit">Search</button>
    </form>

    <p>Search: {{ name }}</p>

    <ul>
    {% for user in users %}
        <li>{{ user[0] }} — {{ user[1] }}</li>
    {% endfor %}
    </ul>

    <h2>Change display name</h2>

    <p>Current name: {{ display_name }}</p>

    <form method="POST" action="/update">
        <input type="hidden"
               name="csrf_token"
               value="{{ csrf_token }}">

        <input name="display_name"
               maxlength="50">

        <button type="submit">Save</button>
    </form>

</body>
</html>
"""


def get_users(name):
    with sqlite3.connect(":memory:") as conn:
        conn.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
        """)

        conn.executemany(
            "INSERT INTO users (name) VALUES (?)",
            [
                ("admin",),
                ("student",),
                ("O'Connor",)
            ]
        )

        return conn.execute(
            "SELECT * FROM users WHERE name = ?",
            (name,)
        ).fetchall()


@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'none'; "
        "object-src 'none'; "
        "base-uri 'none'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    return response


@app.get("/")
def index():
    name = request.args.get("name", "")

    if len(name) > 100:
        abort(400)

    users = get_users(name)

    if "csrf_token" not in session:
        session["csrf_token"] = (
            secrets.token_urlsafe(32)
        )

    return render_template_string(
        HTML,
        name=name,
        users=users,
        display_name=session.get(
            "display_name", "Student"
        ),
        csrf_token=session["csrf_token"]
    )


@app.post("/update")
def update():
    expected = session.get("csrf_token", "")

    received = request.form.get(
        "csrf_token", ""
    )

    if (
        not expected
        or not hmac.compare_digest(
            expected.encode(),
            received.encode()
        )
    ):
        abort(403)

    name = request.form.get(
        "display_name", ""
    ).strip()

    if not name or len(name) > 50:
        abort(400)

    session["display_name"] = name

    return redirect("/")


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )