"""
Comprehensive Verification Script: Test all 10 query categories
Directly tests parser, resolver, and response engine across all college domains.
"""

from chatbot.parser import parse_query
from scraper.resolver import resolve_official_query
from chatbot.response_engine import generate_response

TEST_SUITE = [
    # 1. Timetables
    ("Timetable (Class)", "Give me timetable of D4 CSE B"),
    ("Timetable (Teacher)", "Show me timetable of Dr. Pankaj Bhambri"),
    
    # 2. Leadership & HODs
    ("HOD Query", "who is the HOD of CSE department"),
    ("Principal Query", "who is the principal of GNDEC"),
    
    # 3. Exams & Calendar
    ("Exams / Datesheet", "MSE exam datesheet kab aayegi"),
    ("Academic Calendar", "GNDEC academic calendar 2026"),
    ("Re-evaluation", "re evaluation form kaise bhare"),
    
    # 4. Admissions & Quota
    ("Admission Process", "How to take admission in BTech at GNDEC"),
    ("SRE / Minority Quota", "Sikh Minority quota SRE exam details"),
    
    # 5. Fees & Scholarships
    ("Fee Structure", "BTech fee structure kya hai"),
    ("Scholarship (PMS)", "PMS scholarship scheme for SC students"),
    
    # 6. Hostels & Mess
    ("Hostel Warden Contact", "Girls hostel warden contact number"),
    ("Hostel Mess", "Hostel mess charges and menu"),
    
    # 7. Notices & Circulars
    ("Latest Notices", "Show me the latest notices of CSE department"),
    
    # 8. Student Documents & ERP
    ("Bonafide Certificate", "How to apply for bonafide certificate"),
    ("Branch Change", "branch change procedure in GNDEC"),
    
    # 9. Campus Life, Library & Placements
    ("Library Timings", "What are library opening timings"),
    ("Placement Statistics", "placement statistics of CSE GNDEC"),
    ("Sports & Facilities", "sports complex and gym facilities"),
    
    # 10. Multilingual (Punjabi / Hindi)
    ("Punjabi Admission", "GNDEC vich BTech admission kiven hundi hai"),
]

def run_tests():
    print("=" * 80)
    print("RUNNING COMPREHENSIVE 10-CATEGORY CHATBOT VERIFICATION")
    print("=" * 80)
    
    passed_count = 0
    total_count = len(TEST_SUITE)
    
    for category, query in TEST_SUITE:
        print(f"\n[Testing Category: {category}]")
        print(f"Query: '{query}'")
        
        parsed = parse_query(query)
        resolved = resolve_official_query(parsed)
        resp = generate_response(parsed)
        
        reply = resp.get("reply", "").strip()
        link = (resp.get("meta") or {}).get("link") or resolved.get("link")
        intent = parsed.get("intent")
        dept = parsed.get("department")
        
        # Validation checks
        has_reply = len(reply) > 40 and "Something went wrong" not in reply
        has_link = bool(link)
        
        preview = reply[:130].encode("ascii", errors="replace").decode("ascii")
        print(f"  -> Intent: {intent} | Dept: {dept}")
        print(f"  -> Link: {link}")
        print(f"  -> Reply Length: {len(reply)} chars")
        print(f"  -> Reply Preview: {preview}...")
        
        if has_reply:
            print("  [PASS] Valid & informative response generated")
            passed_count += 1
        else:
            print("  [FAIL] Empty, short, or generic error response")
            
    print("\n" + "=" * 80)
    print(f"VERIFICATION SUMMARY: {passed_count}/{total_count} CATEGORIES PASSED")
    print("=" * 80)

if __name__ == "__main__":
    run_tests()
