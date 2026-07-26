import os
from flask import Flask, request, redirect, session, render_template_string
import sqlite3

from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

STYLE = """
<style>
*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:'Segoe UI',sans-serif;
}
body{
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    background:linear-gradient(
        135deg,
        #667eea,
        #764ba2
    );
}
/* Main card */
.container{
    width:380px;
    padding:40px;
    background:rgba(255,255,255,0.15);
    backdrop-filter:blur(15px);
    border-radius:20px;
    box-shadow:
    0 15px 35px rgba(0,0,0,0.3);
    color:white;
}
h1,h2{
    text-align:center;
    margin-bottom:15px;
}
.subtitle{
    text-align:center;
    color:#eeeeee;
    margin-bottom:25px;
    font-size:14px;
}
input{
    width:100%;
    padding:14px;
    margin-bottom:18px;
    border:none;
    border-radius:10px;
    outline:none;
    font-size:15px;
}
input:focus{
    box-shadow:
    0 0 10px #ffffff;
}
button{
    width:100%;
    padding:14px;
    border:none;
    border-radius:10px;
    background:#ff6b6b;
    color:white;
    font-size:16px;
    font-weight:bold;
    cursor:pointer;
    transition:0.3s;
}
button:hover{
    background:#ff4757;
    transform:scale(1.03);
}
a{
    display:block;
    text-align:center;
    margin-top:20px;
    color:white;
    text-decoration:none;
}
a:hover{
    text-decoration:underline;
}
.logo{
    text-align:center;
    font-size:45px;
    margin-bottom:10px;
}
.message{
    background:white;
    color:#333;
    padding:15px;
    border-radius:10px;
    text-align:center;
}
</style>
"""

# FIX 1: Secret key now comes from an environment variable instead of being
# hardcoded in the source. If it's not set, generate a random one at startup
# (sessions will reset each restart, but this is fine for a demo/internship app).
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24).hex())

# FIX 2: Harden session cookie settings
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,   # JS can't read the cookie
    SESSION_COOKIE_SAMESITE="Lax",  # basic CSRF mitigation
    SESSION_COOKIE_SECURE=False     # set True when deployed over HTTPS
)


# Database connection
def get_connection():
    return sqlite3.connect("users.db")


# Create database table
def create_table():
    conn = get_connection()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT
    )
    """)
    # FIX 3: username is now UNIQUE, so the DB itself blocks duplicate usernames
    conn.commit()
    conn.close()


# ---------------- REGISTER ----------------
@app.route("/")
def home():
    return STYLE + """
    <div class="container">
        <div class="logo">🔐</div>
        <h2>Secure Login Website</h2>
        <p class="subtitle">Simple auth demo with hashed passwords</p>

        <a href="/register">Register</a>
        <a href="/login">Login</a>
    </div>
    """


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # FIX 4: basic input validation instead of blindly accepting anything
        if not username or not password:
            return STYLE + """<div class="container"><div class="message">
            Username and password cannot be empty</div>
            <a href="/register">Back</a></div>"""

        if len(password) < 6:
            return STYLE + """<div class="container"><div class="message">
            Password must be at least 6 characters</div>
            <a href="/register">Back</a></div>"""

        hashed_password = generate_password_hash(password)

        conn = get_connection()

        try:
            conn.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, hashed_password)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            # FIX 3 (continued): catch the UNIQUE constraint violation cleanly
            conn.close()
            return STYLE + """<div class="container"><div class="message">
            That username is already taken</div>
            <a href="/register">Back</a></div>"""

        conn.close()

        return redirect("/login")

    return f"""
    <html>
    <head>
    <title>Create Account</title>
    {STYLE}
    </head>
    <body>
    <div class="container">
    <div class="logo">
    🔐
    </div>
    <h2>Create Account</h2>
    <p class="subtitle">
    Join our secure login system
    </p>
    <form method="post">
    <input 
    type="text"
    name="username"
    placeholder="Enter Username"
    required>
    <input 
    type="password"
    name="password"
    placeholder="Enter Password"
    required>
    <button>
    Create Account
    </button>
    </form>
    <a href="/login">
    Already have an account? Login
    </a>
    </div>
    </body>
    </html>
    """


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user[2], password):
            session["username"] = username
            return redirect("/dashboard")
        else:
            # Generic error message stays as-is - good practice,
            # doesn't reveal whether username or password was wrong
            return STYLE + """<div class="container"><div class="message">
            Invalid username or password</div>
            <a href="/login">Back</a></div>"""

    return STYLE + """
    <div class="container">
        <div class="logo">🔑</div>
        <h2>Login</h2>
        <p class="subtitle">Welcome back, please sign in</p>

        <form method="post">
            <input name="username" placeholder="Username">
            <input type="password" name="password" placeholder="Password">
            <button>Login</button>
        </form>

        <a href="/register">Create Account</a>
    </div>
    """


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    # FIX 5 (the big one): render_template_string auto-escapes {{ }} values,
    # so a username like <script>alert(1)</script> is displayed as harmless
    # text instead of being executed. This closes the stored XSS hole.
    return render_template_string(STYLE + """
    <div class="container">
        <div class="logo">✅</div>
        <h1>Welcome {{ username }}</h1>
        <div class="message">Login Successful</div>
    </div>
    """, username=session["username"])


# ---------------- MAIN ----------------

if __name__ == "__main__":
    create_table()
    app.run(debug=False)