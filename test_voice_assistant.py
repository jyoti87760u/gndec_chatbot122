import sys
import urllib.parse
import requests

if sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = "http://127.0.0.1:5000"

test_cases = [
    # --- HINDI ---
    ("Hindi Roman: Girls hostel", "girls hostel ke bare mein batao", "auto", "hi"),
    ("Hindi Roman: Fees", "fees kitni hai", "auto", "hi"),
    ("Hindi Devanagari: Admission", "एडमिशन कैसे होता है", "auto", "hi"),
    ("Hindi Greeting: Namaste", "namaste", "auto", "hi"),
    ("Hindi Dropdown Selected", "what are the facilities in hostel", "hi", "hi"),

    # --- PUNJABI ---
    ("Punjabi Roman: Hostel", "hostel de bare dasso ji", "auto", "pa"),
    ("Punjabi Roman: Timetable", "cse da timetable vekhao", "auto", "pa"),
    ("Punjabi Gurmukhi: Fees", "ਹੋਸਟਲ ਦੀ ਫੀਸ ਕਿੰਨੀ ਹੈ", "auto", "pa"),
    ("Punjabi Greeting: Sat Sri Akal", "sat sri akal", "auto", "pa"),
    ("Punjabi Dropdown Selected", "tell me about library", "pa", "pa"),

    # --- ENGLISH ---
    ("English: Timetable", "What is the CSE timetable?", "auto", "en"),
    ("English: Hostel", "Tell me about the girls hostel facilities", "auto", "en"),
    ("English: Principal", "Who is the principal of GNDEC?", "auto", "en"),
    ("English Greeting: Hello", "hello", "auto", "en"),
    ("English Dropdown Selected", "give me admission details", "en", "en"),
]

all_passed = True
print(f"Starting verification across {len(test_cases)} scenarios...\n")

for label, message, ui_lang, expected_speech_lang in test_cases:
    payload = {"message": message, "language": ui_lang}
    try:
        r = requests.post(f"{BASE}/chat", json=payload, timeout=25)
        if r.status_code != 200:
            print(f"FAIL [{label}]: /chat returned status {r.status_code}")
            all_passed = False
            continue
        data = r.json()
        speech_lang = data.get("speech_lang")
        speech_text = data.get("speech_text", "")

        if speech_lang != expected_speech_lang:
            print(f"FAIL [{label}]: expected speech_lang '{expected_speech_lang}', got '{speech_lang}'")
            all_passed = False
            continue

        if not speech_text:
            print(f"FAIL [{label}]: speech_text is empty!")
            all_passed = False
            continue

        encoded_text = urllib.parse.quote(speech_text[:200])
        tts_url = f"{BASE}/api/tts?text={encoded_text}&lang={speech_lang}"
        tts_r = requests.get(tts_url, timeout=25)

        if tts_r.status_code != 200:
            print(f"FAIL [{label}]: /api/tts returned status {tts_r.status_code}")
            all_passed = False
            continue

        content_type = tts_r.headers.get("Content-Type", "")
        if "audio" not in content_type:
            print(f"FAIL [{label}]: Content-Type is not audio: {content_type}")
            all_passed = False
            continue

        bytes_len = len(tts_r.content)
        if bytes_len < 1000:
            print(f"FAIL [{label}]: audio data too small ({bytes_len} bytes)")
            all_passed = False
            continue

        # Preview safe for printing
        safe_preview = speech_text[:60].replace("\n", " ")
        print(f"PASS [{label}]: lang={speech_lang}, audio={bytes_len}B | Text: \"{safe_preview}...\"")

    except Exception as e:
        print(f"ERROR [{label}]: {e}")
        all_passed = False

print("\n" + "=" * 60)
print(f"Final Verification Result: {'ALL 15 TESTS PASSED SUCCESSFULLY' if all_passed else 'SOME TESTS FAILED'}")
print("=" * 60)
