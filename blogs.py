from flask import render_template, request, redirect, url_for, session, abort

def home(get_blog_db):
    db = get_blog_db()
    blogs = db.execute(
        "SELECT id, username, display_name, title FROM posts ORDER BY id DESC"
    ).fetchall()
    return render_template("index.html", blogs=blogs)

def create_blog(get_blog_db, verify_csrf, log_action):
    if "username" not in session:
        return redirect(url_for("login_route"))

    if request.method == "POST":
        verify_csrf()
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
        log_action("CREATE_BLOG", username, f"Blog created with title: {title}", "SUCCESS")
        return redirect(url_for("home_route"))

    return render_template("createBlog.html")

def blog_detail(post_id, get_blog_db, log_action):
    db = get_blog_db()
    blog = db.execute(
        "SELECT id, username, display_name, title, content FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()
    
    if session.get("username"):
        log_action("VIEW_BLOG", session.get("username"), f"Viewed blog ID: {post_id}", "SUCCESS")

    return render_template("blog.html", blog=blog)

def delete_blog(post_id, get_blog_db, verify_csrf, log_action):
    if "username" not in session:
        return redirect(url_for("login_route"))

    verify_csrf()
    db = get_blog_db()
    blog = db.execute(
        "SELECT username FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()

    if blog is None:
        log_action("DELETE_BLOG_ATTEMPT", session.get("username"), f"Attempted to delete non-existent blog ID: {post_id}", "FAILED")
        abort(404)

    is_owner = blog["username"] == session["username"]
    is_admin = bool(session.get("is_admin", 0))
    
    if not (is_owner or is_admin):
        log_action("DELETE_BLOG_ATTEMPT", session.get("username"), f"Unauthorized delete attempt on blog ID: {post_id}", "FAILED")
        abort(403)

    db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    db.commit()
    log_action("DELETE_BLOG", session.get("username"), f"Deleted blog ID: {post_id}", "SUCCESS")
    return redirect(url_for("home_route"))
