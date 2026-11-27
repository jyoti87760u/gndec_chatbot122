import hashlib
import io
import os
import re

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

try:
    from google import genai
    from google.genai import types as genai_types
except Exception:
    genai = None
    genai_types = None

try:
    from config import GEMINI_API_KEY
except Exception:
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "tts_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# Acronyms and phonetic mappings for natural, human-like speech delivery
PRONUNCIATION_MAP = [
    (r"\bGNDEC\b", "G.N.D.E.C."),
    (r"\bGNE\b", "G.N.E."),
    (r"\bCSE\b", "C.S.E."),
    (r"\bECE\b", "E.C.E."),
    (r"\bEE\b", "E.E."),
    (r"\bIT\b", "I.T."),
    (r"\bME\b", "Mechanical Engineering"),
    (r"\bCE\b", "Civil Engineering"),
    (r"\bAPPSC\b", "Applied Sciences"),
    (r"\bHOD\b", "H.O.D."),
    (r"\bPTU\b", "P.T.U."),
    (r"\bIKGPTU\b", "I.K.G.P.T.U."),
    (r"\bAICTE\b", "A.I.C.T.E."),
    (r"\bNBA\b", "N.B.A."),
    (r"\bNAAC\b", "N.A.A.C."),
    (r"\bB\.?Tech\b", "B Tech"),
    (r"\bM\.?Tech\b", "M Tech"),
    (r"\bBCA\b", "B.C.A."),
    (r"\bMCA\b", "M.C.A."),
    (r"\bPh\.?D\b", "Ph.D."),
    (r"\bPDF\b", "P.D.F."),
    (r"\bOAT\b", "Open Air Theatre"),
    (r"\bSRE\b", "S.R.E. Sikh Religion Examination"),
    (r"\bMST\b", "M.S.T."),
    (r"\bMSE\b", "M.S.E."),
    (r"\bESE\b", "End Semester Examination"),
    (r"\bTPO\b", "Training and Placement Cell"),
    (r"\bT&P\b", "Training and Placement"),
    (r"\bSGPA\b", "S.G.P.A."),
    (r"\bCGPA\b", "C.G.P.A."),
    (r"\bLEET\b", "Lateral Entry"),
    (r"\bOPAC\b", "O.P.A.C."),
    (r"\bWi-Fi\b", "Wi-Fi"),
    (r"\be-Library\b", "e-Library"),
    (r"[₹]\s*([0-9,]+(?:\.[0-9]+)?(?:\s*(?:Lakhs?|Crores?|LPA))?)", r"Rupees \1"),
    (r"\bRs\.?\s*([0-9,]+(?:\.[0-9]+)?(?:\s*(?:Lakhs?|Crores?|LPA))?)", r"Rupees \1"),
    (r"\bINR\s*([0-9,]+)", r"Rupees \1"),
    (r"(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm))\s*-\s*(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm))", r"\1 to \2"),
    (r"(\d+)\s*%", r"\1 percent"),
]


def clean_text_for_speech(text: str, max_chars: int = 1200) -> str:
    """
    Cleans markdown, URLs, tables, emojis, and special symbols from chatbot replies
    to produce smooth, human-like speech for Text-to-Speech engines.
    Always maintains complete sentences and natural pronunciation without abrupt cut-offs.
    """
    if not text:
        return ""

    s = str(text)

    # Remove URLs
    s = re.sub(r"https?://\S+", "", s)

    # Markdown links: keep link text [Text](url) -> Text
    s = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", s)

    # Strip HTML tags
    s = re.sub(r"<[^>]+>", " ", s)

    # Strip markdown headers (###, ##, #)
    s = re.sub(r"#{1,6}\s*", "", s)

    # Strip markdown emphasis and code (*, **, _, __, `)
    s = re.sub(r"[\*#_`~]", "", s)

    # Strip table dividers | --- |
    s = re.sub(r"\|[\s\-:]+\|", " ", s)
    s = s.replace("|", ", ")

    # Strip bullet symbols
    s = re.sub(r"^[ \t]*[\u2022\-\*\+]\s*", "", s, flags=re.MULTILINE)

    # Remove emojis and decorative unicode symbols so TTS reads clean sentences
    s = re.sub(r"[\U00010000-\U0010ffff]", "", s)
    s = re.sub(r"[\u2600-\u27BF\uE000-\uF8FF]", "", s)

    # Pronunciation mappings for institutional terms
    for pattern, repl in PRONUNCIATION_MAP:
        s = re.sub(pattern, repl, s)

    # Normalize excessive punctuation and whitespace
    s = re.sub(r"\s+", " ", s).strip()

    # If the response is unusually long, trim at a natural sentence boundary
    if len(s) > max_chars:
        # Search for a clean sentence boundary before max_chars
        cut = s[:max_chars]
        last_punct = max(cut.rfind("."), cut.rfind("।"), cut.rfind("?"), cut.rfind("!"))
        if last_punct > 150:
            s = cut[: last_punct + 1]
        else:
            # Look forward up to 200 chars for the next sentence boundary so we never chop mid-sentence
            next_part = s[max_chars: max_chars + 250]
            next_punct = -1
            for p in [".", "।", "?", "!"]:
                pos = next_part.find(p)
                if pos != -1 and (next_punct == -1 or pos < next_punct):
                    next_punct = pos
            if next_punct != -1:
                s = cut + next_part[: next_punct + 1]
            else:
                s = cut.rstrip() + "."

    return s.strip()


