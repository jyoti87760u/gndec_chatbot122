import re
from chatbot.intents import INTENT_KEYWORDS, get_json_match, map_tag_to_runtime_intent
from chatbot.translator import choose_language, normalize_multilingual_text

DEPT_ALIASES = {
    "computer science": "CSE",
    "computer science engineering": "CSE",
    "cse": "CSE",
    "cs": "CSE",
    "ਸੀਐਸਈ": "CSE",
    "ਸੀ ਐਸ ਈ": "CSE",
    "ਕੰਪਿਊਟਰ ਸਾਇੰਸ": "CSE",
    "ਕੰਪਿਊਟਰ": "CSE",
    "सीएसई": "CSE",
    "सी एस ई": "CSE",
    "कंप्यूटर साइंस": "CSE",
    "कंप्यूटर": "CSE",

    "electronics and communication": "ECE",
    "electronics": "ECE",
    "ece": "ECE",
    "ਈਸੀਈ": "ECE",
    "ਈ ਸੀ ਈ": "ECE",
    "ਇਲੈਕਟ੍ਰਾਨਿਕਸ": "ECE",
    "ईसीई": "ECE",
    "ई सी ई": "ECE",
    "इलेक्ट्रॉनिक्स": "ECE",

    "electrical engineering": "EE",
    "electrical": "EE",
    "ee": "EE",
    "ਈਈ": "EE",
    "ਈ ਈ": "EE",
    "ਇਲੈਕਟ੍ਰੀਕਲ": "EE",
    "ईई": "EE",
    "ई ई": "EE",
    "इलेक्ट्रिकल": "EE",

    "information technology": "IT",
    "it": "IT",
    "ਆਈਟੀ": "IT",
    "ਆਈ ਟੀ": "IT",
    "ਇਨਫਰਮੇਸ਼ਨ ਟੈਕਨਾਲੋਜੀ": "IT",
    "आईटी": "IT",
    "आई टी": "IT",
    "इंफॉर्मेशन टेक्नोलॉजी": "IT",

    "civil engineering": "CIVIL",
    "civil": "CIVIL",
    "ce": "CIVIL",
    "ਸਿਵਲ": "CIVIL",
    "ਸਿਵਲ ਇੰਜੀਨੀਅਰਿੰਗ": "CIVIL",
    "सिविल": "CIVIL",
    "सिविल इंजीनियरिंग": "CIVIL",

    "mechanical engineering": "MECHANICAL",
    "mechanical": "MECHANICAL",
    "mech": "MECHANICAL",
    "me": "MECHANICAL",
    "ਮਕੈਨੀਕਲ": "MECHANICAL",
    "ਮਕੈਨੀਕਲ ਇੰਜੀਨੀਅਰਿੰਗ": "MECHANICAL",
    "मैकेनिकल": "MECHANICAL",
    "मैकेनिकल इंजीनियरिंग": "MECHANICAL",

    "applied sciences": "APPSC",
    "applied science": "APPSC",
    "appsc": "APPSC",

    "mba": "MBA",
    "business administration": "MBA",
    "management": "MBA",

    "mca": "MCA",
    "computer applications": "MCA",
    "bca": "MCA",

    "architecture": "ARCH",
    "school of architecture": "ARCH",
    "b.arch": "ARCH",
    "barch": "ARCH",
}

SECTIONS = ["A", "B", "C", "D", "E", "F"]

TEACHER_TRIGGER_WORDS = {
    "teacher", "teachers", "faculty", "sir", "madam", "mam", "maam",
    "professor", "prof", "pf", "dr", "timetable", "schedule", "routine",
    "time", "table", "show", "give", "me", "of", "for", "ka", "ki", "ke",
    "da", "di", "de", "please", "batao", "dasso", "kholo", "dikhao", "do",
    "teacher timetable", "faculty timetable",
}

