from flask import Flask, render_template, request, redirect, session, send_from_directory
from auth import verify_user
from risk_engine import calculate_risk
from otp_service import generate_otp, verify_otp
from database import get_db, log_attempt
import os
import webbrowser
from werkzeug.utils import secure_filename
from database import get_db, log_attempt, init_db

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ==============================
# FILE UPLOAD CONFIG
# ==============================
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ==============================
# MAIN LOGIN (AUTO ROLE DETECTION)
# ==============================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        ip = request.remote_addr
        device = request.headers.get("User-Agent")

        # 🌍 Simulated Location Detection
        if username == "alice":
            location = "Canada"
            ip = "192.168.1.100"
        elif username == "admin":
            location = "India"
        else:
            location = "India"

        user = verify_user(username, password)

        # ❌ Invalid credentials
        if not user:
            log_attempt(username, ip, device, location, 80, "Failed - Wrong Password")
            return render_template("login.html",
                                   error="Invalid Credentials")

        role = user["role"]

        # 🔥 Calculate Risk
        risk = calculate_risk(ip, device, location, username)

        # 🎯 Force OTP for user accounts (demo purpose)
        if role == "user":
            risk = 50   # Always medium risk

        # 🟢 LOW RISK
        if risk <= 30:
            session["user"] = username
            session["role"] = role

            log_attempt(username, ip, device, location, risk, "Success")

            if role == "admin":
                return redirect("/dashboard")
            else:
                return redirect("/vault")

        # 🟡 MEDIUM RISK → OTP
        elif risk <= 60:

            generate_otp(username)

            session["otp_user"] = username
            session["role"] = role
            session["risk"] = risk
            session["ip"] = ip
            session["device"] = device
            session["location"] = location
            session["otp_attempts"] = 0

            return redirect("/otp")

        # 🔴 HIGH RISK
        else:
            log_attempt(username, ip, device, location, risk, "Blocked - High Risk")
            return render_template("login.html",
                                   error="High Risk Login Blocked")

    return render_template("login.html")


# ==============================
# OTP ROUTE (FIXED)
# ==============================
@app.route("/otp", methods=["GET", "POST"])
def otp():

    if "otp_user" not in session:
        return redirect("/")

    username = session.get("otp_user")
    role = session.get("role")

    if request.method == "POST":

        entered_otp = request.form.get("otp")

        # ✅ Correct OTP
        if verify_otp(username, entered_otp):

            session["user"] = username

            # Log successful OTP verification
            log_attempt(
                username,
                session.get("ip"),
                session.get("device"),
                session.get("location"),
                session.get("risk"),
                "OTP Verified"
            )

            # Clear OTP session data
            session.pop("otp_user", None)
            session.pop("otp_attempts", None)

            if role == "admin":
                return redirect("/dashboard")
            else:
                return redirect("/vault")

        # ❌ Wrong OTP
        session["otp_attempts"] = session.get("otp_attempts", 0) + 1
        attempts_left = 3 - session["otp_attempts"]

        # 🚫 Block user after 3 wrong attempts
        if session["otp_attempts"] >= 3:
            # Log the blocked attempt
            log_attempt(
                username,
                session.get("ip"),
                session.get("device"),
                session.get("location"),
                session.get("risk"),
                "Blocked - Too Many OTP Attempts"
            )

            # Clear session to force full re-login
            session.clear()

            return render_template(
                "login.html",
                error="Your account is temporarily blocked due to 3 wrong OTP attempts."
            )

        return render_template(
            "otp.html",
            error=f"Invalid OTP! Attempts left: {attempts_left}"
        )

    return render_template("otp.html")

# ==============================
# ADMIN DASHBOARD
# ==============================
@app.route("/dashboard")
def dashboard():

    if "user" not in session or session.get("role") != "admin":
        return redirect("/")

    conn = get_db()
    c = conn.cursor()
    logs = c.execute("SELECT * FROM logs").fetchall()
    conn.close()

    return render_template("dashboard.html", logs=logs)


# ==============================
# USER VAULT
# ==============================
@app.route("/vault", methods=["GET", "POST"])
def vault():

    if "user" not in session or session.get("role") != "user":
        return redirect("/")

    username = session.get("user")

    conn = get_db()
    c = conn.cursor()

    # Upload file
    if request.method == "POST":
        file = request.files.get("file")

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

            c.execute(
                "INSERT INTO vault (username, filename) VALUES (?, ?)",
                (username, filename)
            )
            conn.commit()

    files = c.execute(
        "SELECT * FROM vault WHERE username=?",
        (username,)
    ).fetchall()

    conn.close()

    return render_template("vault.html", files=files)


# ==============================
# DOWNLOAD FILE
# ==============================
@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)
# ==============================
# DELETE FILE
# ==============================
@app.route("/delete/<int:file_id>")
def delete_file(file_id):

    if "user" not in session or session.get("role") != "user":
        return redirect("/")

    username = session["user"]

    conn = get_db()
    c = conn.cursor()

    # Get file info (only if belongs to this user)
    file = c.execute("SELECT * FROM vault WHERE id=? AND username=?",
                     (file_id, username)).fetchone()

    if file:
        filename = file[2]

        # Delete file from folder
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        if os.path.exists(filepath):
            os.remove(filepath)

        # Delete from database
        c.execute("DELETE FROM vault WHERE id=?", (file_id,))
        conn.commit()

    conn.close()

    return redirect("/vault")


# ==============================
# LOGOUT
# ==============================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ==============================
# RUN APP
# ==============================
if __name__ == "__main__":
    init_db()   # 🔥 ADD THIS LINE
    app.run(debug=True)
   