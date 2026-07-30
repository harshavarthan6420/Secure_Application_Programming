from flask import render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

def register(get_users_db, verify_csrf, log_action):
    error = None
    if request.method == "POST":
        verify_csrf()
        username = request.form["username"]
        display_name = request.form["display_name"]
        password = request.form["password"]
        password_hash = generate_password_hash(password)

        db = get_users_db()
        
        existing_user = db.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        
        if existing_user:
            error = "Username already exists. Please choose a different one."
            log_action("REGISTER_ATTEMPT", username, "Duplicate username attempted", "FAILED")
        else:
            try:
                db.execute(
                    "INSERT INTO users (username, display_name, password) VALUES (?, ?, ?)",
                    (username, display_name, password_hash),
                )
                db.commit()
                log_action("REGISTER", username, f"User registered with display name: {display_name}", "SUCCESS")
                return redirect(url_for("login_route"))
            except sqlite3.IntegrityError:
                error = "Registration failed. Please try again."
                log_action("REGISTER_ATTEMPT", username, "Registration integrity error", "FAILED")

    return render_template("register.html", error=error)

def login(get_users_db, verify_csrf, log_action):
    if request.method == "POST":
        verify_csrf()
        username = request.form["username"]
        password = request.form["password"]

        db = get_users_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user and check_password_hash(user["password"], password):
            session["username"] = user["username"]
            session["display_name"] = user["display_name"]
            try:
                session["is_admin"] = int(user["is_admin"])
            except (KeyError, TypeError):
                session["is_admin"] = 0
            log_action("LOGIN", username, "User logged in successfully", "SUCCESS")
            return redirect(url_for("home_route"))
        else:
            log_action("LOGIN_ATTEMPT", username, "Failed login attempt", "FAILED")

    return render_template("login.html")

def logout(log_action):
    username = session.get("username", "anonymous")
    log_action("LOGOUT", username, "User logged out", "SUCCESS")
    session.clear()
    return redirect(url_for("home_route"))

def delete_account(get_users_db, get_blog_db, verify_csrf, log_action):
    if "username" not in session:
        return redirect(url_for("login_route"))
    
    verify_csrf()
    username = session["username"]
    
    blog_db = get_blog_db()
    blog_db.execute("DELETE FROM posts WHERE username = ?", (username,))
    blog_db.commit()
    
    db = get_users_db()
    db.execute("DELETE FROM users WHERE username = ?", (username,))
    db.commit()
    
    log_action("DELETE_ACCOUNT", username, "User deleted their account", "SUCCESS")
    
    session.clear()
    return redirect(url_for("home_route"))
