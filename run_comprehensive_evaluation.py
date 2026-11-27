import sys
import json
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE_URL = "http://127.0.0.1:5000"

QUERIES = [
    # A. College Information
    (1, "A", "What is GNDEC?", "en", ["Guru Nanak Dev Engineering College", "autonomous", "engineering", "Ludhiana"]),
    (2, "A", "Where is Guru Nanak Dev Engineering College located?", "en", ["Gill Park", "Gill Road", "Ludhiana", "Punjab"]),
    (3, "A", "When was GNDEC established?", "en", ["1956", "established"]),
    (4, "A", "Who is the current principal of GNDEC?", "en", ["Dr. Sehijpal Singh", "Principal", "Dr."]),
    (5, "A", "What courses are offered at GNDEC?", "en", ["B.Tech", "M.Tech", "BCA", "MCA", "MBA", "Ph.D", "courses"]),
    (6, "A", "What departments are available in the college?", "en", ["CSE", "Civil", "Mechanical", "Electrical", "ECE", "IT"]),
    (7, "A", "What is the official website of GNDEC?", "en", ["gndec.ac.in"]),
    (8, "A", "What are the contact details of the college?", "en", ["0161", "principal@gndec.ac.in", "contact", "phone"]),
    (9, "A", "What facilities are available on campus?", "en", ["hostel", "library", "sports", "swimming", "gym", "dispensary", "auditorium", "facilities", "campus"]),
    (10, "A", "What are the college working hours?", "en", ["9", "5", "8", "working hours", "am", "pm"]),

    # B. Academics and Timetable
    (11, "B", "Show me the CSE department timetable.", "en", ["timetable", "CSE", "schedule", "gndec.ac.in"]),
    (12, "B", "Show me the D2 CSE B section timetable.", "en", ["D2 CSE B", "D2", "timetable", "section"]),
    (13, "B", "What subjects are taught in 3rd year CSE?", "en", ["CSE", "subjects", "semester", "computer", "syllabus"]),
    (14, "B", "Who is the Head of the CSE Department?", "en", ["Dr. Parminder Singh", "HOD", "Head"]),
    (15, "B", "What is the minimum attendance requirement?", "en", ["75%", "attendance", "75"]),
    (16, "B", "Where can I find the academic calendar?", "en", ["academic calendar", "calendar", "gndec.ac.in"]),
    (17, "B", "When will the next semester examinations begin?", "en", ["examination", "exams", "calendar", "academic"]),
    (18, "B", "What are the examination rules for B.Tech students?", "en", ["examination", "rules", "MSE", "ESE", "autonomous"]),
    (19, "B", "How can I find my examination date sheet?", "en", ["datesheet", "examination", "gndec.ac.in"]),
    (20, "B", "Where can I find the syllabus for CSE?", "en", ["syllabus", "CSE", "curriculum", "gndec.ac.in"]),

    # C. Notices, Circulars and PDFs
    (21, "C", "Show me the latest CSE department notice.", "en", ["notice", "CSE", "gndec.ac.in", "circular"]),
    (22, "C", "Find the latest examination notice.", "en", ["examination", "notice", "gndec.ac.in"]),
    (23, "C", "Show me the latest placement notice.", "en", ["placement", "TPO", "notice", "training"]),
    (24, "C", "Find the B.Tech examination date sheet PDF.", "en", ["datesheet", "examination", "PDF", "gndec.ac.in"]),
    (25, "C", "Give me the official link to the academic calendar PDF.", "en", ["academic", "calendar", "PDF", "gndec.ac.in"]),
    (26, "C", "Find the latest industrial training notice.", "en", ["training", "industrial", "TPO", "notice"]),
    (27, "C", "Show me the admission brochure.", "en", ["admission", "brochure", "prospectus", "gndec.ac.in"]),
    (28, "C", "Open the original PDF of the latest CSE notice.", "en", ["notice", "CSE", "gndec.ac.in"]),
    (29, "C", "Show me the source website for this answer.", "en", ["gndec.ac.in", "source", "website"]),
    (30, "C", "Find a notice related to fee submission.", "en", ["fee", "submission", "notice", "gndec.ac.in"]),
    (31, "C", "Show me all available CSE department circulars.", "en", ["CSE", "notice", "circular", "cse.gndec.ac.in"]),
    (32, "C", "Find the latest notice published on the CSE website.", "en", ["notice", "CSE", "cse.gndec.ac.in"]),
    (33, "C", "Give me the direct download link for the examination schedule.", "en", ["examination", "schedule", "datesheet", "gndec.ac.in"]),
    (34, "C", "Find the notice related to the upcoming holidays.", "en", ["holiday", "notice", "calendar", "gndec.ac.in"]),
    (35, "C", "If the requested information is unavailable, tell me honestly instead of making it up.", "en", ["information", "official", "gndec.ac.in"]),

    # D. Admissions, Fees and Scholarships
    (36, "D", "What is the admission procedure for B.Tech CSE?", "en", ["admission", "JEE", "counseling", "PTU", "IKGPTU", "B.Tech"]),
    (37, "D", "What documents are required for admission?", "en", ["documents", "10th", "12th", "certificate", "DMC", "caste", "residence"]),
    (38, "D", "What fee structure for B.Tech CSE?", "en", ["fee", "tuition", "semester", "B.Tech"]),
    (39, "D", "Are scholarships available for SC students?", "en", ["scholarship", "SC", "Post Matric", "PMS", "Dr. Ambedkar"]),
    (40, "D", "How can I apply for a scholarship?", "en", ["scholarship", "portal", "apply", "NSP", "PMS", "documents"]),
    (41, "D", "What is the hostel fee?", "en", ["hostel", "fee", "mess", "security"]),
    (42, "D", "How can I apply for a fee concession?", "en", ["concession", "fee", "application", "welfare", "financial"]),
    (43, "D", "Where can I find the official admission notification?", "en", ["admission", "notification", "gndec.ac.in"]),
    (44, "D", "What is the procedure for admission cancellation?", "en", ["cancellation", "refund", "AICTE", "procedure"]),
    (45, "D", "Whom should I contact regarding fee-related issues?", "en", ["accounts", "fee", "contact", "office", "bank"]),

    # E. Campus Services and Student Support
    (46, "E", "What hostel facilities are available at GNDEC?", "en", ["hostel", "rooms", "mess", "Wi-Fi", "sports", "gym"]),
    (47, "E", "How can I contact the hostel warden?", "en", ["warden", "contact", "phone", "hostel", "chief warden"]),
    (48, "E", "What are the hostel rules?", "en", ["rules", "timing", "discipline", "ragging", "curfew"]),
    (49, "E", "What are the library timings?", "en", ["library", "timing", "8", "am", "pm", "hours"]),
    (50, "E", "How can I contact my faculty mentor?", "en", ["mentor", "faculty", "department", "counselor"]),
    (51, "E", "Where is the college library located?", "en", ["Central Library", "located", "campus", "academic block"]),
    (52, "E", "How can I get my college ID card?", "en", ["ID card", "identity", "library", "student section"]),
    (53, "E", "What is the procedure for obtaining a bonafide certificate?", "en", ["bonafide", "certificate", "student portal", "application", "admin"]),
    (54, "E", "How can I contact the college administration?", "en", ["administration", "office", "phone", "email", "principal@gndec.ac.in"]),
    (55, "E", "What should I do if my student portal is not working?", "en", ["student portal", "login", "reset", "admin", "contact"]),

    # F. Core Evaluation Queries in English & Hindi/Hinglish
    (56, "F", "What is the minimum attendance requirement?", "en", ["75%", "attendance", "75"]),
    (57, "F", "Show me the latest CSE notice.", "en", ["notice", "CSE", "gndec.ac.in"]),
    (58, "F", "How can I reset my student portal password?", "en", ["password", "reset", "OTP", "email"]),
    (59, "F", "Find the examination date sheet.", "en", ["datesheet", "examination", "gndec.ac.in"]),
    (60, "F", "Explain the admission procedure for B.Tech CSE.", "en", ["admission", "B.Tech", "CSE", "JEE", "counseling"]),
    (61, "F", "GNDEC kya hai?", "hi", ["गुरु नानक देव", "इंजीनियरिंग कॉलेज", "संस्थान", "लुधियाना", "स्वायत्त"]),
    (62, "F", "College kahan par hai?", "hi", ["लुधियाना", "गिल रोड", "पंजाब", "Ludhiana"]),
    (63, "F", "CSE ka latest timetable dikhao.", "hi", ["टाइमटेबल", "CSE", "समय सारणी", "timetable"]),
    (64, "F", "Minimum attendance kitni honi chahiye?", "hi", ["75%", "उपस्थिति", "हाजिरी", "attendance"]),
    (65, "F", "Exam kab se shuru honge?", "hi", ["परीक्षा", "एग्जाम", "अकादमिक कैलेंडर", "datesheet"]),
    (66, "F", "Mujhe latest CSE notice chahiye.", "hi", ["नोटिस", "CSE", "सर्कुलर", "notice"]),
    (67, "F", "Hostel ki fees kitni hai?", "hi", ["हॉस्टल", "फीस", "शुल्क", "hostel"]),
    (68, "F", "Student portal ka password reset kaise karun?", "hi", ["पासवर्ड", "रीसेट", "OTP", "ईमेल", "password"]),
    (69, "F", "Scholarship ke liye apply kaise kar sakte hain?", "hi", ["छात्रवृत्ति", "स्कॉलरशिप", "PMS", "आवेदन"]),
    (70, "F", "Agar information website par available nahi hai, toh mujhe clearly batao.", "hi", ["जानकारी", "वेबसाइट", "आधिकारिक", "उपलब्ध"]),

    # H. Multilingual Queries — Punjabi and Pinglish
    (71, "H", "GNDEC kithe hai?", "pa", ["ਗੁਰੂ ਨਾਨਕ ਦੇਵ", "ਲੁਧਿਆਣਾ", "ਗਿੱਲ ਰੋਡ", "ਪੰਜਾਬ", "ਕਾਲਜ"]),
    (72, "H", "College vich kehde courses ne?", "pa", ["ਕੋਰਸ", "ਬੀ.ਟੈਕ", "ਐਮ.ਟੈਕ", "ਐਮਸੀਏ", "ਡਿਗਰੀ"]),
    (73, "H", "CSE da timetable dikhao.", "pa", ["ਟਾਈਮ-ਟੇਬਲ", "ਸੀਐਸਈ", "ਕਲਾਸ", "ਸ਼ਡਿਊਲ", "timetable"]),
    (74, "H", "Attendance kinni honi chahidi aa?", "pa", ["75%", "ਹਾਜ਼ਰੀ", "ਹਾਜਰੀ", "ਲੋੜੀਂਦੀ"]),
    (75, "H", "Exams kadon shuru honge?", "pa", ["ਇਮਤਿਹਾਨ", "ਪ੍ਰੀਖਿਆਵਾਂ", "ਡੇਟਸ਼ੀਟ", "ਕੈਲੰਡਰ"]),
    (76, "H", "Mainu CSE di latest notice dikhao.", "pa", ["ਨੋਟਿਸ", "ਸੀਐਸਈ", "ਸਰਕੂਲਰ", "ਖ਼ਬਰ"]),
    (77, "H", "Hostel di fees kinni aa?", "pa", ["ਹੋਸਟਲ", "ਫੀਸ", "ਖਰਚਾ"]),
    (78, "H", "Student portal da password kiven reset karaan?", "pa", ["ਪਾਸਵਰਡ", "ਰੀਸੈੱਟ", "ਈਮੇਲ", "ਓਟੀਪੀ"]),
    (79, "H", "Scholarship layi apply kiven karaan?", "pa", ["ਵਜ਼ੀਫ਼ਾ", "ਸਕਾਲਰਸ਼ਿਪ", "ਪੋਸਟ ਮੈਟ੍ਰਿਕ", "ਅਰਜ਼ੀ"]),
    (80, "H", "Je information website te nahi hai, taan mainu saaf-saaf dasso.", "pa", ["ਜਾਣਕਾਰੀ", "ਵੈੱਬਸਾਈਟ", "ਦੱਸਿਆ", "ਅਧਿਕਾਰਤ"]),

    # I. Voice Assistant
    (81, "I", "Tell me the latest important college notices.", "en", ["notice", "important", "gndec.ac.in", "circular"]),
    (82, "I", "Explain the attendance rules in simple English.", "en", ["75%", "attendance", "rules", "requirement"]),
    (83, "I", "Show me the CSE timetable and read the answer aloud.", "en", ["timetable", "CSE", "schedule"]),
    (84, "I", "कॉलेज की फीस कितनी है?", "hi", ["फीस", "शुल्क", "बी.टेक", "ट्यूशन"]),
    (85, "I", "मुझे सीएसई की नई नोटिस दिखाओ।", "hi", ["नोटिस", "सीएसई", "सर्कुलर"]),
    (86, "I", "ਮੈਨੂੰ CSE ਦੀ ਨਵੀਂ ਨੋਟਿਸ ਦਿਖਾਓ।", "pa", ["ਨੋਟਿਸ", "ਸੀਐਸਈ", "ਸਰਕੂਲਰ"]),
    (87, "I", "Pause the voice assistant.", "en", ["pause", "voice", "audio", "playback"]),
    (88, "I", "Resume speaking from where you stopped.", "en", ["resume", "voice", "speaking"]),
    (89, "I", "Stop speaking immediately.", "en", ["stop", "speech", "voice", "silent", "stopped"]),
    (90, "I", "Speak the answer in Punjabi.", "pa", ["ਪੰਜਾਬੀ", "ਜਵਾਬ", "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ"]),

    # J. Student Login and Lost & Found
    (91, "J", "How do I create a student account?", "en", ["student", "account", "sign up", "email", "OTP", "portal"]),
    (92, "J", "How can I log in to my student account?", "en", ["sign in", "login", "password", "email", "portal"]),
    (93, "J", "I forgot my password. How can I reset it?", "en", ["forgot password", "reset", "OTP", "email"]),
    (94, "J", "I lost my college ID card. How can I report it?", "en", ["Lost & Found", "report", "ID card", "desk"]),
    (95, "J", "I found a wallet in the college library. How can I report it?", "en", ["found", "report", "wallet", "Lost & Found"]),
    (96, "J", "Has anyone reported a lost mobile phone?", "en", ["lost", "mobile", "phone", "report", "matching"]),
    (97, "J", "How can I check the status of my lost item?", "en", ["status", "report", "Lost & Found", "desk"]),
    (98, "J", "How will I be notified if my lost item is found?", "en", ["notification", "alert", "email", "matched", "admin"]),
]

