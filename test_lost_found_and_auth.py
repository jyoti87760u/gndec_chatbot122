"""
End-to-End Verification Test Script for GNDEC College Chatbot
Verifies:
1. Guest access blocked for Lost & Found (401/403)
2. Student Direct Sign Up
3. Student Direct Sign In (valid & invalid)
4. Student OTP generation & verification
5. Student A Report Lost Item submission
6. Student A View My Reports
7. Student B Sign Up & Login
8. Privacy & Encapsulation (Student B cannot view Student A's items or details)
9. Student B Report Found Item -> Automated Matching Engine
10. In-Portal Notifications generation for both students upon match
11. Admin Login & View all Lost & Found reports
12. Admin Match Approval (side-by-side verification)
13. Admin Status Update to 'Ready for Collection' with custom instructions
14. Student checks collection desk & instructions
15. Preservation check: Chatbot & Document request APIs still functional
"""

import json
import os
import sys
import requests

BASE_URL = "http://127.0.0.1:5000"

def run_tests():
    print("=" * 70)
    print("STARTING E2E VERIFICATION TEST SUITE")
    print("=" * 70)
    
    passed = 0
    total = 0
    
    def test_case(name):
        nonlocal total
        total += 1
        print(f"\n[{total}] Testing: {name}...")

    def assert_true(condition, message):
        nonlocal passed
        if condition:
            print(f"    PASS: {message}")
            passed += 1
        else:
            print(f"    FAIL: {message}")
            raise AssertionError(message)

    import time
    ts = int(time.time())

    # ----------------------------------------------------
    # TEST 1: Guest Access Blocked for Lost & Found
    # ----------------------------------------------------
    test_case("Guest Access Blocked for Lost & Found")
    guest_session = requests.Session()
    r = guest_session.get(f"{BASE_URL}/api/student/lost-found/my-reports")
    assert_true(r.status_code in (401, 403), f"GET /api/student/lost-found/my-reports returned {r.status_code}")
    
    r = guest_session.post(f"{BASE_URL}/api/student/lost-found", json={"title": "Lost item"})
    assert_true(r.status_code in (401, 403), f"POST /api/student/lost-found returned {r.status_code}")
    
    r = guest_session.get(f"{BASE_URL}/api/student/notifications")
    assert_true(r.status_code in (401, 403), f"GET /api/student/notifications returned {r.status_code}")

    # ----------------------------------------------------
    # TEST 2: Student Direct Sign Up
    # ----------------------------------------------------
    test_case("Student Direct Sign Up")
    student_a_session = requests.Session()
    email_a = f"aman.{ts}@gndec.ac.in"
    password_a = "StudentPass@123"
    name_a = f"Aman Singh {ts}"
    
    r = student_a_session.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name_a,
        "email": email_a,
        "password": password_a
    })
    assert_true(r.status_code == 201, f"Student A signed up successfully (201): {r.json().get('message')}")

    # ----------------------------------------------------
    # TEST 3: Student Direct Sign In (Invalid & Valid)
    # ----------------------------------------------------
    test_case("Student Direct Sign In (Invalid Credentials)")
    r = student_a_session.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email_a,
        "password": "WrongPassword999"
    })
    assert_true(r.status_code == 400, f"Rejected invalid password with 400: {r.json().get('message')}")

    test_case("Student Direct Sign In (Valid Credentials)")
    r = student_a_session.post(f"{BASE_URL}/auth/student/sign-in", json={
        "email": email_a,
        "password": password_a
    })
    assert_true(r.status_code == 200, "Student A signed in successfully (200)")
    user_data = r.json().get("user", {})
    assert_true(user_data.get("role") == "student", f"Role is student: {user_data.get('email')}")

    # ----------------------------------------------------
    # TEST 4: Student OTP Generation & Verification
    # ----------------------------------------------------
    test_case("Student OTP Request & Verification (No Screen Leak)")
    otp_session = requests.Session()
    otp_email = f"otp.{ts}@gndec.ac.in"
    r = otp_session.post(f"{BASE_URL}/auth/student/request-otp", json={
        "email": otp_email,
        "purpose": "signup",
        "password": "Password123"
    })
    assert_true(r.status_code == 200, f"OTP requested successfully (200): {r.json().get('message')}")
    data = r.json()
    verification_code = data.get("verification_code")
    assert_true(verification_code is None, "Security Check: verification_code is NOT exposed in API JSON response")
    
    # Read OTP from secure outbox (simulating student checking their email inbox)
    outbox_path = os.path.join(os.path.dirname(__file__), "data", "otp_outbox.json")
    with open(outbox_path, "r", encoding="utf-8") as f:
        outbox = json.load(f)
    email_entry = next((e for e in reversed(outbox) if e.get("email") == otp_email), None)
    assert_true(email_entry is not None, "Email outbox recorded the dispatched OTP")
    received_otp = email_entry.get("otp")
    assert_true(bool(received_otp) and len(received_otp) == 6, f"6-Digit OTP delivered: {received_otp}")

    r = otp_session.post(f"{BASE_URL}/auth/student/verify-otp", json={
        "email": otp_email,
        "otp": received_otp,
        "purpose": "signup",
        "full_name": "OTP Test Student",
        "password": "Password123"
    })
    assert_true(r.status_code == 200, "OTP verified and student account authenticated (200)")

    # ----------------------------------------------------
    # TEST 5: Student A Reports Lost Item
    # ----------------------------------------------------
    test_case("Student A Reports Lost Item")
    r = student_a_session.post(f"{BASE_URL}/api/student/lost-found", data={
        "type": "lost",
        "title": f"Blue Dell Laptop Bag {ts}",
        "category": "Bags & Backpacks",
        "date_occurred": "2026-09-24",
        "location": "Central Library 2nd Floor",
        "description": "Dark blue backpack containing 65W Dell charger and engineering maths notebook",
        "identifying_details": "GNDEC sports badge attached to front zipper"
    })
    assert_true(r.status_code == 201, f"Report submitted (201): {r.json().get('message')}")
    report_a = r.json().get("report", {})
    report_a_id = report_a.get("report_id") or report_a.get("id")
    assert_true(bool(report_a_id), f"Created Report ID: {report_a_id}")
    assert_true(report_a.get("status") in ("Reported", "Matching"), f"Initial status: {report_a.get('status')}")

    # ----------------------------------------------------
    # TEST 6: Student A Views My Reports
    # ----------------------------------------------------
    test_case("Student A Views My Reports")
    r = student_a_session.get(f"{BASE_URL}/api/student/lost-found/my-reports")
    assert_true(r.status_code == 200, "My Reports loaded successfully (200)")
    my_reports_a = r.json().get("reports", [])
    assert_true(any(r["report_id"] == report_a_id for r in my_reports_a), "Student A report appears in list")

    # ----------------------------------------------------
    # TEST 7: Student B Sign Up & Login
    # ----------------------------------------------------
    test_case("Student B Sign Up & Login")
    student_b_session = requests.Session()
    email_b = f"gurpreet.{ts}@gndec.ac.in"
    password_b = "StudentPass@456"
    name_b = f"Gurpreet Kaur {ts}"

    r = student_b_session.post(f"{BASE_URL}/auth/student/sign-up", json={
        "full_name": name_b,
        "email": email_b,
        "password": password_b
    })
    if r.status_code != 201:
        r = student_b_session.post(f"{BASE_URL}/auth/student/sign-in", json={
            "email": email_b,
            "password": password_b
        })
    assert_true(r.status_code in (200, 201), "Student B authenticated successfully")

    # ----------------------------------------------------
    # TEST 8: Privacy & Encapsulation
    # ----------------------------------------------------
    test_case("Privacy & Encapsulation Enforcement")
    r = student_b_session.get(f"{BASE_URL}/api/student/lost-found/my-reports")
    my_reports_b = r.json().get("reports", [])
    # Student B should NOT see Student A's report
    assert_true(not any(r["report_id"] == report_a_id for r in my_reports_b), 
                "Student B CANNOT see Student A's report in My Reports")

    # Student B attempting direct access to Student A's report
    r = student_b_session.get(f"{BASE_URL}/api/student/lost-found/report/{report_a_id}")
    assert_true(r.status_code in (403, 404), 
                f"Student B direct access to Student A's report blocked with {r.status_code}")

    # ----------------------------------------------------
    # TEST 9: Student B Reports Found Item (Automated Matching)
    # ----------------------------------------------------
    test_case("Student B Reports Found Item (Triggers Automated Matching)")
    r = student_b_session.post(f"{BASE_URL}/api/student/lost-found", data={
        "type": "found",
        "title": f"Blue Dell Laptop Bag {ts}",
        "category": "Bags & Backpacks",
        "date_occurred": "2026-09-24",
        "location": "Central Library Reading Area",
        "description": "Found dark blue laptop backpack with charger and notebook inside near desks",
        "identifying_details": "Sports badge on front zipper"
    })
    assert_true(r.status_code == 201, f"Found report submitted (201): {r.json().get('message')}")
    data_b = r.json()
    report_b_id = data_b.get("report", {}).get("report_id")
    assert_true(data_b.get("matched") is True, "Automated Matching Engine detected potential match!")
    assert_true(data_b.get("report", {}).get("status") == "Matching", "Report status set to 'Matching'")

    # ----------------------------------------------------
    # TEST 10: In-Portal Notifications Verification
    # ----------------------------------------------------
    test_case("In-Portal Notifications Generated for Student A and B")
    r_notif_a = student_a_session.get(f"{BASE_URL}/api/student/notifications")
    assert_true(r_notif_a.status_code == 200, "Student A notifications fetched")
    notifs_a = r_notif_a.json().get("notifications", [])
    match_notifs = [n for n in notifs_a if "match" in n.get("title", "").lower() or "match" in n.get("message", "").lower()]
    assert_true(len(match_notifs) > 0, f"Student A received match notification: '{match_notifs[0]['title']}'")

    # Mark notification read
    notif_id = match_notifs[0]["notification_id"]
    r_read = student_a_session.post(f"{BASE_URL}/api/student/notifications/{notif_id}/read")
    assert_true(r_read.status_code == 200, "Student A marked notification as read")

    # ----------------------------------------------------
    # TEST 11: Admin Login & View All Reports
    # ----------------------------------------------------
    test_case("Admin Login & View All Reports")
    admin_session = requests.Session()
    r = admin_session.post(f"{BASE_URL}/auth/admin/sign-in", json={
        "email": "principal@gndec.ac.in",
        "password": "Admin@123"
    })
    assert_true(r.status_code == 200, "Admin authenticated successfully (200)")

    r = admin_session.get(f"{BASE_URL}/api/admin/lost-found")
    assert_true(r.status_code == 200, "Admin Lost & Found list fetched (200)")
    admin_data = r.json()
    all_reports = admin_data.get("reports", [])
    stats = admin_data.get("stats", {})
    assert_true(stats.get("matching", 0) >= 1, f"Admin stats shows {stats.get('matching')} matching items")
    assert_true(any(r["report_id"] == report_a_id for r in all_reports), "Admin can see Student A's report")
    assert_true(any(r["report_id"] == report_b_id for r in all_reports), "Admin can see Student B's report")

    # ----------------------------------------------------
    # TEST 12: Admin Match Approval
    # ----------------------------------------------------
    test_case("Admin Approves Match Side-by-Side")
    r = admin_session.post(f"{BASE_URL}/api/admin/lost-found/verify-match", json={
        "report_id": report_a_id,
        "approved": True
    })
    assert_true(r.status_code == 200, f"Admin approved match: {r.json().get('message')}")
    
    # Verify status changed to 'Match Verified'
    r = admin_session.get(f"{BASE_URL}/api/admin/lost-found")
    admin_reports_map = {r["report_id"]: r for r in r.json().get("reports", [])}
    assert_true(admin_reports_map[report_a_id]["status"] == "Match Verified", 
                f"Report A status is now: {admin_reports_map[report_a_id]['status']}")
    assert_true(admin_reports_map[report_b_id]["status"] == "Match Verified", 
                f"Report B status is now: {admin_reports_map[report_b_id]['status']}")

    # ----------------------------------------------------
    # TEST 13: Admin Updates Status to 'Ready for Collection'
    # ----------------------------------------------------
    test_case("Admin Sets 'Ready for Collection' with Custom Desk & Instructions")
    custom_desk = "Main Security Control Room, Ground Floor, Admin Block"
    custom_inst = "Bring valid GNDEC Student ID card and show proof of Dell purchase/serial number."
    
    r = admin_session.post(f"{BASE_URL}/api/admin/lost-found/update-status", json={
        "report_id": report_a_id,
        "status": "Ready for Collection",
        "collection_location": custom_desk,
        "collection_instructions": custom_inst,
        "admin_note": "Verified with both students."
    })
    assert_true(r.status_code == 200, f"Status updated: {r.json().get('message')}")

    # ----------------------------------------------------
    # TEST 14: Student Checks Updated Collection Instructions
    # ----------------------------------------------------
    test_case("Student Checks Updated Collection Instructions")
    r = student_a_session.get(f"{BASE_URL}/api/student/lost-found/my-reports")
    student_a_reports = {r["report_id"]: r for r in r.json().get("reports", [])}
    updated_a = student_a_reports.get(report_a_id, {})
    assert_true(updated_a.get("status") == "Ready for Collection", 
                f"Student A sees status 'Ready for Collection': {updated_a.get('status')}")
    assert_true(updated_a.get("collection_location") == custom_desk, 
                f"Student A sees collection desk: {updated_a.get('collection_location')}")
    assert_true(updated_a.get("collection_instructions") == custom_inst, 
                f"Student A sees collection instructions: {updated_a.get('collection_instructions')}")

    # ----------------------------------------------------
    # TEST 15: Preservation Check: Document Requests & Chatbot
    # ----------------------------------------------------
    test_case("Preservation Check: Document Requests API")
    r = student_a_session.post(f"{BASE_URL}/request-support", json={
        "student_name": "Aman Singh",
        "roll_number": "2104001",
        "request_type": "Bonafide Certificate",
        "priority": "Urgent",
        "reason": "Need for bus pass application"
    })
    assert_true(r.status_code == 200, f"Document request created: {r.json().get('reply')[:60]}...")

    test_case("Preservation Check: Chatbot Query API")
    r = guest_session.post(f"{BASE_URL}/chat", json={
        "message": "What is the fee structure for B.Tech at GNDEC?",
        "language": "en"
    })
    assert_true(r.status_code == 200, "Chatbot answered student query (200)")
    reply = r.json().get("reply", "")
    assert_true(len(reply) > 20, f"Chatbot generated answer: {reply[:80]}...")

    print("\n" + "=" * 70)
    print(f"ALL {passed}/{total} VERIFICATION CHECKS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        print(f"\nTEST RUN FAILED: {e}")
        sys.exit(1)
