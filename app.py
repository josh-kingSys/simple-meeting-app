from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.secret_key = "python_flaskers"
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        print(username, password)
        return redirect(url_for("meeting"))    
    return render_template("index.html")

@app.route("/create-meeting", methods=["GET", "POST"])
def create_meeting():
    if request.method == "POST":
        title = request.form["meeting_title"]
        tutor = request.form["tutor_name"]
        description = request.form["meeting_description"]

        for file in request.files.getlist("files"):
            if file and file.filename:
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        print(title, tutor, description)
        flash("Meeting successfully created!")
        return redirect(url_for("meeting"))
    return render_template("create-meeting.html")

@app.route("/meetings")
def meeting():
    return render_template("meetings.html")

@app.route("/notifications")
def notifications():
    return render_template("notifications.html")

@app.route("/password-reset", methods=["GET", "POST"])
def password_reset():
    if request.method == "POST":
        username = request.form["username"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            return render_template("password-reset.html", error="Passwords don't match")

        print(username, new_password)
        return redirect(url_for("login"))
    return render_template("password-reset.html")
@app.route("/profile")
def profile():
    return render_template("profile.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/tutor-profile")
def tutor_profile():
    return render_template("tutor-profile.html")

@app.route("/tutors")
def tutors():
    return render_template("tutors.html")

if __name__ == "__main__":
    app.run(debug=True)