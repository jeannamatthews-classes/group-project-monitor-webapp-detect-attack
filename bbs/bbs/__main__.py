from flask import make_response
from flask import Flask, render_template, request, redirect
import bbs.kafka as kafka
import bbs.posts as posts
import bbs.users as users
import logging
from bbs.db import init_db
from os import getenv

# vulnerability fix flags go here
secure_auth = getenv("SECURE_AUTH").upper() == "TRUE"
fix_sqli = getenv("FIX_SQLI").upper() == "TRUE"

import logging  # ADDED: provides Python's logging tools
import os  # ADDED: creates the log directory if it doesn't exist
from logging.handlers import RotatingFileHandler  # ADDED: writes logs to a file and limits its size

db = init_db()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)


os.makedirs("/var/log/bbs", exist_ok=True)  # ADDED: ensures the container's log directory exists

file_handler = RotatingFileHandler(  # ADDED: sends app log entries to a file
    "/var/log/bbs/app.log",  # ADDED: log file path inside the container
    maxBytes=1_000_000,  # ADDED: starts a new log file after about 1 MB
    backupCount=3,  # ADDED: keeps up to 3 older log files
)  # ADDED: closes the file-handler setup
file_handler.setFormatter(logging.Formatter(  # ADDED: sets the format for each log line
    "%(asctime)s %(levelname)s %(message)s"  # ADDED: includes timestamp, severity, and message
))  # ADDED: closes the formatter setup
file_handler.setLevel(logging.INFO)  # ADDED: records INFO-level events and more severe ones

app.logger.addHandler(file_handler)  # ADDED: connects the file handler to Flask's logger
app.logger.setLevel(logging.INFO)  # ADDED: allows INFO-level events through Flask's logger

#app.logger.info("monitoring test")  # ADDED TEMPORARILY: writes a test line; remove after confirming the file appears

@app.route("/")
def main_page():
    p = posts.get_posts(db)
    u = users.validate_user_cookie(request,db,secure_auth)
    return render_template("home.html", posts=p, user=u)

@app.route("/login")
def login_page():
    user = request.args.get("user")
    paswd = request.args.get("paswd")
    if user is not None and paswd is not None:

        paswd = request.args.get("paswd")
        if user is not None and paswd is not None:
            if users.check_auth(user, paswd, db, secure_auth):
                app.logger.info("Authentication succeeded")
                r = make_response(redirect("/"))
                r.set_cookie(
                    "username",
                    user,
                    httponly=True,
                    secure=secure_auth,
                    samesite="Lax",
                )
                return r
            else:
                app.logger.warning("Authentication failed")
                return render_template("login.html", try_again=True, secure=secure_auth)
        else:
            return render_template("login.html", try_again=False, secure=secure_auth)


@app.route("/logout")
def logout_page():
    r = make_response(redirect("/"))
    r.delete_cookie("username")
    r.delete_cookie("password")
    return r

@app.route("/enroll")
def enroll_page():
    user = request.args.get("user")
    paswd = request.args.get("paswd")
    if user is not None and paswd is not None:
        if users.create_user(user,paswd,db):
            r = make_response(redirect("/"))
            r.set_cookie("username",user)
            if secure_auth:
                paswd = users.make_valid_cookie(paswd)
            r.set_cookie("password",paswd)
            return r
        else:
            # If name is already in use
            return render_template("enroll.html", try_again = True, secure = secure_auth)
    else:
        return render_template("enroll.html", try_again = False, secure = secure_auth)

@app.route("/post")
def post_page():
    content = request.args.get("content")
    if content is not None:
        user = users.validate_user_cookie(request,db,secure_auth)
        if user is None:
            return redirect("/login")

        if fix_sqli:
            posts.create_post_safe(user,content,db)
        else:
            posts.create_post(user, content, db)

        kafka.send_post(user, content)
        return redirect("/")
    else:
        return render_template("post.html")

app.run(host="0.0.0.0",port=5000)