def protect_abbreviations(text: str) -> str:
    protected = text
    # Hindi/Punjabi abbreviations with dots
    protected = re.sub(r'([\u0900-\u097F\u0A00-\u0A7F])\.([\u0900-\u097F\u0A00-\u0A7F])\.', r'\1<DOT>\2<DOT>', protected)
    protected = re.sub(r'([\u0900-\u097F\u0A00-\u0A7F])\.\s+', r'\1<DOT> ', protected)
    protected = re.sub(r'\bDr\.', 'Dr<DOT>', protected)
    protected = re.sub(r'\bProf\.', 'Prof<DOT>', protected)
    protected = re.sub(r'\bPf\.', 'Pf<DOT>', protected)
    protected = re.sub(r'\bRs\.', 'Rs<DOT>', protected)
    protected = re.sub(r'\bNo\.', 'No<DOT>', protected)
    protected = re.sub(r'\be\.g\.', 'eg<DOT>', protected)
    protected = re.sub(r'\bi\.e\.', 'ie<DOT>', protected)
    protected = re.sub(r'\bvs\.', 'vs<DOT>', protected)
    protected = re.sub(r'\b([A-Z])\.([A-Z])\.', r'\1<DOT>\2<DOT>', protected)
    protected = re.sub(r'\b([A-Z])\.\s+', r'\1<DOT> ', protected)
    return protected


def unprotect(text: str) -> str:
    return text.replace("<DOT>", ".")


def process_stream_buffer(raw_buffer: str, is_last: bool = False) -> tuple[list[str], str]:
    """
    Extracts complete sentences from a streaming text buffer.
    Returns (list_of_complete_sentences, remaining_incomplete_buffer).
    """
    if not raw_buffer:
        return [], ""

    protected = protect_abbreviations(raw_buffer)
    # Split on sentence boundaries: (. ! ? । \n\n) followed by space or newline, or a markdown bullet line
    parts = re.split(r'((?<=[.!?।])\s+|\n\n+|\n[*\-•]\s+)', protected)
    sentences = []
    curr = ""

    for part in parts:
        curr += part
        if re.search(r'[.!?।]\s*$', curr) or '\n\n' in curr or re.search(r'\n[*\-•]\s+', curr):
            s = unprotect(curr).strip()
            s = re.sub(r'^[*\-•]\s*', '', s).strip()
            if s and len(s) > 2:
                sentences.append(s)
            curr = ""

    if is_last:
        if curr.strip():
            s = unprotect(curr).strip()
            s = re.sub(r'^[*\-•]\s*', '', s).strip()
            if s:
                sentences.append(s)
        remainder = ""
    else:
        remainder = unprotect(curr)

    return sentences, remainder


def split_into_sentence_chunks(text: str) -> list[str]:
    """
    Splits a complete paragraph into natural, bite-sized sentence chunks for TTS streaming.
    """
    sentences, _ = process_stream_buffer(text, is_last=True)
    return sentences if sentences else ([text.strip()] if text and text.strip() else [])


def detect_speech_lang(text: str, hint_lang: str = "en") -> str:
    """
    Determines the best TTS voice language:
    - 'pa' for Gurmukhi Punjabi
    - 'hi' for Devanagari Hindi
    - 'en' for English / Hinglish
    """
    text = text or ""
    # Gurmukhi script check
    if re.search(r"[\u0A00-\u0A7F]", text):
        return "pa"

    # Devanagari script check (excluding Indic full-stop dandas U+0964 & U+0965)
    if re.search(r"[\u0900-\u0963\u0970-\u097F]", text):
        return "hi"

    # Hint check
    if hint_lang in ("pa", "pa_native"):
        return "pa"
    if hint_lang in ("hi", "hi_native"):
        return "hi"
    if hint_lang in ("en", "en-IN"):
        return "en"

    try:
        from chatbot.translator import ROMAN_HINDI_MARKERS, ROMAN_PUNJABI_MARKERS
        tokens = set(re.findall(r"[a-zA-Z]+", text.lower()))
        if tokens & ROMAN_PUNJABI_MARKERS:
            return "pa"
        if tokens & ROMAN_HINDI_MARKERS:
            return "hi"
    except Exception:
        pass

    return "en"