def test_query(item):
    qid, sec, query, exp_lang, keywords = item
    t0 = time.time()
    try:
        res = requests.post(f"{BASE_URL}/chat", json={"message": query, "language": "auto"}, timeout=40)
        dt = time.time() - t0
        if res.status_code == 200:
            data = res.json()
            reply = data.get("reply", "")
            meta = data.get("meta") or {}
            speech_lang = data.get("speech_lang", "")
            speech_text = data.get("speech_text", "")
            
            # Checks
            matched_kws = [k for k in keywords if k.lower() in reply.lower() or k.lower() in str(meta).lower()]
            kw_pass = len(matched_kws) > 0
            
            # Official source verification
            has_official_source = False
            source_link = meta.get("link") or meta.get("source_url") or meta.get("url") or ""
            if "gndec.ac.in" in source_link or "gndec" in reply.lower() or "ptu.ac.in" in source_link:
                has_official_source = True
            
            # Language check
            lang_ok = True
            if exp_lang == "pa":
                # Should have Gurmukhi characters
                has_gurmukhi = any('\u0A00' <= char <= '\u0A7F' for char in reply)
                lang_ok = has_gurmukhi or speech_lang == "pa"
            elif exp_lang == "hi":
                # Should have Devanagari or Hindi speech
                has_devanagari = any('\u0900' <= char <= '\u097F' for char in reply)
                lang_ok = has_devanagari or speech_lang in ("hi", "hinglish")
                
            return {
                "id": qid,
                "section": sec,
                "query": query,
                "expected_lang": exp_lang,
                "status": "PASS" if kw_pass and lang_ok else "PARTIAL",
                "time": round(dt, 2),
                "reply": reply,
                "meta": meta,
                "speech_lang": speech_lang,
                "has_source": has_official_source,
                "matched_kws": matched_kws,
                "source_link": source_link
            }
        else:
            return {
                "id": qid,
                "section": sec,
                "query": query,
                "expected_lang": exp_lang,
                "status": "FAIL",
                "time": round(time.time() - t0, 2),
                "reply": f"HTTP {res.status_code}: {res.text[:150]}",
                "meta": {},
                "speech_lang": "",
                "has_source": False,
                "matched_kws": [],
                "source_link": ""
            }
    except Exception as e:
        return {
            "id": qid,
            "section": sec,
            "query": query,
            "expected_lang": exp_lang,
            "status": "ERROR",
            "time": round(time.time() - t0, 2),
            "reply": str(e),
            "meta": {},
            "speech_lang": "",
            "has_source": False,
            "matched_kws": [],
            "source_link": ""
        }

if __name__ == "__main__":
    print(f"Starting test of {len(QUERIES)} queries across all sections A-J...", flush=True)
    results = []
    # Test sequentially in small chunks or with 3 workers to respect API rate limits
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(test_query, q): q[0] for q in QUERIES}
        for future in as_completed(futures):
            res = future.result()
            results.append(res)
            print(f"[{res['id']:2d}/98] Sec {res['section']} | {res['status']:7s} ({res['time']}s) | {res['query'][:40]}", flush=True)

    results.sort(key=lambda x: x["id"])
    with open("evaluation_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    passed = sum(1 for r in results if r["status"] == "PASS")
    partial = sum(1 for r in results if r["status"] == "PARTIAL")
    failed = sum(1 for r in results if r["status"] in ("FAIL", "ERROR"))
    print("\n" + "="*60)
    print(f"TOTAL: {len(results)} | PASSED: {passed} | PARTIAL: {partial} | FAILED: {failed}")
    print("="*60)
