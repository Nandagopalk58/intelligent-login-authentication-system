import random
import smtplib
from email.mime.text import MIMEText
from database import get_db


# ==============================
# GENERATE OTP + SEND EMAIL
# ==============================
def generate_otp(username):

    otp = str(random.randint(100000, 999999))

    conn = get_db()
    c = conn.cursor()

    # Save OTP in database
    c.execute("UPDATE users SET otp=? WHERE username=?", (otp, username))

    # Get user email
    user = c.execute("SELECT email FROM users WHERE username=?", (username,))
    user_data = user.fetchone()

    conn.commit()
    conn.close()

    if user_data and user_data[0]:
        send_email(user_data[0], otp)

    return otp


# ==============================
# VERIFY OTP
# ==============================
def verify_otp(username, entered_otp):

    conn = get_db()
    c = conn.cursor()

    user = c.execute("SELECT otp FROM users WHERE username=?", (username,))
    data = user.fetchone()

    if data and data[0] == entered_otp:

        # Clear OTP after successful verification
        c.execute("UPDATE users SET otp=NULL WHERE username=?", (username,))
        conn.commit()
        conn.close()
        return True

    conn.close()
    return False


# ==============================
# SEND EMAIL FUNCTION
# ==============================
def send_email(to_email, otp):

    sender_email = "nandagopalk07@gmail.com"
    sender_password = "sgnuqqdlxnygdcry"   # Use Gmail App Password

    subject = "Your OTP - Intelligent Login System"
    body = f"""
Hello,

Your One-Time Password (OTP) is: {otp}

This OTP is required to complete your login.

If you did not request this, please ignore this email.

Regards,
Intelligent Login Security System
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        print("✅ OTP sent to email:", to_email)
    except Exception as e:
        print("❌ Error sending email:", e)