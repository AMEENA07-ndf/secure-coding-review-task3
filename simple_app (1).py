from flask import Flask, request, redirect, session
import sqlite3

app = Flask(__name__)

# Vulnerability: Hardcoded secret key
app.secret_key = "mysecretkey"


# Connect to database
def get_connection():
    return sqlite3.connect("users.db")


# Create users table
def setup_database():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()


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


# ---------------- HOME ----------------
# This page itself has no vulnerability - it's just a landing page with links.

@app.route("/")
def home():
    return STYLE + """
    <div class="container">
        <div class="logo">🔓</div>
        <h2>Simple Login Website</h2>
        <p class="subtitle">Beginner version (contains intentional vulnerabilities)</p>

        <a href="/register">Register</a>
        <a href="/login">Login</a>
    </div>
    """


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()

        # Vulnerability:
        # SQL query built using user input
        sql = "INSERT INTO users(username,password) VALUES('" + username + "','" + password + "')"

        conn.execute(sql)

        conn.commit()
        conn.close()

        return redirect("/login")

    return f"""

    <html>

    <head>

    {STYLE}

    <title>Register</title>

    </head>

    <body>

    <div class="container">

    <div class="logo">📝</div>

    <h2>Register</h2>

    <p class="subtitle">Create a new account</p>

    <form method="post">

    <input type="text" name="username" placeholder="Username" required>

    <input type="password" name="password" placeholder="Password" required>

    <button type="submit">Register</button>

    </form>

    <a href="/login">Already have an account?</a>

    </div>

    </body>

    </html>

    """


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()

        # Vulnerability:
        # SQL Injection
        sql = "SELECT * FROM users WHERE username='" + username + "' AND password='" + password + "'"

        result = conn.execute(sql)

        user = result.fetchone()

        conn.close()

        if user:

            session["username"] = username

            return redirect("/dashboard")

        else:

            # Vulnerability:
            # Shows SQL query to the user
            return f"""

            <html>

            <head>

            {STYLE}

            </head>

            <body>

            <div class="container">

            <div class="logo">⚠️</div>

            <h2>Login Failed</h2>

            <p class="subtitle">Query Used:</p>

            <div class="message">{sql}</div>

            <a href="/login">Try Again</a>

            </div>

            </body>

            </html>

            """

    return f"""

    <html>

    <head>

    {STYLE}

    <title>Login</title>

    </head>

    <body>

    <div class="container">

    <div class="logo">🔑</div>

    <h2>Login</h2>

    <p class="subtitle">Welcome back</p>

    <form method="post">

    <input type="text" name="username" placeholder="Username" required>

    <input type="password" name="password" placeholder="Password" required>

    <button type="submit">Login</button>

    </form>

    <a href="/register">Create Account</a>

    </div>

    </body>

    </html>

    """


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "username" not in session:

        return redirect("/login")

    # Vulnerability:
    # Username printed directly into HTML - stored XSS
    return f"""

    <html>

    <head>

    {STYLE}

    <title>Dashboard</title>

    </head>

    <body>

    <div class="container">

    <div class="logo">👋</div>

    <h2>Welcome</h2>

    <h3>{session["username"]}</h3>

    <p class="subtitle">You are logged in.</p>

    </div>

    </body>

    </html>

    """


# ---------------- MAIN ----------------

if __name__ == "__main__":

    setup_database()

    # Vulnerability:
    # Debug mode enabled
    app.run(debug=True)