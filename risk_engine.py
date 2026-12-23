def calculate_risk(ip, device, location, username):
    # --- DEMO CONTROL LOGIC ---

    if username == "alice":
        return 45   # Medium risk → OTP

    if username == "bob":
        return 75   # High risk → Blocked

    if username == "nandu,admin":
        return 20   # Low risk → Direct login

    # --- fallback (realistic logic) ---
    risk = 0

    if ip != "127.0.0.1":
        risk += 30

    if "Windows" not in device:
        risk += 30

    if location != "India":
        risk += 20
    if location != "Canada":
        risk += 20  

    return risk
