from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
from werkzeug.utils import secure_filename  #security for the create_meeting doc upload
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from datetime import time, datetime

DROP_IN_START = time(9, 0)
DROP_IN_END = time(17, 0)

#creates Flask app
app = Flask(__name__)

#Flask app configurations
app.secret_key = "python_flaskers"
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"

#creates the db instance and connects to Flask app
db = SQLAlchemy(app)

#db models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    student_id = db.Column(db.String(50), unique=True, nullable=False)
    date_of_birth = db.Column(db.String(10))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Tutors(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tutor_name = db.Column(db.String(90), nullable=False)
    office = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(110), unique=True, nullable=False)


class Meeting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    tutor_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, default=datetime.now)
    files = db.relationship("MeetingFile", backref="meeting", cascade="all, delete-orphan")

class MeetingFile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey("meeting.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.String(255), nullable=False)

#hardcoding tutor details
TUTOR_DATA = [
    ("John Doe", "Newcastle", "john.doe@uni.ac.uk"),
    ("Jill Don", "Newcastle", "jill.don@uni.ac.uk"),
    ("Peter Pan", "London", "peter.pan@uni.ac.uk"),
    ("Sarah Wally", "Sunderland", "sarah.wally@uni.ac.uk"),
]

def seed_tutors():
    for name, office, email in TUTOR_DATA:
        if not Tutors.query.filter_by(email=email).first():
            db.session.add(Tutors(tutor_name=name, office=office, email=email))
    db.session.commit()

#create db table
with app.app_context():
    db.create_all()
    seed_tutors()

#function to create notifications
def notify(user_id, message):
    db.session.add(Notification(user_id=user_id, message=message))
    db.session.commit()

#routes and application logic
@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session["user_id"] = user.id
            notify(user.id, "You logged in.")
            return redirect(url_for("meeting"))

        return render_template("login.html", error="Invalid email or password")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/create-meeting", methods=["GET", "POST"])
def create_meeting():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    all_tutors = Tutors.query.order_by(Tutors.tutor_name).all()

    if request.method == "POST":
        meeting = Meeting(
            title=request.form["meeting_title"],
            tutor_name=request.form["tutor_name"],
            description=request.form["meeting_description"],
            created_by=session["user_id"],
        )
        db.session.add(meeting)
        db.session.flush()   # gives meeting.id a value, without saving for good yet

        for file in request.files.getlist("files"):
            if file and file.filename:
                stored_name = f"{meeting.id}_{secure_filename(file.filename)}"
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], stored_name))
                db.session.add(MeetingFile(meeting_id=meeting.id, filename=stored_name))

        db.session.commit()
        notify(session["user_id"], f"You booked a meeting: {meeting.title}")

        flash("Meeting successfully created!", "success")
        return redirect(url_for("meeting"))
    return render_template("create-meeting.html", tutors = all_tutors)

@app.route("/meetings")
def meeting():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    meetings = Meeting.query.filter_by(created_by=session["user_id"]).order_by(Meeting.created_at.desc()).all()
    return render_template("meetings.html", meetings=meetings)

@app.route("/notifications")
def notifications():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    items = Notification.query.filter_by(user_id=session["user_id"]).order_by(Notification.id.desc()).all()
    return render_template("notifications.html", notifications=items)

@app.route("/password-reset", methods=["GET", "POST"])
def password_reset():
    if request.method == "POST":
        email = request.form["username"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            return render_template("password-reset.html", error="Passwords don't match")

        user = User.query.filter_by(email=email).first()
        if user is None:
            return render_template("password-reset.html", error="No account found with that email")

        user.password_hash = generate_password_hash(new_password) #db update
        db.session.commit()

        flash("Password updated! You can now log in.")
        return redirect(url_for("login"))
    return render_template("password-reset.html")

@app.route("/profile")
def profile():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))
    user = db.session.get(User, session["user_id"])
    return render_template("profile.html", user=user)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        student_id = request.form["student_id"]
        date_of_birth = request.form["date_of_birth"]
        email = request.form["email"]
        password = request.form["password"]

        if User.query.filter_by(email=email).first():
            return render_template("register.html", error="That email is already registered")
        if User.query.filter_by(student_id=student_id).first():
            return render_template("register.html", error="That student ID is already registered")

        
        user = User(
            name=name,
            student_id=student_id,
            date_of_birth=date_of_birth,
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.commit()

        flash("Account created! You can now log in.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/tutor-profile/<int:tutor_id>")
def tutor_profile(tutor_id):
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))
    tutor = Tutors.query.get_or_404(tutor_id)
    return render_template("tutor-profile.html", tutor=tutor,
                           drop_in_start=DROP_IN_START, drop_in_end=DROP_IN_END)

@app.route("/tutors")
def tutors():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))
    all_tutors = Tutors.query.all()
    return render_template("tutors.html", tutors=all_tutors)

if __name__ == "__main__":
    app.run(debug=True)