NON_TEACHER_QUERY_WORDS = {
    "hostel", "admission", "admissions", "exam", "exams", "examination",
    "result", "results", "holiday", "holidays", "calendar", "calender",
    "notice", "notices", "principal", "fees", "fee", "library", "syllabus",
    "placement", "placements", "portal", "bonafide", "certificate", "certificates",
    "girls", "boys", "cafeteria", "canteen", "lipton", "blueberry", "oat", "sre",
    "datesheet", "attendance", "shortage", "detained", "detention",
}

# Catalog of verified CSE faculty members (longest match first)
KNOWN_CSE_TEACHERS = [
    ("parminder singh", "Dr. Parminder Singh"),
    ("kiranjyoti", "Dr. Kiranjyoti"),
    ("kiran jyoti", "Dr. Kiranjyoti"),
    ("jasbir singh saini", "Pf. Jasbir Singh Saini"),
    ("jasbir saini", "Pf. Jasbir Singh Saini"),
    ("amanpreet singh brar", "Pf. Amanpreet Singh Brar"),
    ("amanpreet brar", "Pf. Amanpreet Singh Brar"),
    ("amandeep kaur sohal", "Pf. Amandeep Kaur Sohal"),
    ("amandeep sohal", "Pf. Amandeep Kaur Sohal"),
    ("manjot kaur gill", "Pf. Manjot Kaur Gill"),
    ("manjot gill", "Pf. Manjot Kaur Gill"),
    ("priyanka arora", "Pf. Priyanka Arora"),
    ("daljit singh", "Pf. Daljit Singh"),
    ("kamaldeep kaur", "Pf. Kamaldeep Kaur"),
    ("kamaldeep", "Pf. Kamaldeep Kaur"),
    ("inderjit singh", "Pf. Inderjit Singh"),
    ("manpreet kaur mand", "Pf. Manpreet Kaur Mand"),
    ("manpreet mand", "Pf. Manpreet Kaur Mand"),
    ("hardeep singh kang", "Pf. Hardeep Singh Kang"),
    ("hardeep kang", "Pf. Hardeep Singh Kang"),
    ("goldendeep kaur", "Pf. Goldendeep Kaur"),
    ("goldendeep", "Pf. Goldendeep Kaur"),
    ("harkomalpreet kaur", "Pf. Harkomalpreet Kaur"),
    ("harkomalpreet", "Pf. Harkomalpreet Kaur"),
    ("satinderpal singh", "Pf. Satinderpal Singh"),
    ("jaswant singh taur", "Pf. Jaswant Singh Taur"),
    ("jaswant taur", "Pf. Jaswant Singh Taur"),
    ("preetkamal singh", "Pf. PreetKamal Singh"),
    ("preetkamal", "Pf. PreetKamal Singh"),
    ("harminder kaur", "Pf. Harminder Kaur"),
    ("kawaljeet kaur", "Pf. Kawaljeet Kaur"),
    ("satwinderjit kaur", "Pf. Satwinderjit Kaur"),
    ("akshay girdhar", "Dr. Akshay Girdhar"),
    ("sachin bagga", "Pf. Sachin Bagga"),
    ("vivek thapar", "Pf. Vivek Thapar"),
    ("diana nagpal", "Pf. Diana Nagpal"),
    ("jasdeep kaur", "Pf. Jasdeep Kaur"),
    ("jasmine kaur", "Pf. Jasmine Kaur"),
    ("kapil sharma", "Pf. Kapil Sharma"),
    ("amit jain", "Pf. Amit Jain"),
    ("kuljit kaur", "Pf. Kuljit Kaur"),
    ("sita rani", "Pf. Sita Rani"),
    ("lakhvir kaur", "Pf. Lakhvir Kaur"),
    ("maninder kaur", "Pf. Maninder Kaur"),
    ("palak sood", "Pf. Palak Sood"),
    ("khushi dhunna", "Pf. Khushi Dhunna"),
    ("jagdeep kaur", "Pf. Jagdeep Kaur"),
    ("kajal chugh", "Pf. Kajal Chugh"),
    ("shailja", "Pf. Shailja"),
    ("meetali", "Pf. Meetali"),
    ("harshim", "Pf. Harshim"),
    ("nancy", "Pf. Nancy"),
    ("aashish", "Pf. Aashish"),
    ("sandeep", "Pf. Sandeep"),
    ("ekuspreet", "Er. Ekuspreet"),
    ("sumanpreet", "Pf. Sumanpreet"),
    ("harsimran", "Er. Harsimran"),
    ("sukhminder", "Pf. Sukhminder"),
    ("gagandeep", "Pf. Gagandeep"),
    ("khushkaran", "Er. Khushkaran"),
    ("hitika", "Pf. Hitika"),
    ("ishwinder", "Er. Ishwinder"),
    ("shreya", "Pf. Shreya"),
    ("neeraj", "Pf. Neeraj"),
    ("jasjit", "Er. Jasjit"),
    ("komalpreet", "Pf. Komalpreet"),
    ("ranbir", "Er. Ranbir"),
    ("parminder", "Dr. Parminder Singh"),
]

