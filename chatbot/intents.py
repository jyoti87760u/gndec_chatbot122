import json
import os

# =========================
# INTENT KEYWORDS
# =========================
INTENT_KEYWORDS = {
    "greeting": ["hi", "hello", "hey", "namaste", "sat sri akal", "good morning", "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "ਨਮਸਤੇ", "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ"],
    "goodbye": ["bye", "goodbye", "thanks", "thank you", "exit", "stop", "ਧੰਨਵਾਦ", "ਸ਼ੁਕਰੀਆ"],
    "timetable": [
        "timetable", "time table", "schedule", "routine", "class timetable",
        "ਟਾਈਮ ਟੇਬਲ", "ਟਾਈਮਟੇਬਲ", "ਟਾਈਮ-ਟੇਬਲ", "ਸਮਾਂ ਸਾਰਣੀ",
        "टाइम टेबल", "टाइमटेबल", "टाइम-टेबल", "समयसारिणी", "समय सारिणी"
    ],
    "academic_calendar": [
        "academic calendar", "calendar", "holiday list", "holidays",
        "ਕੈਲੰਡਰ", "ਅਕਾਦਮਿਕ ਕੈਲੰਡਰ", "ਛੁੱਟੀਆਂ", "ਛੁੱਟੀ",
        "कैलेंडर", "छुट्टियां", "अवकाश", "छुट्टी"
    ],
    "fees": [
        "fee", "fees", "fee structure", "payment", "scholarship", "pms scholarship", "fee waiver",
        "ਫੀਸ", "ਫੀਸਾਂ", "ਕਾਲਜ ਫੀਸ", "ਸਮੈਸਟਰ ਫੀਸ", "ਵਜ਼ੀਫ਼ਾ", "ਵਜੀਫਾ", "ਸਕਾਲਰਸ਼ਿਪ", "ਸਕਾਲਰਸ਼ਿਪਾਂ",
        "फीस", "शुल्क", "छात्रवृत्ति", "स्कॉलरशिप"
    ],
    "admission": [
        "admission", "apply", "programs", "course", "eligibility", "counselling", "documents",
        "ਦਾਖਲਾ", "ਦਾਖਲੇ", "ਦਾਖ਼ਲਾ", "ਦਾਖ਼ਲੇ", "ਦਾਖਲਾ ਪ੍ਰਕਿਰਿਆ", "ਐਡਮਿਸ਼ਨ", "ਐਡਮਿਸ਼ਨਾਂ", "ਯੋਗਤਾ",
        "ਕੌਂਸਲਿੰਗ", "ਕਾਉਂਸਲਿੰਗ", "ਦਸਤਾਵੇਜ਼", "ਦਸਤਾਵੇਜ", "ਕਾਗਜ਼ਾਤ",
        "दाखिला", "दाखिले", "प्रवेश", "एडमिशन", "पात्रता", "योग्यता", "काउंसलिंग", "दस्तावेज"
    ],
    "library": [
        "library", "books", "digital library", "opac", "fine", "book bank",
        "ਲਾਇਬ੍ਰੇਰੀ", "ਲਾਇਬਰੇਰੀ", "ਪੁਸਤਕਾਲਾ", "ਕਿਤਾਬਾਂ", "ਕਿਤਾਬ",
        "लाइब्रेरी", "पुस्तकालय", "किताबें", "किताब"
    ],
    "hostel": [
        "hostel", "warden", "hostel rules", "mess", "caretaker", "chief warden", "room",
        "हॉस्टल", "होस्टल", "छात्रावास", "ਵਾਰਡਨ", "ਹੋਸਟਲ", "ਹੌਸਟਲ", "ਹੋਸਟਲਾਂ", "ਹੌਸਟਲਾਂ",
        "ਗਰਲਜ਼", "ਗਰਲਸ", "गर्ल्स", "ਬੁਆਏਜ਼", "ਬੁਆਇਜ਼", "बॉयज", "बॉयज़", "ਕੁੜੀਆਂ", "ਮੁੰਡਿਆਂ",
        "ਮੈਸ", "ਮੈੱਸ", "ਮੇਸ", "ਮੇੱਸ", "ਮੈਸ ਦਾ ਖਾਣਾ", "ਮੈਸ ਬਿੱਲ", "ਮੈਸ ਚਾਰਜਿਸ", "ਮੈਸ ਫੀਸ", "ਕਮਰਾ", "ਕਮਰੇ"
    ],
    "department": [
        "department", "hod", "faculty", "lab", "contact",
        "ਡਿਪਾਰਟਮੈਂਟ", "ਵਿਭਾਗ", "विभाग", "डिपार्टमेंट", "ਐਚਓਡੀ", "ਐਚ ਓ ਡੀ", "ਵਿਭਾਗ ਮੁਖੀ",
        "एचओडी", "विभागाध्यक्ष", "ਪ੍ਰੋਫੈਸਰ", "ਅਧਿਆਪਕ", "ਫੈਕਲਟੀ", "ਪ੍ਰਿੰਸੀਪਲ", "ਡਾਇਰੈਕਟਰ"
    ],
    "notice": [
        "notice", "notices", "circular", "announcement",
        "ਨੋਟਿਸ", "ਸਰਕੂਲਰ", "ਐਲਾਨ", "ਸੂਚਨਾ", "नोटिस", "सर्कुलर", "सूचना"
    ],
    "exams": [
        "date sheet", "datesheet", "datehseet", "examination", "mse", "mst", "mse-1", "mse-2",
        "mst-1", "mst-2", "mid sem", "mid semester", "end semester", "admit card", "re-evaluation", "re evaluation", "reevaluation", "rechecking", "backlog",
        "ਡੇਟ ਸ਼ੀਟ", "ਡੇਟਸ਼ੀਟ", "ਡੇਟ-ਸ਼ੀਟ", "ਡੇਟ ਸੀਟ", "ਡੇਟਸੀਟ", "ਇਮਤਿਹਾਨ", "ਪਰੀਖਿਆ", "ਪ੍ਰੀਖਿਆ", "ਪੇਪਰ",
        "ਐਡਮਿਟ ਕਾਰਡ", "ਰੋਲ ਨੰਬਰ ਸਲਿੱਪ", "ਰੀਵੈਲੂਏਸ਼ਨ", "ਰੀ-ਇਵੈਲੂਏਸ਼ਨ", "ਬੈਕਲਾਗ", "ਰੀਅਪੀਅਰ", "ਸਪਲੀ",
        "डेट शीट", "डेटशीट", "इम्तिहान", "परीक्षा", "परीक्षाएं", "एडमिट कार्ड", "रीएवैल्यूएशन", "बैकलॉग"
    ],
    "results": [
        "result", "results", "marks", "grade card", "sgpa", "cgpa",
        "ਨਤੀਜਾ", "ਨਤੀਜੇ", "ਰਿਜ਼ਲਟ", "ਰਿਜਲਟ", "ਨੰਬਰ", "ਅੰਕ", "परिणाम", "रिजल्ट", "अंक"
    ],
    "syllabus": [
        "syllabus", "curriculum", "study material", "notes", "previous papers",
        "ਸਿਲੇਬਸ", "ਪਾਠਕ੍ਰਮ", "ਪਿਛਲੇ ਸਾਲ ਦੇ ਪੇਪਰ", "ਪੁਰਾਣੇ ਪੇਪਰ", "ਪ੍ਰਸ਼ਨ ਪੱਤਰ",
        "सिलेबस", "पाठ्यक्रम", "पुराने पेपर"
    ],
    "placements": [
        "placement", "placements", "tnp", "training", "internship", "job", "company", "package",
        "ਪਲੇਸਮੈਂਟ", "ਪਲੇਸਮੈਂਟਾਂ", "ਪਲੇਸਮੈਂਟ ਸੈੱਲ", "ਨੌਕਰੀ", "ਪੈਕੇਜ", "ਸਭ ਤੋਂ ਵੱਧ ਪੈਕੇਜ",
        "ਟ੍ਰੇਨਿੰਗ", "ਸਿਖਲਾਈ", "ਇੰਟਰਨਸ਼ਿਪ", "ਟੀ ਐਂਡ ਪੀ", "ਟੀਐਂਡਪੀ",
        "प्लेसमेंट", "ट्रेनिंग", "नौकरी", "पैकेज", "इंटरनशिप"
    ],
    "facilities": [
        "canteen", "dispensary", "medical", "gym", "sports", "bank", "atm", "oat",
        "ਕੰਟੀਨ", "ਕੈਂਟੀਨ", "ਕੈਫੇ", "ਸਪੋਰਟਸ", "ਖੇਡਾਂ", "ਖੇਡ ਵਿਭਾਗ", "ਗਰਾਊਂਡ", "ਜਿੰਮ",
        "ਡਿਸਪੈਂਸਰੀ", "ਹਸਪਤਾਲ", "ਦਵਾਈ", "ਓਏਟੀ", "ਬੈਂਕ", "ਏਟੀਐਮ", "ਡਾਕਖਾਨਾ",
        "कैंटीन", "स्पोर्ट्स", "खेल", "जिम", "डिस्पेंसरी", "अस्पताल"
    ],
    "events": ["fest", "genonext", "workshop", "club", "society", "technical event", "ਮੇਲਾ", "ਫੈਸਟ", "ਕਲੱਬ"],
    "certificates": [
        "bonafide", "transcript", "character certificate", "degree", "noc",
        "ਸਰਟੀਫਿਕੇਟ", "ਬੋਨਾਫਾਈਡ", "ਕਰੈਕਟਰ ਸਰਟੀਫਿਕੇਟ", "ਡਿਗਰੀ", "ਸਰਟੀਫਿਕੇਟਾਂ", "सर्टिफिकेट", "बोनाफाइड"
    ],
    "attendance": [
        "attendance", "absent", "present", "75%", "75 percent", "detained", "detention", "condonation",
        "shortage", "attendance requirement",
        "ਹਾਜ਼ਰੀ", "ਹਾਜਰੀ", "ਹਾਜ਼ਰੀ ਦੀ ਘਾਟ", "ਸ਼ਾਰਟੇਜ", "ਡੀਟੇਨ", "ਡੀਟੈਂਸ਼ਨ",
        "हाजिरी", "उपस्थिति", "शॉर्टेज", "डिटेन"
    ],
}

TAG_TO_RUNTIME_INTENT = {
    "admission_process": "admission",
    "admission_eligibility": "admission",
    "admission_documents": "admission",
    "admission_contact": "admission",
    "management_quota": "admission",
    "sre_exam": "admission",
    "principal_info": "college",
    "timetable": "timetable",
    "academic_calendar": "academic_calendar",
    "holiday_list": "academic_calendar",
    "syllabus_query": "syllabus",
    "previous_papers": "syllabus",
    "exam_datesheet": "exams",
    "makeup_exam_info": "exams",
    "re_evaluation": "exams",
    "admit_card": "exams",
    "backlog_form": "exams",
    "internal_marks": "results",
    "fee_structure": "fees",
    "fee_deadline": "fees",
    "late_fee": "fees",
    "online_fee_payment": "fees",
    "hod_info": "department",
    "faculty_list": "department",
    "department_website": "department",
    "lab_facilities": "department",
    "placement_stats_department": "placements",
    "btech_courses": "department",
    "hostel_warden": "hostel",
    "hostel_rules": "hostel",
    "hostel_fee": "hostel",
    "hostel_apply": "hostel",
    "cafeteria_info": "facilities",
    "sports_department": "facilities",
    "oat_info": "events",
    "library_access": "library",
    "latest_notices": "notice",
    "academic_portal": "department",
    "placement_support": "placements",
    "student_documents": "certificates",
    "admin_document_approval": "certificates",
    "administrator_contact": "certificates",
    "admission_overview": "admission",
    "boys_hostel": "hostel",
    "girls_hostel": "hostel",
    "hostel_general": "hostel",
    "college_location": "college",
    "college_name": "college",
    "courses_offered": "department",
    "exam_portal": "exams",
    "library_general": "library",
    "library_timings": "library",
    "notices": "notice",
    "official_website": "college",
    "greeting": "greeting",
    "goodbye": "goodbye",
    "thanks": "goodbye",
}

# =========================
# LOAD JSON FILES
# =========================
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
INTENTS_FILE = os.path.join(BASE_DIR, "intents.json")
SEED_DATASET_FILE = os.path.join(BASE_DIR, "data", "gndec_intent_dataset.json")
HIGH_SIGNAL_SHORT_TOKENS = {"oat", "sre", "opac", "mse", "mst", "ese"}
MATCH_STOPWORDS = {
    "the", "is", "a", "an", "of", "for", "to", "in", "on", "at",
    "what", "who", "where", "when", "how", "about", "tell", "show", "give",
    "me", "my", "do", "please", "details", "detail", "info", "information",
    "ke", "ki", "ka", "me", "mei", "mein", "bare", "baare", "batao", "dasso",
    "hai", "kya", "di", "da", "de", "barei", "baarei",
}


def load_primary_intents():
    if not os.path.exists(INTENTS_FILE):
        print("Warning: intents.json not found")
        return []

    try:
        with open(INTENTS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data.get("intents", [])
    except Exception as error:
        print("Error loading intents.json:", error)
        return []


def load_seed_intents():
    if not os.path.exists(SEED_DATASET_FILE):
        return []

    try:
        with open(SEED_DATASET_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception as error:
        print("Error loading gndec_intent_dataset.json:", error)
        return []

    flattened = []
    for category in data.get("categories", []):
        for item in category.get("intents", []):
            flattened.append({
                "tag": item.get("tag"),
                "patterns": item.get("patterns", []),
                "responses": [],
                "links": item.get("official_sources", []),
                "category": category.get("id"),
                "answer_mode": item.get("answer_mode"),
            })

    return flattened


def load_intents():
    primary = {item.get("tag"): item for item in load_primary_intents() if item.get("tag")}
    seed = load_seed_intents()

    merged = []
    seen = set()

    for item in seed:
        tag = item.get("tag")
        if tag and tag in primary:
            p_item = primary[tag]
            combined = {
                "tag": tag,
                "patterns": list(dict.fromkeys(item.get("patterns", []) + p_item.get("patterns", []))),
                "responses": p_item.get("responses", []),
                "links": item.get("links", []) or p_item.get("links", []),
                "category": item.get("category"),
                "answer_mode": item.get("answer_mode"),
            }
            merged.append(combined)
            seen.add(tag)
        else:
            merged.append(item)
            if tag:
                seen.add(tag)

    for tag, p_item in primary.items():
        if tag not in seen:
            merged.append(p_item)

    return merged


def map_tag_to_runtime_intent(tag: str) -> str:
    return TAG_TO_RUNTIME_INTENT.get(tag or "", "general")


# =========================
# MATCH QUERY WITH JSON
# =========================
def get_json_match(query: str):
    query = query.lower().strip()
    data = load_intents()

    best_match = None
    best_score = 0

    for item in data:
        patterns = item.get("patterns", [])
        score = 0
        query_words = {word for word in query.split() if word and word not in MATCH_STOPWORDS}

        for pattern in patterns:
            normalized = pattern.lower().strip()
            pattern_words = {word for word in normalized.split() if word and word not in MATCH_STOPWORDS}
            overlap = query_words.intersection(pattern_words)

            if normalized == query:
                score += 12
            elif normalized in query:
                score += 6

            score += len(overlap)
            score += 3 * len(overlap.intersection(HIGH_SIGNAL_SHORT_TOKENS))

        if score > best_score:
            best_score = score
            best_match = item

    return best_match if best_score >= 3 else None
