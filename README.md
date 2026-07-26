# Secure Coding Review — Flask Login App
**CodeAlpha Cybersecurity Internship — Task 3**

This repository contains a small Flask login/register/dashboard app, reviewed for security vulnerabilities as part of a secure coding exercise. It includes both the original **vulnerable** version and a **fixed** version, so the two can be compared directly.

## Files

| File | Description |
|---|---|
| `vulnerable_app.py` | Original app with intentional security flaws, used for learning/demo purposes |
| `fixed_app.py` | Corrected version with all vulnerabilities patched |
| `requirements.txt` | Python dependencies |

## Vulnerabilities Found & Fixed

| # | Vulnerability | Risk | Fix |
|---|---|---|---|
| 1 | SQL Injection — queries built with string concatenation | Attacker can bypass login or manipulate the database using crafted input (e.g. `' OR '1'='1`) | Parameterized queries (`?` placeholders) |
| 2 | Plain-text password storage | Passwords fully exposed if the database leaks | Passwords hashed with `werkzeug.security.generate_password_hash` |
| 3 | Hardcoded secret key | Session cookies can be forged, allowing login as any user | Secret key loaded from an environment variable / generated randomly |
| 4 | Raw SQL query shown to user on failed login | Leaks internal database structure to attackers | Generic "Invalid username or password" message |
| 5 | Stored XSS — username printed directly into HTML | A malicious username (e.g. `<script>...</script>`) executes in the browser | Output escaped via `render_template_string` with Jinja auto-escaping |
| 6 | Debug mode enabled (`debug=True`) | Exposes an interactive in-browser debugger that can allow code execution | `debug=False` |
| 7 | No uniqueness check on usernames | Duplicate accounts possible, unpredictable login behavior | `UNIQUE` constraint on the `username` column |

## How to Run

```bash
pip install -r requirements.txt
python fixed_app.py
```

Then open `http://127.0.0.1:5000` in your browser.

> ⚠️ `vulnerable_app.py` is for educational/demo purposes only. Do not deploy it anywhere public — it is intentionally insecure.

## Disclaimer

This project was built as part of a cybersecurity internship task to practice identifying and remediating common web application vulnerabilities (OWASP-style issues: SQL Injection, XSS, insecure secrets management, information disclosure).