NAME_QUERY_STOPWORDS = {
    "about", "college", "infrastructure", "courses", "course", "offered",
    "offer", "available", "facilities", "facility", "campus", "details",
    "detail", "information", "info", "tell", "explain", "describe", "list",
    "show", "what", "which", "where", "when", "why", "how", "can", "could",
    "should", "please", "gndec", "sports", "cafeteria", "canteen",
    "mess", "oat", "theatre", "theater", "open", "air", "programs", "branches",
    "stream", "streams", "labs", "lab", "institute", "university",
    "cse", "ece", "ee", "it", "ce", "me", "appsc", "civil", "mechanical",
    "electrical", "electronics", "computer", "science", "engineering",
    "mse", "mst", "ese", "datesheet", "datehseet", "date", "sheet", "exam",
    "exams", "syllabus", "student", "students", "class", "classes", "group",
    "groups", "section", "sections", "semester", "sem", "year", "batch",
    "btech", "mtech", "mba", "mca", "bca", "bba", "theory", "practical",
    "iska", "iski", "iske", "uska", "uski", "uske", "unka", "unki", "unke",
    "ehda", "ehdi", "ehde", "ihda", "ihdi", "ihde", "ohda", "ohdi", "ohde",
    "kise", "kisko", "kis", "kaun", "kaunsa", "kaunsi", "kehda", "kehdi",
    "pdf", "file", "download", "link", "doc", "document", "circular",
    "wala", "wali", "wale", "karo", "kardo", "send", "share", "de", "diyo",
    "chahida", "chahiye", "mang", "latest", "new", "do", "kholo", "dikhao",
}


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = normalize_multilingual_text(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def safe_debug_text(value: str) -> str:
    try:
        return str(value).encode("cp1252", errors="replace").decode("cp1252")
    except Exception:
        return repr(value)


def detect_response_language(raw_text: str, language: str) -> str:
    raw_text = raw_text or ""
    # Gurmukhi script check must always come first to accurately detect Punjabi
    if re.search(r"[\u0A00-\u0A7F]", raw_text):
        return "pa_native"
    # Devanagari letters and vowels (exclude generic Indic full-stop dandas U+0964 & U+0965)
    if re.search(r"[\u0900-\u0963\u0970-\u097F]", raw_text):
        return "hi_native"
    if language in ("pa", "pinglish"):
        return "pa"
    if language in ("hi", "hinglish"):
        return "hi"
    return language


def detect_intent(text: str) -> str:
    lower = normalize_text(text)

    # Notices, circulars, announcements must not be hijacked by department/hod
    if any(w in lower for w in ["notice", "notices", "announcement", "circular", "circulars"]):
        return "notice"

    json_match = get_json_match(lower)

    if json_match:
        return map_tag_to_runtime_intent(json_match.get("tag"))

    for intent, words in INTENT_KEYWORDS.items():
        if any(w in lower for w in words):
            return intent

    # Fallback: if group like d1/d2/d3/d4 mentioned, likely timetable
    if re.search(r"d[1-4]", lower):
        return "timetable"

    return "general"


def extract_department(text: str):
    lower = normalize_text(text)

    # longest match first
    ordered = sorted(DEPT_ALIASES.items(), key=lambda x: len(x[0]), reverse=True)

    for key, value in ordered:
        token_pattern = r"\b" + re.escape(key).replace(r"\ ", r"\s+") + r"\b"
        compact_pattern = None

        # Only allow compact matching for multi-word or 3+ character aliases.
        # Very short aliases like "me", "ce", "it", and "ee" can appear inside
        # normal Hinglish/Hindi text and cause false department detection.
        if " " in key or len(key) >= 3:
            compact_pattern = r"(?<![a-z])" + re.escape(key).replace(r"\ ", "") + r"(?![a-z])"

        if len(key) < 3 and " " not in key:
            if key == "me":
                short_code_pattern = (
                    rf"\bd[1-4]\s*me(?:\s*[a-f])?\b|"
                    rf"\b(?:btech|b\.tech|mtech|m\.tech)\s+me\b|"
                    rf"\bme\s*(?:department|dept|branch|faculty|hod|lab|students?)\b|"
                    rf"\b(?:department|dept|branch|faculty|hod|lab)\s*(?:of\s+)?me\b"
                )
            elif key == "it":
                short_code_pattern = (
                    rf"\bd[1-4]\s*it(?:\s*[a-f])?\b|"
                    rf"\b(?:btech|b\.tech|mtech|m\.tech)\s+it\b|"
                    rf"\bit\s*(?:department|dept|branch|faculty|hod|lab|students?)\b|"
                    rf"\b(?:department|dept|branch|faculty|hod|lab)\s*(?:of\s+)?it\b"
                )
            else:
                short_code_pattern = (
                    rf"\bd[1-4]\s*{re.escape(key)}(?:\s*[a-f])?\b|"
                    rf"\b{re.escape(key)}\s*(?:department|dept|branch|faculty|hod|lab|timetable|schedule|section|class)\b|"
                    rf"\b(?:department|dept|branch|faculty|hod|lab|timetable|schedule|class)\s*(?:of\s+)?{re.escape(key)}\b"
                )
            if re.search(short_code_pattern, lower):
                return value
            continue

        if re.search(token_pattern, lower) or (compact_pattern and re.search(compact_pattern, lower)):
            return value

    return None


def extract_group(text: str):
    lower = normalize_text(text)

    # Catches 7th sem, 8th sem, 4th year, final year -> D4
    if re.search(r"\b(?:7th|8th|seventh|eighth|7|8)\s*(?:sem|semester)\b|\b(?:4th|fourth)\s*year\b|\bfinal\s*year\b", lower):
        return "D4"

    # Catches 5th sem, 6th sem, 3rd year -> D3
    if re.search(r"\b(?:5th|6th|fifth|sixth|5|6)\s*(?:sem|semester)\b|\b(?:3rd|third)\s*year\b", lower):
        return "D3"

    # Catches 3rd sem, 4th sem, 2nd year -> D2
    if re.search(r"\b(?:3rd|4th|third|fourth|3|4)\s*(?:sem|semester)\b|\b(?:2nd|second)\s*year\b", lower):
        return "D2"

    # Catches 1st sem, 2nd sem, 1st year, first year -> D1
    if re.search(r"\b(?:1st|2nd|first|second|1|2)\s*(?:sem|semester)\b|\b(?:1st|first)\s*year\b|\bfreshers?\b|\bfreshm[ae]n\b", lower):
        return "D1"

    # catches d1, d2, d3, d4 even in smashed text like d2csa
    m = re.search(r"\bd[1-4]\b|d[1-4][a-z0-9]", lower)
    if m:
        return m.group(0)[:2].upper()

    return None


def extract_section(text: str):
    upper = normalize_text(text).upper().strip()

    # 1. standalone section letter
    for sec in SECTIONS:
        if re.search(rf"\b{sec}\b", upper):
            return sec

    # 2. smashed formats like D2CSA / D3CSEB / D4CSD
    m = re.search(r"D[1-4](?:CSE|CS|ECE|EE|IT|CE|ME|APPSC|AS)?([A-F])$", upper)
    if m:
        return m.group(1)

    return None


def build_aliases(group, dept, section):
    aliases = []

    if not group or not dept:
        return aliases

    short = dept
    if dept == "CSE":
        short = "CS"
    elif dept == "CIVIL":
        short = "CE"
    elif dept == "MECHANICAL":
        short = "ME"
    elif dept == "APPSC":
        short = "AS"

    if section:
        aliases.extend([
            f"{group} {short} {section}",
            f"{group}{short}{section}",
            f"{group} {dept} {section}",
            f"{group}{dept}{section}",
        ])

    aliases.extend([
        f"{group} {short}",
        f"{group}{short}",
        f"{group} {dept}",
        f"{group}{dept}",
    ])

    # remove duplicates while preserving order
    unique_aliases = []
    seen = set()

    for alias in aliases:
        normalized = alias.upper().strip()
        if normalized not in seen:
            seen.add(normalized)
            unique_aliases.append(alias)

    return unique_aliases


def extract_teacher_name(text: str, intent: str = "", json_tag: str = ""):
    raw = (text or "").strip()
    if not raw:
        return None

    normalized = normalize_text(raw)
    if not normalized:
        return None

    if re.search(r"\bd[1-4]\b", normalized):
        return None

    if json_tag and json_tag not in {"timetable", "faculty_list", "hod_info"}:
        return None

    if intent and intent not in {"timetable", "department"}:
        return None

    # 1. First check verified CSE faculty catalog (instant exact match)
    for alias_key, full_name in KNOWN_CSE_TEACHERS:
        if re.search(rf"\b{re.escape(alias_key)}\b", normalized, flags=re.IGNORECASE):
            return alias_key

    # 2. Check for explicit teacher query markers
    explicit_teacher_query = any(re.search(rf"\b{re.escape(word)}\b", normalized) for word in [
        "teacher", "teachers", "faculty", "sir", "madam", "mam", "maam",
        "prof", "professor", "dr", "pf"
    ])

    query_tokens = set(re.findall(r"[a-z0-9]+", normalized))
    if not explicit_teacher_query:
        if query_tokens.intersection(NON_TEACHER_QUERY_WORDS):
            return None
        if not ("timetable" in normalized or "schedule" in normalized):
            return None

    cleaned = normalized
    cleaned = re.sub(r"\b(?:teacher|teachers|faculty|sir|madam|mam|maam|professor|prof|pf|dr)\b", " ", cleaned)
    cleaned = re.sub(r"\b(?:timetable|schedule|routine|show|give|me|of|for|ka|ki|ke|da|di|de|please|batao|dasso|kholo|dikhao|do|details|bhejo|send|share)\b", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    tokens = [token for token in cleaned.split() if token.isalpha()]
    if not tokens or len(tokens) > 4:
        return None

    if len(tokens) == 1 and len(tokens[0]) < 4:
        return None

    if any(token in NAME_QUERY_STOPWORDS for token in tokens):
        return None

    if explicit_teacher_query or len(tokens) >= 2:
        return " ".join(tokens)

    return None


def parse_query(text: str, ui_language: str = "auto", history: list = None) -> dict:
    raw_text = (text or "").strip()
    text = normalize_text(raw_text)
    json_match = get_json_match(text)

    dept = extract_department(text)
    group = extract_group(text)
    section = extract_section(text)
    intent = detect_intent(text)

    # Contextual follow-up resolution:
    prev_query = ""
    prev_intent = ""
    prev_dept = ""
    prev_group = ""
    prev_assistant_reply = ""
    if history:
        for turn in reversed(history[-6:]):
            turn_text = turn.get("text") or turn.get("content") or ""
            role = turn.get("role", "")
            if role == "assistant" and not prev_assistant_reply:
                prev_assistant_reply = turn_text
            elif role == "user":
                if not prev_query:
                    prev_query = turn_text
                if not prev_dept:
                    prev_dept = extract_department(normalize_text(turn_text))
                if not prev_group:
                    prev_group = extract_group(normalize_text(turn_text))
                if not prev_intent:
                    p_intent = detect_intent(normalize_text(turn_text))
                    if p_intent != "general":
                        prev_intent = p_intent

    # High-precision follow-up detection for demonstrative and pronoun queries
    wants_pdf = (any(kw in text for kw in ["pdf", "file", "download", "link"]) and (
        any(kw in text for kw in ["iska", "uska", "ehda", "ihda", "ohda", "do", "de", "bhejo", "send", "kardo", "chahida", "chahiye"]) or len(text.split()) <= 4
    ))
    is_latest_followup = any(kw in text for kw in ["latest wala", "latest wali", "new wala", "naya wala", "latest notice", "latest"])
    is_cse_followup = any(kw in text for kw in ["cse wala", "cse wali", "cs wala", "cse ka", "cse ki"])

    is_followup = (len(text.split()) <= 6 and any(
        kw in text for kw in [
            "which one", "which ones", "what about", "who is", "who are",
            "kaunse", "kehde", "batao", "dasso", "scene", "fees", "fee",
            "warden", "rules", "timing", "timings", "available", "hai kya", "kitna", "kitni",
            "iska", "iski", "iske", "uska", "uski", "uske", "ehda", "ihda", "ohda",
            "pdf", "file", "download", "link", "latest wala", "latest", "cse wala", "cs wala"
        ]
    )) or wants_pdf or is_latest_followup or is_cse_followup

    if is_cse_followup:
        dept = "CSE"

    if (intent == "general" or is_followup) and prev_intent:
        if intent == "general":
            intent = prev_intent
    if prev_intent == "timetable" and (dept or group or section):
        intent = "timetable"
    if not dept and prev_dept and (intent in ["timetable", "department", "notice"] or is_followup or group or section):
        dept = prev_dept
    if not group and prev_group and (intent in ["timetable"] or is_followup):
        group = prev_group

    # Order-independent timetable parsing integration
    is_exam_schedule = any(w in text for w in ["exam", "examination", "datesheet", "date sheet", "mid sem", "end sem"])
    try:
        from chatbot.timetable_engine import parse_timetable_query
        tt_info = parse_timetable_query(raw_text, history=history)
        if not is_exam_schedule and (intent == "timetable" or any(k in text for k in ["timetable", "time table", "schedule", "routine"]) or (tt_info.get("group") and (tt_info.get("department") or tt_info.get("section")))):
            intent = "timetable"
            if tt_info.get("department"):
                dept = tt_info["department"]
            if tt_info.get("group"):
                group = tt_info["group"]
            if tt_info.get("section"):
                section = tt_info["section"]
            if tt_info.get("aliases"):
                aliases = tt_info["aliases"]
            else:
                aliases = build_aliases(group, dept, section)
        else:
            aliases = build_aliases(group, dept, section)
    except Exception as e:
        print("timetable parser integration error:", e)
        aliases = build_aliases(group, dept, section)

    teacher_name = extract_teacher_name(raw_text, intent=intent, json_tag=json_match.get("tag") if json_match else "")
    language = choose_language(ui_language, raw_text)
    response_language = detect_response_language(raw_text, language)

    # Ambiguity detection for underspecified voice/text queries
    is_ambiguous = False
    clarification_message = None
    clarification_suggestions = []

    if teacher_name:
        intent = "timetable"
        if not dept:
            dept = "CSE"
        is_ambiguous = False
    elif intent == "timetable" and not dept and not group and not teacher_name:
        is_ambiguous = True
        clarification_suggestions = ["CSE D2", "Mechanical", "Civil", "ECE", "Electrical", "IT"]
        if language == "hi" or response_language == "hi_native":
            clarification_message = "आप किस डिपार्टमेंट और सेमेस्टर का टाइमटेबल देखना चाहते हैं? (जैसे: CSE D2, ECE, Mechanical, Civil, या Electrical?)"
        elif language == "pa" or response_language == "pa_native":
            clarification_message = "ਤੁਸੀਂ ਕਿਹੜੇ ਵਿਭਾਗ ਅਤੇ ਸਮੈਸਟਰ ਦਾ ਟਾਈਮਟੇਬਲ ਦੇਖਣਾ ਚਾਹੁੰਦੇ ਹੋ? (ਜਿਵੇਂ: CSE D2, ECE, Mechanical, Civil, ਜਾਂ Electrical?)"
        else:
            clarification_message = "Which department and semester timetable would you like to see? (For example: CSE 2nd Year / D2, ECE, Mechanical, Civil, or Electrical?)"

    elif intent == "syllabus" and not dept and not group:
        is_ambiguous = True
        clarification_suggestions = ["B.Tech CSE", "B.Tech Mechanical", "B.Tech Civil", "B.Tech ECE", "B.Tech IT"]
        if language == "hi" or response_language == "hi_native":
            clarification_message = "आप किस डिपार्टमेंट और सेमेस्टर का सिलेबस देखना चाहते हैं? (जैसे: B.Tech CSE, Mechanical, Civil, या IT?)"
        elif language == "pa" or response_language == "pa_native":
            clarification_message = "ਤੁਸੀਂ ਕਿਹੜੀ ਬ੍ਰਾਂਚ ਅਤੇ ਸਮੈਸਟਰ ਦਾ ਸਿਲੇਬਸ ਦੇਖਣਾ ਚਾਹੁੰਦੇ ਹੋ? (ਜਿਵੇਂ: B.Tech CSE, Mechanical, Civil, ਜਾਂ IT?)"
        else:
            clarification_message = "Which department and semester syllabus are you looking for? (For example: B.Tech CSE, Mechanical, Civil, or IT?)"

    print("\n--- PARSER DEBUG ---")
    print(f"Raw Input:     '{safe_debug_text(raw_text)}'")
    print(f"Normalized:    '{safe_debug_text(text)}'")
    print(f"Intent:        {intent}")
    print(f"Department:    {dept}")
    print(f"Group:         {group}")
    print(f"Section:       {section}")
    print(f"Aliases:       {aliases}")
    print(f"Teacher:       {safe_debug_text(teacher_name)}")
    print(f"Ambiguous:     {is_ambiguous}")
    print(f"Language:      {language}")
    print(f"Response:      {response_language}")
    print(f"JSON Tag:      {json_match.get('tag') if json_match else None}")
    print("--------------------\n")

    return {
        "raw": raw_text,
        "original": raw_text,
        "normalized": text,
        "language": language,
        "response_language": response_language,
        "intent": intent,
        "department": dept,
        "group": group,
        "section": section,
        "aliases": aliases,
        "teacher_name": teacher_name,
        "is_ambiguous": is_ambiguous,
        "clarification_message": clarification_message,
        "clarification_suggestions": clarification_suggestions,
        "json_tag": json_match.get("tag") if json_match else None,
        "json_category": json_match.get("category") if json_match else None,
        "json_answer_mode": json_match.get("answer_mode") if json_match else None,
        "json_links": (json_match.get("links") or []) if json_match else [],
        "json_responses": (json_match.get("responses") or []) if json_match else [],
        "history": history or [],
        "is_followup": is_followup,
        "wants_pdf": wants_pdf,
        "is_latest_followup": is_latest_followup,
        "prev_query": prev_query,
        "prev_assistant_reply": prev_assistant_reply,
    }
