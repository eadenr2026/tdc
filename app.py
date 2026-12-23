import sqlite3

from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import init_db, find_user, club_clips, create_clip, DATABASE
from models import create_user, find_all_clips, votes, user_vote, user_clips, read_user_vote, find_clip_owner, delete_clip
from werkzeug.security import generate_password_hash, check_password_hash

import re
app = Flask(__name__)

app.secret_key = "temporary-dev-key-change-me"

init_db()
club_clips()
votes()

def get_id(url):
    return url.partition("?")[0].rstrip("/").rpartition("/")[2]

def make_embed_clip(url):
    clip_id = get_id(url)
    return f"https://clips.twitch.tv/embed?clip={clip_id}&parent=127.0.0.1"


# Route to TDC Home Page
@app.route("/")
def home():
    clips = find_all_clips()
    clips_with_embeds = []

    for clip in clips:
        clip_dict = dict(clip)
        clip_dict["embed_url"] = make_embed_clip(clip_dict["url"])
        clips_with_embeds.append(clip_dict)
    return render_template("index.html", clips=clips_with_embeds[:3])

# Route to About us Page
@app.route("/about_us", methods=["GET"])
def about_us():
    return render_template("about_us.html")

# Route to TDC Registration Page
@app.route("/register", methods=["GET", "POST"])
def registration():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        password_hash = generate_password_hash(password)

        create_user(username, password_hash)

        return render_template("index.html")
    else:
        return render_template("register.html")

# Route to TDC login Page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = find_user(username)

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("home"))
        else:
            return render_template("login.html")
    else:
        return render_template("login.html")

# URL profile logout
@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))

# Route to Profile Page
@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    else:
        my_vote = read_user_vote(session["user_id"])
        owner_vote = None
        if my_vote is not None:
            owner_vote = make_embed_clip(my_vote["url"])

        clips = user_clips(session["user_id"])
        clips_with_embeds = []

        for clip in clips:
            clip_dict = dict(clip)
            clip_dict["embed_url"] = make_embed_clip(clip_dict["url"])
            clips_with_embeds.append(clip_dict)

        return render_template("profile.html", clips=clips_with_embeds, owner_vote=owner_vote)


# Submit clips
@app.route("/submit", methods=["GET", "POST"])
def upload_clip():
    if "user_id" not in session:
        return redirect(url_for("login"))
    elif request.method == "POST":
        url = request.form["create_clip"]
        user_id = session["user_id"]

        if "twitch.tv" in url and "/clip/" in url:
            create_clip(user_id, url)
            return render_template("index.html")
        else:
            return render_template("submit.html")
    else:
        return render_template("submit.html")

# Tha Clipboard
@app.route("/clipboard", methods=["GET"])
def tha_clipboard():

    clips = find_all_clips()
    clips_with_embeds = []

    for clip in clips:
        clip_dict = dict(clip)
        clip_dict["embed_url"] = make_embed_clip(clip_dict["url"])
        clips_with_embeds.append(clip_dict)
    return render_template("clipboard.html", clips=clips_with_embeds)

# vote for a clip
@app.route("/vote/<int:clip_id>", methods=["POST"])
def vote(clip_id):
    if "user_id" not in session:
        return redirect(url_for("login"))
    try:
        user_vote(session["user_id"], clip_id)
        flash("Vote Counted!")
    except sqlite3.IntegrityError:
        flash("You already voted!")
    return redirect(url_for("tha_clipboard"))

@app.route("/clip/<int:clip_id>/delete", methods=["POST"])
def delete(clip_id):
    if "user_id" not in session:
        return redirect(url_for("profile"))

    owner = find_clip_owner(clip_id)
    asker = session["user_id"]
    if not owner or owner["user_id"] != asker:
        return redirect(url_for("login"))
    else:
        delete_clip(clip_id, session["user_id"])
        flash("Clip successfully deleted!")
        return redirect(url_for("profile"))



# Run App in Debug Mode
if __name__ == "__main__":
    app.run(debug=True)