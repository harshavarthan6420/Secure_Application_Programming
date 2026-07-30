import sqlite3
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, g
)

app = Flask(__name__, template_folder="Pages", static_folder="Pages", static_url_path="")
app.secret_key = "change_this_secret_key"

USERS_DB = "users.db"
BLOG_DB = "blog.db"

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

@app.teardown_appcontext
def close_dbs(exception):
    db = getattr(g, "_users_db", None)
    if db is not None:
        db.close()
    db = getattr(g, "_blog_db", None)
    if db is not None:
        db.close()

# login,register routes
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        display_name = request.form["display_name"]
        password = request.form["password"] 

        db = get_users_db()
        db.execute(
            "INSERT INTO users (username, display_name, password) VALUES (?, ?, ?)",
            (username, display_name, password),
        )
        db.commit()
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_users_db()
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        user = db.execute(query).fetchone()

        if user:
            session["username"] = user["username"]
            session["display_name"] = user["display_name"]
            return redirect(url_for("home"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# Blogs
@app.route("/")
def home():
    db = get_blog_db()
    blogs = db.execute(
        "SELECT id, username, display_name, title, content FROM posts ORDER BY id DESC"
    ).fetchall()
    return render_template("index.html", blogs=blogs)

@app.route("/posts/create", methods=["GET", "POST"])
def create_blog():
    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        username = session["username"]
        display_name = session["display_name"]

        db = get_blog_db()
        db.execute(
            "INSERT INTO posts (username, display_name, title, content) "
            "VALUES (?, ?, ?, ?)",
            (username, display_name, title, content),
        )
        db.commit()
        return redirect(url_for("home"))

    return render_template("createBlog.html")

@app.route("/posts/<int:post_id>")
def blog_detail(post_id):
    db = get_blog_db()
    blog = db.execute(
        "SELECT id, username, display_name, title, content FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()


    return render_template("blog.html", blog=blog)

@app.route("/posts/<int:post_id>/delete", methods=["POST"])
def delete_blog(post_id):
    if "username" not in session:
        return redirect(url_for("login"))

    db = get_blog_db()
    blog = db.execute(
        "SELECT username FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()

    if blog is None:
        return "Post not found", 404

    if blog["username"] != session["username"]:
        return "Unauthorized: only the post owner can delete", 403

    db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    db.commit()
    return redirect(url_for("home"))

if __name__ == "__main__": 
    app.run(debug=True)