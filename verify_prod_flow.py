import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def test_full_auth_production_flow():
    ts = int(time.time())
    email = f"prod.flow.{ts}@gndec.ac.in"
    password = "MySecurePassword@123"
    name = f"Production Test User {ts}"

    # 1. Sign Up
    print("\n--- 1. Testing Sign Up ---")
    r = requests.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name,
        "email": email,
        "password": password
    })
    assert r.status_code == 201, f"Expected 201, got {r.status_code}: {r.text}"
    print("PASS: Account registered successfully.")

    # Duplicate check
    r = requests.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name,
        "email": email,
        "password": password
    })
    assert r.status_code == 400
    expected_dup_msg = "An account with this email already exists. Please Sign In or use Forgot Password."
    assert r.json().get("message") == expected_dup_msg, f"Got: {r.json().get('message')}"
    print(f"PASS: Duplicate prevention exact message: {r.json().get('message')}")

    # 2. Sign In
    print("\n--- 2. Testing Sign In ---")
    # Invalid password
    r = requests.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": "WrongPassword@999"
    })
    assert r.status_code == 400
    print(f"PASS: Incorrect password rejected: {r.json().get('message')}")

    # Valid password
    s = requests.Session()
    r = s.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": password
    })
    assert r.status_code == 200
    print(f"PASS: Signed in successfully: {r.json().get('user', {}).get('name')}")

    # 3. Forgot Password (Request OTP)
    print("\n--- 3. Testing Forgot Password (OTP Generation) ---")
    r = requests.post(f"{BASE_URL}/auth/student/forgot-password", json={
        "email": email
    })
    assert r.status_code == 200
    expected_fp_msg = "A 6-digit verification code has been sent to your registered email."
    assert r.json().get("message") == expected_fp_msg, f"Got: {r.json().get('message')}"
    import re
    # Security check: 6-digit OTP must not appear anywhere in JSON or message
    for val in r.json().values():
        assert not re.search(r"\b\d{6}\b", str(val)), f"6-Digit OTP leaked in response: {val}"
    print(f"PASS: Confirmation message is strictly: {expected_fp_msg}")
    print("PASS: No OTP leaked in API response!")

    # Read OTP from outbox log (server-side only)
    with open("data/otp_outbox.json", "r", encoding="utf-8") as f:
        outbox = json.load(f)
    match_entry = next((item for item in reversed(outbox) if item.get("email") == email and item.get("purpose") == "password_reset"), None)
    assert match_entry is not None
    otp = match_entry["otp"]
    print(f"PASS: Server recorded OTP in outbox: {otp}")

    # 4. Verify OTP
    print("\n--- 4. Testing Verify OTP ---")
    # Wrong OTP
    r = requests.post(f"{BASE_URL}/auth/student/verify-reset-otp", json={
        "email": email,
        "otp": "111111"
    })
    assert r.status_code == 400
    assert r.json().get("message") == "Invalid verification code. Please try again."
    print(f"PASS: Incorrect OTP rejected: {r.json().get('message')}")

    # Right OTP
    r = requests.post(f"{BASE_URL}/auth/student/verify-reset-otp", json={
        "email": email,
        "otp": otp
    })
    assert r.status_code == 200
    reset_token = r.json().get("reset_token")
    assert reset_token is not None and len(reset_token) > 20
    print(f"PASS: Valid OTP verified, reset_token obtained: {reset_token[:10]}...")

    # 5. Reset Password
    print("\n--- 5. Testing Reset Password ---")
    new_password = "BrandNewPassword@2026"
    r = requests.post(f"{BASE_URL}/auth/student/reset-password", json={
        "email": email,
        "reset_token": reset_token,
        "new_password": new_password
    })
    assert r.status_code == 200
    expected_reset_msg = "Password reset successfully. Please sign in with your new password."
    assert r.json().get("message") == expected_reset_msg, f"Got: {r.json().get('message')}"
    print(f"PASS: Password reset message is strictly: {expected_reset_msg}")

    # Verify reset_token is single-use and cannot be reused
    r = requests.post(f"{BASE_URL}/auth/student/reset-password", json={
        "email": email,
        "reset_token": reset_token,
        "new_password": "AnotherAttempt@123"
    })
    assert r.status_code == 400
    print("PASS: Token cannot be reused (single-use verified)")

    # 6. After Reset Authentication
    print("\n--- 6. Testing Authentication with New Password ---")
    # Old password fails
    r = requests.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": password
    })
    assert r.status_code == 400
    print("PASS: Old password rejected as invalid")

    # New password succeeds
    s2 = requests.Session()
    r = s2.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": new_password
    })
    assert r.status_code == 200
    print(f"PASS: Successfully authenticated with new password: {r.json().get('user', {}).get('email')}")

    print("\n" + "=" * 60)
    print("FULL PRODUCTION AUTHENTICATION FLOW VERIFIED 100%!")
    print("=" * 60)

if __name__ == "__main__":
    test_full_auth_production_flow()
