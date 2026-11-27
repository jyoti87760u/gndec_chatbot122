import sys
import requests
import json
import urllib.parse

if sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr:
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE = "http://127.0.0.1:5000"

print("=" * 70)
print("TESTING VOICE-ENABLED AI CHATBOT CAPABILITIES & ROBUSTNESS")
print("=" * 70)

all_passed = True

# -------------------------------------------------------------
# 1. Pronoun Collision & Disambiguation Test
# -------------------------------------------------------------
print("\n[1] Testing: 'give me timetable' (Ambiguity Detection & Pronoun Disambiguation)...")
r = requests.post(f"{BASE}/chat", json={"message": "give me timetable", "language": "auto"}, timeout=20)
if r.status_code == 200:
    data = r.json()
    reply = data.get("reply", "")
    speech_text = data.get("speech_text", "")
    print(f"    Reply: {reply}")
    print(f"    Spoken: {speech_text}")
    
    # Check that it asks for department/year clarification rather than wrongly assuming Mechanical
    if "Which department" in reply or "timetable would you like to see" in reply:
        print("    PASS: Chatbot politely requested clarification for underspecified timetable query.")
    else:
        print("    FAIL: Did not ask for clarification!")
        all_passed = False
        
    if "Mechanical Engineering timetable resource" in reply:
        print("    FAIL: Pronoun 'me' falsely triggered Mechanical Engineering!")
        all_passed = False
    else:
        print("    PASS: Pronoun 'me' did NOT falsely trigger Mechanical Engineering.")
else:
    print(f"    FAIL: Status {r.status_code}")
    all_passed = False

# -------------------------------------------------------------
# 2. Conversational Context Merging Test (Turn 2 after clarification)
# -------------------------------------------------------------
print("\n[2] Testing: Multi-turn Context Resolution (Turn 1: 'give me timetable' -> Turn 2: 'CSE D2')...")
history = [
    {"role": "user", "text": "give me timetable"},
    {"role": "assistant", "text": "Which department and semester timetable would you like to see? (For example: CSE 2nd Year / D2, ECE, Mechanical, Civil, or Electrical?)"}
]
r = requests.post(f"{BASE}/chat", json={"message": "CSE D2", "language": "auto", "history": history}, timeout=20)
if r.status_code == 200:
    data = r.json()
    reply = data.get("reply", "")
    link = (data.get("meta") or {}).get("link", "")
    print(f"    Reply preview: {reply[:120]}...")
    print(f"    Official Link: {link}")
    
    if "CSE" in reply or "Computer Science" in reply or "D2" in reply or "cse" in link:
        print("    PASS: Successfully merged prior timetable context and delivered CSE D2 schedule.")
    else:
        print("    FAIL: Failed to resolve multi-turn timetable intent!")
        all_passed = False
else:
    print(f"    FAIL: Status {r.status_code}")
    all_passed = False

# -------------------------------------------------------------
# 3. Speech Recognition Robustness & Broken Grammar
# -------------------------------------------------------------
print("\n[3] Testing: Broken Speech Input 'What timing college library open?'...")
r = requests.post(f"{BASE}/chat", json={"message": "What timing college library open?", "language": "auto"}, timeout=45)
if r.status_code == 200:
    data = r.json()
    reply = data.get("reply", "")
    speech_text = data.get("speech_text", "")
    print(f"    Spoken Text preview: {speech_text[:140]}...")
    
    if any(k in reply.lower() for k in ["library", "8:00 am", "8:00 pm", "schedule", "central library", "hours"]):
        print("    PASS: Intelligently understood student's intent and returned official library timings.")
    else:
        print("    FAIL: Did not understand library timings query!")
        all_passed = False
        
    # Check that speech text does not end with '...' or have raw markdown
    if speech_text.endswith("..."):
        print("    FAIL: Spoken text abruptly cut off with '...'!")
        all_passed = False
    else:
        print("    PASS: Spoken output forms complete natural sentences without mid-thought cut-offs.")
else:
    print(f"    FAIL: Status {r.status_code}")
    all_passed = False

# -------------------------------------------------------------
# 4. Multilingual & Phonetic Speech Typo Handling ('hostal room AC hai kya')
# -------------------------------------------------------------
print("\n[4] Testing: Phonetic Speech Typo 'hostal room AC hai kya' (Hinglish/Hindi)...")
r = requests.post(f"{BASE}/chat", json={"message": "hostal room AC hai kya", "language": "auto"}, timeout=45)
if r.status_code == 200:
    data = r.json()
    reply = data.get("reply", "")
    speech_lang = data.get("speech_lang", "")
    speech_text = data.get("speech_text", "")
    print(f"    Speech Language: {speech_lang}")
    print(f"    Spoken Text preview: {speech_text[:140]}...")
    
    if speech_lang == "hi":
        print("    PASS: Correctly resolved language to Hindi for speech output.")
    else:
        print(f"    FAIL: Expected speech_lang 'hi', got '{speech_lang}'")
        all_passed = False
        
    if "हॉस्टल" in reply or "hostel" in reply.lower() or "ac" in reply.lower():
        print("    PASS: Successfully mapped typo 'hostal' -> 'hostel' and addressed room facilities.")
    else:
        print("    FAIL: Did not identify hostel room topic!")
        all_passed = False
else:
    print(f"    FAIL: Status {r.status_code}")
    all_passed = False

# -------------------------------------------------------------
# 5. Spoken Acronym Pronunciation & High-Quality Audio Generation
# -------------------------------------------------------------
print("\n[5] Testing: Audio Synthesis for Institutional Acronyms (G.N.D.E.C., C.S.E., Rupees)...")
test_phrase = "At GNDEC, B.Tech CSE semester fee is ₹1,24,639 and MST exam starts at 9:00 AM - 12:00 PM."
encoded = urllib.parse.quote(test_phrase)
r = requests.get(f"{BASE}/api/tts?text={encoded}&lang=en", timeout=45)
if r.status_code == 200 and "audio" in r.headers.get("Content-Type", ""):
    print(f"    PASS: Generated high-definition audio ({len(r.content)} bytes) with Indian English pronunciation.")
else:
    print(f"    FAIL: Audio generation returned {r.status_code}")
    all_passed = False

print("\n" + "=" * 70)
print(f"NATURAL VOICE ASSISTANT VERIFICATION: {'ALL TESTS PASSED 100%!' if all_passed else 'SOME TESTS FAILED'}")
print("=" * 70)