def generate_speech_audio(text: str, lang: str = "auto") -> tuple[bytes | None, str]:
    """
    Generates high-definition MP3 audio using Google TTS.
    Caches audio on disk to provide instant playback on repeated queries.
    Returns (audio_bytes, mime_type) or (None, error_str).
    """
    cleaned = clean_text_for_speech(text)
    if not cleaned:
        return None, "Empty text for speech."

    if not gTTS:
        return None, "gTTS library is not installed."

    resolved_lang = detect_speech_lang(cleaned, hint_lang=lang)

    # Generate MD5 cache key
    cache_key = hashlib.md5(f"{resolved_lang}:{cleaned}".encode("utf-8")).hexdigest()
    cache_path = os.path.join(CACHE_DIR, f"{cache_key}.mp3")

    if os.path.exists(cache_path):
        try:
            with open(cache_path, "rb") as f:
                return f.read(), "audio/mpeg"
        except Exception:
            pass

    try:
        if resolved_lang == "pa":
            tts = gTTS(text=cleaned, lang="pa", slow=False)
        elif resolved_lang == "hi":
            tts = gTTS(text=cleaned, lang="hi", slow=False)
        else:
            try:
                tts = gTTS(text=cleaned, lang="en", tld="co.in", slow=False)
            except Exception:
                tts = gTTS(text=cleaned, lang="en", slow=False)

        fp = io.BytesIO()
        tts.write_to_fp(fp)
        audio_data = fp.getvalue()

        # Cache file
        try:
            with open(cache_path, "wb") as f:
                f.write(audio_data)
        except Exception:
            pass

        return audio_data, "audio/mpeg"

    except Exception as e:
        try:
            tts = gTTS(text=cleaned, lang="en" if resolved_lang == "en" else resolved_lang, slow=False)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            return fp.getvalue(), "audio/mpeg"
        except Exception as e2:
            return None, f"Speech generation error: {e2}"


def transcribe_audio_bytes(
    audio_bytes: bytes,
    mime_type: str = "audio/webm",
    hint_lang: str = "auto"
) -> tuple[str, str, float]:
    """
    Transcribes student spoken audio using Gemini Multimodal Audio model.
    Supports Punjabi (Gurmukhi & Roman Punjabi/Pinglish), Hindi (Devanagari & Roman Hindi/Hinglish), and English.
    Prevents corrupting Punjabi/Hindi words (e.g. 'dasso' -> 'that's so').
    Returns (transcript_text, detected_language, confidence).
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return "", "unknown", 0.0

    if not genai or not genai_types or not GEMINI_API_KEY:
        return "", "unknown", 0.0

    clean_mime = mime_type.split(";")[0].strip() or "audio/webm"
    if clean_mime not in {"audio/webm", "audio/mp3", "audio/mpeg", "audio/wav", "audio/ogg", "audio/x-wav", "audio/aac", "audio/mp4"}:
        clean_mime = "audio/webm"

    system_instruction = (
        "You are an expert, multilingual speech-to-text recognition system designed for students at Guru Nanak Dev Engineering College (GNDEC), Ludhiana, Punjab.\n"
        "Students talk in Punjabi (Gurmukhi or Roman Punjabi / Pinglish), Hindi (Devanagari or Roman Hindi / Hinglish), and English.\n"
        "Listen to the audio and transcribe the exact spoken words faithfully.\n"
        "STRICT RULES:\n"
        "1. NEVER autocorrect Punjabi or Hindi words into unrelated English soundalike words. For example, 'dasso' must never be turned into 'that's so' or 'the saw'. Words like 'dasso', 'kive ho', 'chahida', 'kiddan', 'batao', 'kaise ho', 'kithe', 'kado', 'timetable', 'datesheet', 'syllabus' must be preserved exactly as spoken.\n"
        "2. If spoken in Punjabi Gurmukhi, transcribe in Gurmukhi Punjabi. If spoken in Pinglish / Roman Punjabi, transcribe in clean Roman Punjabi or Gurmukhi.\n"
        "3. If spoken in Hindi Devanagari, transcribe in Hindi. If spoken in Hinglish / Roman Hindi, transcribe in clean Hindi or Hinglish.\n"
        "4. If spoken in English, transcribe in English.\n"
        "5. If the audio is silent or only background noise without speech, output NO_SPEECH.\n"
        "6. Return ONLY the transcribed text. Do NOT include markdown explanations, quotes, or conversational filler."
    )

    prompt = "Transcribe the spoken audio according to instructions."
    if hint_lang and hint_lang != "auto":
        prompt += f" Hint: The user selected language preference is '{hint_lang}'."

    client = genai.Client(api_key=GEMINI_API_KEY)
    for model_name in ["gemini-2.5-flash", "gemini-flash-lite-latest", "gemini-2.0-flash"]:
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=[
                    genai_types.Part.from_bytes(data=audio_bytes, mime_type=clean_mime),
                    prompt,
                ],
                config=genai_types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.0,
                )
            )
            text = getattr(resp, "text", "") or ""
            text = text.strip()
            if text.upper() in {"NO_SPEECH", "NO SPEECH", "SILENCE", "NONE", ""}:
                return "", "unknown", 0.0

            det_lang = detect_speech_lang(text, hint_lang=hint_lang)
            return text, det_lang, 0.95
        except Exception as e:
            print(f"STT error with {model_name}:", e)
            continue

    return "", "unknown", 0.0


