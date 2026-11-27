import json
import sys
import time
import requests

if sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr:
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE = "http://127.0.0.1:5000"

tests = [
    ("English Timetable", "What is the CSE timetable?", "en", "en"),
    ("Hindi Roman Fees", "fees kitni hai", "auto", "hi"),
    ("Punjabi Roman Hostel", "hostel de bare dasso ji", "auto", "pa"),
    ("Hindi Devanagari", "एडमिशन कैसे होता है", "auto", "hi"),
    ("English Greeting", "hello", "auto", "en"),
]

print("=" * 60)
print("TESTING REAL-TIME VOICE ASSISTANT STREAMING (/chat/stream)")
print("=" * 60)

all_passed = True

for label, query, lang, expected_lang in tests:
    print(f"\n--- Testing: {label} [Query: '{query}'] ---")
    t0 = time.time()
    try:
        r = requests.post(
            f"{BASE}/chat/stream",
            json={"message": query, "language": lang},
            stream=True,
            timeout=25
        )
        if r.status_code != 200:
            print(f"FAIL: Status code {r.status_code}")
            all_passed = False
            continue

        first_chunk_time = None
        total_tokens = 0
        total_chunks = 0
        received_done = False
        chunks_info = []

        for line in r.iter_lines():
            if not line:
                continue
            line_str = line.decode("utf-8")
            if not line_str.startswith("data: "):
                continue

            event = json.loads(line_str[6:])
            etype = event.get("type")

            if etype == "token":
                total_tokens += 1
            elif etype == "chunk":
                elapsed = time.time() - t0
                if first_chunk_time is None:
                    first_chunk_time = elapsed
                total_chunks += 1
                chunks_info.append((elapsed, event.get("sentence", "")[:50], event.get("lang")))
            elif etype == "done":
                received_done = True

        total_time = time.time() - t0
        print(f"Total time: {total_time:.2f}s | Tokens: {total_tokens} | Chunks: {total_chunks}")
        if first_chunk_time:
            print(f"First TTS chunk received in: {first_chunk_time:.2f}s (Immediate playback ready!)")
            for idx, (t, s, l) in enumerate(chunks_info):
                print(f"  Chunk {idx+1} @ {t:.2f}s [lang={l}]: \"{s}...\"")
        else:
            print("WARNING: No audio chunks received!")
            all_passed = False

        if not received_done:
            print("FAIL: 'done' event not received!")
            all_passed = False

        # Verify TTS audio generation for first chunk
        if chunks_info:
            first_sentence = chunks_info[0][1]
            first_lang = chunks_info[0][2]
            tts_res = requests.get(f"{BASE}/api/tts", params={"text": first_sentence, "lang": first_lang}, timeout=10)
            if tts_res.status_code == 200 and "audio" in tts_res.headers.get("Content-Type", ""):
                print(f"PASS: TTS audio verified for Chunk 1 ({len(tts_res.content)} bytes, lang={first_lang})")
            else:
                print(f"FAIL: TTS API returned {tts_res.status_code} for chunk 1")
                all_passed = False

    except Exception as e:
        print(f"ERROR: {e}")
        all_passed = False

print("\n" + "=" * 60)
print(f"Streaming Verification: {'ALL STREAMING TESTS PASSED!' if all_passed else 'SOME TESTS FAILED'}")
print("=" * 60)
