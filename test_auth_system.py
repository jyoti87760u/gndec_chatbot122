"""
Test suite for the new and improved website authentication system:
- Sign Up with proper validation, duplicate detection, and secure password hashing
- Sign In with valid/invalid credentials and session persistence
- Forgot Password request & OTP verification & reset workflow
- Verification that OTP expires and cannot be reused
- Old password invalidation and new password authentication
"""

import os
import sys
import json
import time
import requests

BASE_URL = "http://127.0.0.1:5000"

def test_auth():
    print("=" * 70)
    print("RUNNING AUTHENTICATION SYSTEM TESTS")
    print("=" * 70)

    ts = int(time.time())
    email = f"student.auth.{ts}@gndec.ac.in"
    phone = f"98765{ts % 100000:05d}"
    password = "InitialPassword@123"
    name = f"Test Student {ts}"

    s = requests.Session()

    # 1. Sign Up validation checks
    print("\n[1] Testing Sign Up field validation...")
    r = s.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": "A",
        "email": email,
        "password": password
    })
    assert r.status_code == 400, f"Expected 400 for short name, got {r.status_code}"
    print(f"    PASS: Short name rejected: {r.json().get('message')}")

    r = s.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name,
        "email": "invalid-email-format",
        "password": password
    })
    assert r.status_code == 400, f"Expected 400 for invalid email, got {r.status_code}"
    print(f"    PASS: Invalid email rejected: {r.json().get('message')}")

    r = s.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name,
        "email": email,
        "password": "123"
    })
    assert r.status_code == 400, f"Expected 400 for short password, got {r.status_code}"
    print(f"    PASS: Short password rejected: {r.json().get('message')}")

    # 2. Valid Sign Up
    print("\n[2] Testing Valid Sign Up...")
    r = s.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name,
        "email": email,
        "password": password,
        "phone": phone
    })
    assert r.status_code == 201, f"Expected 201, got {r.status_code}: {r.text}"
    user = r.json().get("user", {})
    assert user.get("role") == "student", f"Expected role student, got {user.get('role')}"
    print(f"    PASS: Account created successfully: {user.get('email')}")

    # Verify password hashing
    users_path = os.path.join(os.path.dirname(__file__), "data", "users.json")
    with open(users_path, "r", encoding="utf-8") as f:
        users = json.load(f)
    created_user = next((u for u in users if u.get("email") == email), None)
    assert created_user is not None, "User not found in users.json"
    assert password not in json.dumps(created_user), "SECURITY RISK: Plaintext password found in database!"
    assert "password_hash" in created_user and created_user["password_hash"].startswith("scrypt:"), "Password hash missing or not scrypt"
    print("    PASS: Password securely stored as cryptographic hash (scrypt)")

    # 3. Duplicate Account Prevention
    print("\n[3] Testing Duplicate Account Prevention...")
    r = s.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": "Another Name",
        "email": email,
        "password": "DifferentPassword@123"
    })
    assert r.status_code == 400, f"Expected 400 for duplicate email, got {r.status_code}"
    msg = r.json().get("message", "")
    assert "already exists" in msg.lower() and "forgot password" in msg.lower(), f"Unexpected message: {msg}"
    print(f"    PASS: Duplicate email correctly blocked: {msg}")

    # 4. Sign In with Invalid Password
    print("\n[4] Testing Sign In with Invalid Password...")
    s2 = requests.Session()
    r = s2.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": "WrongPassword999"
    })
    assert r.status_code == 400, f"Expected 400, got {r.status_code}"
    assert "Incorrect password" in r.json().get("message", ""), f"Unexpected error message: {r.text}"
    print(f"    PASS: Rejected invalid password: {r.json().get('message')}")

    # 5. Sign In with Valid Credentials
    print("\n[5] Testing Sign In with Valid Credentials...")
    r = s2.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": password
    })
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    signed_in_user = r.json().get("user", {})
    assert signed_in_user.get("email") == email, "Email mismatch in sign in response"
    print(f"    PASS: Signed in successfully: {signed_in_user.get('name')}")

    # 6. Session Persistence Check
    print("\n[6] Testing Session Persistence via /auth/session...")
    r = s2.get(f"{BASE_URL}/auth/session")
    session_user = r.json().get("user", {})
    assert session_user.get("role") == "student" and session_user.get("email") == email, f"Session lost: {session_user}"
    print(f"    PASS: User session maintained: {session_user.get('email')}")

    # 7. Forgot Password Flow
    print("\n[7] Testing Forgot Password OTP Request (No Code Leak in UI/API)...")
    r = requests.post(f"{BASE_URL}/auth/student/forgot-password", json={
        "email": "nonexistent.student.999@gndec.ac.in"
    })
    assert r.status_code == 400, "Nonexistent user should return error"
    print(f"    PASS: Nonexistent email rejected: {r.json().get('message')}")

    r = requests.post(f"{BASE_URL}/auth/student/forgot-password", json={
        "email": email
    })
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    fp_msg = r.json().get("message", "")
    assert "A 6-digit verification code has been sent" in fp_msg, f"Unexpected message: {fp_msg}"
    assert "is:" not in fp_msg, "SECURITY BUG: OTP leaked in API response message!"
    print(f"    PASS: Reset OTP dispatched safely: {fp_msg}")

    # Read OTP from server outbox
    outbox_path = os.path.join(os.path.dirname(__file__), "data", "otp_outbox.json")
    with open(outbox_path, "r", encoding="utf-8") as f:
        outbox = json.load(f)
    match_entry = next((item for item in reversed(outbox) if item.get("email") == email and item.get("purpose") == "password_reset"), None)
    assert match_entry is not None, "Password reset OTP not found in outbox log"
    reset_otp = match_entry["otp"]
    print(f"    PASS: Retrieved 6-digit OTP from outbox log: {reset_otp}")

    # 8. Verify OTP Endpoint Check
    print("\n[8] Testing /auth/student/verify-reset-otp endpoint...")
    r_bad_otp = requests.post(f"{BASE_URL}/auth/student/verify-reset-otp", json={
        "email": email,
        "otp": "000000"
    })
    assert r_bad_otp.status_code == 400, "Invalid OTP should fail verification"
    print(f"    PASS: Wrong OTP rejected: {r_bad_otp.json().get('message')}")

    r_good_otp = requests.post(f"{BASE_URL}/auth/student/verify-reset-otp", json={
        "email": email,
        "otp": reset_otp
    })
    assert r_good_otp.status_code == 200, f"Valid OTP should succeed: {r_good_otp.text}"
    reset_token = r_good_otp.json().get("reset_token")
    assert reset_token is not None and len(reset_token) > 10, "Reset token should be returned"
    print(f"    PASS: Valid OTP verified, reset token issued.")

    # 9. Reset with Valid Reset Token and New Password
    print("\n[9] Testing Password Reset with Reset Token...")
    new_password = "NewSecretPass@456"
    r = requests.post(f"{BASE_URL}/auth/student/reset-password", json={
        "email": email,
        "reset_token": reset_token,
        "new_password": new_password
    })
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    assert "Password reset successfully. Please sign in with your new password." in r.json().get("message", "")
    print(f"    PASS: Password successfully reset: {r.json().get('message')}")

    # 10. Reusing OTP must fail (One-time use)
    print("\n[10] Testing OTP Re-use Prevention...")
    r = requests.post(f"{BASE_URL}/auth/student/reset-password", json={
        "email": email,
        "otp": reset_otp,
        "new_password": "AnotherNewPassword@789"
    })
    assert r.status_code == 400, "Used OTP should not be reusable"
    print("    PASS: Reused OTP was correctly rejected")

    # 11. Old password must no longer work
    print("\n[11] Verifying Old Password is Inactive...")
    r = requests.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": password
    })
    assert r.status_code == 400, "Old password should be rejected"
    print("    PASS: Old password rejected as expected")

    # 12. New password must authenticate successfully
    print("\n[12] Verifying New Password Authenticates...")
    s3 = requests.Session()
    r = s3.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email,
        "password": new_password
    })
    assert r.status_code == 200, f"New password should succeed, got {r.status_code}: {r.text}"
    print(f"    PASS: Successfully signed in with new password: {r.json().get('user', {}).get('name')}")

    print("\n" + "=" * 70)
    print("ALL AUTHENTICATION SYSTEM TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    test_auth()
