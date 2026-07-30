import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os, secrets
from datetime import datetime
from flask import abort

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, g
)
from jinja2 import Environment, FileSystemLoader
from functools import wraps
from auth import register as auth_register, login as auth_login, logout, delete_account
from blogs import home, create_blog, blog_detail, delete_blog

app = Flask(__name__, template_folder="Pages", static_folder="Pages", static_url_path="/static")
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

app.jinja_env.autoescape = True

def get_csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_hex(16)
        session["csrf_token"] = token
    return token

USERS_DB = "users.db"
BLOG_DB = "blog.db"
LOGS_DB = "logs.db"

def verify_csrf():
    token_form = request.form.get("csrf_token")
    token_session = session.get("csrf_token")
    if not token_form or token_form != token_session:
        abort(400) 

def get_users_db():
    db = getattr(g, "_users_db", None)
    if db is None:
        db = g._users_db = sqlite3.connect(USERS_DB)
        db.row_factory = sqlite3.Row
    return db

def get_blog_db():
    db = getattr(g, "_blog_db", None)
    if db is None:
        db = g._blog_db = sqlite3.connect(BLOG_DB)
        db.row_factory = sqlite3.Row
    return db

def get_logs_db():
    db = getattr(g, "_logs_db", None)
    if db is None:
        db = g._logs_db = sqlite3.connect(LOGS_DB)
        db.row_factory = sqlite3.Row
    return db

def log_action(action, username, details="", status="SUCCESS", ip_address=""):
    """Log user actions to the logs database"""
    db = get_logs_db()
    try:
        db.execute(
            "INSERT INTO activity_log (timestamp, username, action, details, status, ip_address) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (datetime.now().isoformat(), username or "anonymous", action, details, status, ip_address or request.remote_addr)
        )
        db.commit()
    except Exception as e:
        print(f"Error logging action: {e}")

@app.context_processor
def inject_csrf_token():
    return {"csrf_token": get_csrf_token()}

@app.teardown_appcontext
def close_dbs(exception):
    db = getattr(g, "_users_db", None)
    if db is not None:
        db.close()
    db = getattr(g, "_blog_db", None)
    if db is not None:
        db.close()
    db = getattr(g, "_logs_db", None)
    if db is not None:
        db.close()

def inject_deps(*deps):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            return f(*deps, *args, **kwargs)
        return decorated_function
    return decorator

# login, register routes
@app.route("/register", methods=["GET", "POST"])
@inject_deps(get_users_db, verify_csrf, log_action)
def register(*args, **kwargs):
    return auth_register(*args, **kwargs)

@app.route("/login", methods=["GET", "POST"])
@inject_deps(get_users_db, verify_csrf, log_action)
def login_route(*args, **kwargs):
    return auth_login(*args, **kwargs)

@app.route("/logout")
@inject_deps(log_action)
def logout_route(*args, **kwargs):
    return logout(*args, **kwargs)

@app.route("/delete-account", methods=["POST"])
@inject_deps(get_users_db, get_blog_db, verify_csrf, log_action)
def delete_account_route(*args, **kwargs):
    return delete_account(*args, **kwargs)

#blog routes
@app.route("/")
@inject_deps(get_blog_db)
def home_route(*args, **kwargs):
    return home(*args, **kwargs)

@app.route("/blogs/create", methods=["GET", "POST"])
@inject_deps(get_blog_db, verify_csrf, log_action)
def create_blog_route(*args, **kwargs):
    return create_blog(*args, **kwargs)

@app.route("/blogs/<int:blog_id>")
def blog_detail_route(blog_id):
    return blog_detail(blog_id, get_blog_db, log_action)

@app.route("/blogs/<int:blog_id>/delete", methods=["POST"])
def delete_blog_route(blog_id):
    return delete_blog(blog_id, get_blog_db, verify_csrf, log_action)

@app.route("/admin/logs")
def admin_logs():
    """Admin-only view of activity logs"""
    is_admin = session.get("is_admin", 0)
    
    if not is_admin:
        return "Unauthorized: Admin access required", 403
    
    db = get_logs_db()
    logs = db.execute(
        "SELECT * FROM activity_log ORDER BY timestamp DESC LIMIT 500"
    ).fetchall()
    
    log_action("VIEW_LOGS", session.get("username"), "Accessed admin logs page", "SUCCESS")
    
    return render_template("admin_logs.html", logs=logs, is_admin=is_admin)

if __name__ == "__main__": 
    app.run(debug=True)
