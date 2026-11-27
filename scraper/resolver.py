import json
import os
import re
from urllib.parse import urljoin, unquote

import requests
from bs4 import BeautifulSoup

from chatbot.translator import normalize_multilingual_text
from config import DEPARTMENTS, GNDEC, GNDEC_DEPARTMENT_LEADERSHIP, GNDEC_PRINCIPAL

try:
    from chatbot.knowledge_base import retrieve_gndec_context
except Exception:
    retrieve_gndec_context = None

try:
    from scraper.crawler import (
        search_indexed_documents,
        get_latest_cse_notice,
        extract_pdf_content,
        get_indexed_documents,
    )
except Exception:
    search_indexed_documents = None
    get_latest_cse_notice = None
    extract_pdf_content = None
    get_indexed_documents = None


MAIN_SITE = "https://www.gndec.ac.in/"
ADMISSION_SITE = "https://admission.gndec.ac.in/"
ACADEMICS_SITE = "https://academics.gndec.ac.in/"
EXAM_SITE = "https://exam.gndec.ac.in/"
CSE_SITE = "https://cse.gndec.ac.in/"
ECE_SITE = "https://ece.gndec.ac.in/"
EE_SITE = "https://ee.gndec.ac.in/"
IT_SITE = "https://it.gndec.ac.in/"
CE_SITE = "https://ce.gndec.ac.in/"
ME_SITE = "https://me.gndec.ac.in/"
APPSC_SITE = "https://appsc.gndec.ac.in/"
TNP_SITE = "https://www.tnpgndec.com/"
PRINCIPAL_DESK_LINK = GNDEC["principal_desk"]

HOSTEL_PAGE = "https://www.gndec.ac.in/?q=node/147"
HOSTEL_RULES_PDF = "https://gndec.ac.in/sites/default/files/Hostel%20Rules_24.pdf"
FEE_NOTICE_PDF = "https://gndec.ac.in/sites/default/files/fnjd25.pdf"
FEE_STRUCTURE_PAGE = GNDEC.get("fee_structure_page", ADMISSION_SITE)
ACADEMIC_CALENDAR_PDF = "https://www.gndec.ac.in/sites/default/files/ac_jul_dec2025.pdf"
ACADEMIC_CALENDAR_PAGE = GNDEC["academic_calendar_page"]
HOLIDAY_LIST_PAGE = GNDEC["holiday_list_page"]
HOLIDAY_LIST_2026_PDF = GNDEC["holiday_list_2026_pdf"]
EXAM_PORTAL_LINK = GNDEC["exam_portal"]
ACADEMIC_PORTAL_LINK = GNDEC["academic_portal"]
PROGRAMS_LINK = GNDEC["programs"]
HOSTEL_HELP_PDF = GNDEC["hostel_helpline_pdf"]
CSE_TEACHER_TIMETABLE = GNDEC.get("cse_teacher_timetable", CSE_SITE)
ADMISSION_NOTICES_PAGE = GNDEC.get("admission_notices", ADMISSION_SITE)
SRE_PAGE = GNDEC.get("sre_page", ADMISSION_SITE)
SPORTS_DEPARTMENT_PAGE = GNDEC.get("sports_department", MAIN_SITE)
OAT_PAGE = GNDEC.get("oat_page", MAIN_SITE)
CAMPUS_LIFE_PAGE = GNDEC.get("campus_life", MAIN_SITE)

DEPARTMENT_SITES = {
    "CSE": CSE_SITE,
    "ECE": ECE_SITE,
    "EE": EE_SITE,
    "IT": IT_SITE,
    "CIVIL": CE_SITE,
    "MECHANICAL": ME_SITE,
    "APPSC": APPSC_SITE,
}

DEPARTMENT_TIMETABLES = {
    code: data["timetable"]
    for code, data in DEPARTMENTS.items()
}

# Official CSE FET timetable anchors extracted from the published Jan-June 2026
# groups HTML so class-section jumps keep working even if live anchor scraping fails.
CSE_TIMETABLE_ANCHORS = {
    "d2 cs a": "#table_2",
    "d2 cs b": "#table_6",
    "d2 cs c": "#table_10",
    "d2 cs d": "#table_14",
    "d2 cs e": "#table_18",
    "d2 cs f": "#table_22",
    "d3 cs a": "#table_27",
    "d3 cs b": "#table_34",
    "d3 cs c": "#table_41",
    "d3 cs d": "#table_48",
    "d3 cs e": "#table_55",
    "d3 cs f": "#table_62",
    "d4 cs a": "#table_70",
    "d4 cs b": "#table_76",
    "d4 cs c": "#table_82",
    "d4 cs d": "#table_88",
    "d4 cs e": "#table_94",
    "d4 cs": "#table_70",
    "d4 cse": "#table_70",
    "d4": "#table_70",
    "d3 cs": "#table_27",
    "d3 cse": "#table_27",
    "d3": "#table_27",
    "d2 cs": "#table_2",
    "d2 cse": "#table_2",
    "d2": "#table_2",
    "d1 cs": "#table_110",
    "d1 cse": "#table_110",
    "d1": "#table_110",
    "d1 cs a1": "#table_110",
    "d1 cs a2": "#table_112",
    "d1 cs b1": "#table_115",
    "d1 cs b2": "#table_117",
    "d1 cs c1": "#table_120",
    "d1 cs c2": "#table_122",
    "d1 cs d1": "#table_125",
    "d1 cs d2": "#table_127",
    "d1 cs e1": "#table_130",
    "d1 cs e2": "#table_132",
    "d1 cs f1": "#table_135",
    "d1 cs f2": "#table_137",
}

BASE_URLS = [
    MAIN_SITE,
    ADMISSION_SITE,
    ACADEMICS_SITE,
    EXAM_SITE,
    CSE_SITE,
    ECE_SITE,
    EE_SITE,
    IT_SITE,
    CE_SITE,
    ME_SITE,
    APPSC_SITE,
]

DEFAULT_CONTEXT = """
Guru Nanak Dev Engineering College (GNDEC), Ludhiana publishes official information on the main website, admission portal, academics portal, exam portal, and department websites.
Use the linked official resource below for the latest details.
""".strip()

COLLEGE_OVERVIEW_CONTEXT = """
Guru Nanak Dev Engineering College (GNDEC), Ludhiana is a well-known engineering college in Punjab.
The college shares official information about admissions, departments, timetables, examinations, notices, hostel facilities, library services, and student resources through its official GNDEC websites.
Students usually use the main GNDEC website along with the admission, academics, exam, and department portals for the latest updates.
""".strip()

JUNK_PATTERNS = [
    "skip to main content",
    "administration",
    "vision mission goals",
    "balance sheets",
    "mandatory disclosure",
    "annual report",
    "statutory committees",
    "non statutory",
    "service and conduct rules",
    "governance",
    "institutional distinctiveness",
    "newsletter",
    "press release",
    "alumni",
    "cyber crime",
    "public corner",
    "download app",
    "green audit report",
    "national student congress",
    "information corner",
]


_SAFE_GET_CACHE = {}


def safe_get(url: str, timeout: float = 2.5):
    if not url:
        raise ValueError("URL cannot be empty")
    if url in _SAFE_GET_CACHE:
        return _SAFE_GET_CACHE[url]
    res = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=timeout,
        verify=False,
    )
    if res.status_code == 200:
        _SAFE_GET_CACHE[url] = res
    return res


def normalize(text: str) -> str:
    normalized = normalize_multilingual_text(text or "")
    normalized = normalized.replace("time table", "timetable")
    normalized = normalized.replace("class schedule", "timetable")
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def detect_kind(link: str) -> str:
    if not link:
        return "url"
    lower = link.lower()
    if ".pdf" in lower:
        return "pdf"
    if ".html" in lower or "#table_" in lower:
        return "html"
    return "url"


def classify_query(query: str) -> str:
    q = normalize(query)

    # Exam, datesheet, syllabus, MSE, MST must be checked BEFORE timetable
    # so phrases like "mse schedule" or "practical schedule" or "datehseet" are not hijacked by timetable
    if any(x in q for x in [
        "exam", "examination", "datesheet", "datehseet", "date sheet",
        "mse", "mse-1", "mse-2", "mse-i", "mse-ii", "mst", "mst-1", "mst-2",
        "mid sem", "mid semester", "end sem", "end semester",
        "syllabus", "detained", "reappear", "internal reappear",
        "synopsis", "major project", "admit card", "makeup exam", "make up exam", "supplementary", "backlog",
        "re evaluation", "re-evaluation", "reevaluation", "rechecking", "re-checking",
        "परीक्षा", "इम्तिहान", "ਪ੍ਰੀਖਿਆ", "ਇਮਤਿਹਾਨ", "ਡੇਟਸ਼ੀਟ", "ਡੇਟ ਸ਼ੀਟ", "ਰੀਵੈਲੂਏਸ਼ਨ", "ਰੀ-ਇਵੈਲੂਏਸ਼ਨ"
    ]):
        return "exam"

    if any(x in q for x in [
        "timetable", "class routine", "ਟਾਈਮ ਟੇਬਲ", "ਟਾਈਮਟੇਬਲ", "टाइम टेबल", "टाइमटेबल"
    ]) or (
        "schedule" in q and not any(k in q for k in ["exam", "datesheet", "datehseet", "mse", "mst", "practical", "theory", "reappear"])
    ) or re.search(r"\bd[1-4]\b", q):
        return "timetable"

    if any(x in q for x in [
        "oat", "open air theatre", "open air theater", "anand utsav",
        "cafeteria", "canteen", "lipton", "happiness station", "blue berry", "blueberry",
        "sports complex", "sports department", "swimming pool", "gym"
    ]):
        return "facility"

    if any(x in q for x in [
        "holiday list", "holidays", "gazetted holiday", "list of holidays",
        "ਛੁੱਟੀਆਂ", "छुट्टियां", "छुट्टियों"
    ]):
        return "holiday"

    if any(x in q for x in [
        "placement", "placements", "tnp", "training", "internship", "package", "recruiter",
        "ਪਲੇਸਮੈਂਟ", "ਪਲੇਸਮੈਂਟਾਂ", "ਸਿਖਲਾਈ", "ਟ੍ਰੇਨਿੰਗ", "ਪੈਕੇਜ", "ਨੌਕਰੀ",
        "प्लेसमेंट", "ट्रेनिंग", "नौकरी", "पैकेज"
    ]):
        return "placement"

    if any(x in q for x in [
        "attendance", "75%", "75 percent", "detained", "detention", "condonation", "shortage",
        "ਹਾਜ਼ਰੀ", "ਹਾਜਰੀ", "ਸ਼ਾਰਟੇਜ", "ਡੀਟੇਨ", "ਡੀਟੈਂਸ਼ਨ", "हाजिरी", "उपस्थिति", "शॉर्टेज", "डिटेन"
    ]):
        return "attendance"

    if any(x in q for x in [
        "admission", "apply", "eligibility", "criteria", "counselling",
        "counseling", "brochure", "admission procedure", "procedure",
        "registration", "documents required", "how to take admission",
        "sre", "sikh religion exam", "sikh religion examination", "sikh minority quota",
        "एडमिशन", "दाखिला", "दाखिले", "प्रवेश", "ਦਾਖਲਾ", "ਦਾਖ਼ਲਾ", "ਐਡਮਿਸ਼ਨ", "dakhla", "dakhila"
    ]):
        return "admission"

    if any(x in q for x in [
        "girls hostel", "boys hostel", "hostel", "warden", "mess", "accommodation", "hostel rules",
        "ਹੋਸਟਲ", "ਹੋਸਟਲਾਂ", "ਹੋਸਟਲਰ", "हॉस्टल", "छात्रावास"
    ]):
        return "hostel"

    if any(x in q for x in [
        "fee", "fees", "payment", "scholarship", "tuition",
        "ਫੀਸ", "ਫੀਸਾਂ", "फीस", "शुल्क", "ਵਜ਼ੀਫ਼ਾ", "छात्रवृत्ति"
    ]):
        return "fee"

    if any(x in q for x in [
        "library", "opac", "books", "digital library",
        "ਲਾਇਬ੍ਰੇਰੀ", "ਲਾਈਬ੍ਰੇਰੀ", "पुस्तकालय"
    ]):
        return "library"

    if any(x in q for x in [
        "calendar", "holiday list", "academic calendar",
        "ਕੈਲੰਡਰ", "कैलेंडर"
    ]):
        return "calendar"

    if any(x in q for x in [
        "portal", "erp", "marks portal", "academic portal",
        "login", "forgot password", "profile update"
    ]):
        return "portal"

    if any(x in q for x in [
        "result", "results", "sgpa", "cgpa", "marks",
        "ਨਤੀਜਾ", "ਨਤੀਜੇ", "परिणाम", "रिजल्ट"
    ]):
        return "result"

    if any(x in q for x in [
        "notice", "notices", "announcement", "circular",
        "ਨੋਟਿਸ", "ਸੂਚਨਾ", "नोटिस", "सूचना"
    ]):
        return "notice"

    if any(x in q for x in [
        "department", "faculty", "hod", "head of department", "department head", "hods", "lab",
        "cse", "ece", "ee", "it", "civil", "mechanical", "appsc", "mba", "mca", "bca", "architecture",
        "branch", "branches", "courses", "programs", "streams",
        "ਵਿਭਾਗ", "ਪ੍ਰੋਫੈਸਰ", "विभाग", "प्राध्यापक", "ਵਿਭਾਗ ਮੁਖੀ", "विभागाध्यक्ष"
    ]):
        return "department"

    return "college"


def allowed_bases_for_query(query_type: str):
    if query_type == "facility":
        return [MAIN_SITE, CAMPUS_LIFE_PAGE, OAT_PAGE, SPORTS_DEPARTMENT_PAGE]
    if query_type == "admission":
        return [ADMISSION_SITE, MAIN_SITE, ACADEMICS_SITE]
    if query_type == "exam":
        return [EXAM_SITE, ACADEMICS_SITE, MAIN_SITE]
    if query_type == "fee":
        return [ADMISSION_SITE, MAIN_SITE, ACADEMICS_SITE]
    if query_type == "hostel":
        return [MAIN_SITE]
    if query_type == "library":
        return [MAIN_SITE]
    if query_type == "placement":
        return [TNP_SITE, MAIN_SITE]
    if query_type == "attendance":
        return [ACADEMICS_SITE, MAIN_SITE]
    if query_type == "calendar":
        return [ACADEMICS_SITE, MAIN_SITE]
    if query_type == "result":
        return [EXAM_SITE, ACADEMICS_SITE]
    if query_type == "department":
        return [CSE_SITE, ECE_SITE, EE_SITE, IT_SITE, CE_SITE, ME_SITE, APPSC_SITE, MAIN_SITE]
    if query_type == "timetable":
        return [CSE_SITE, ECE_SITE, EE_SITE, IT_SITE, CE_SITE, ME_SITE, APPSC_SITE]
    return [MAIN_SITE]


def query_keywords(query_type: str):
    mapping = {
        "facility": ["oat", "open air theatre", "canteen", "cafeteria", "lipton", "blue berry", "blueberry", "happiness station", "sports", "gym", "swimming pool", "campus"],
        "admission": ["admission", "eligibility", "criteria", "apply", "counselling", "brochure", "program", "registration", "document"],
        "hostel": ["hostel", "warden", "mess", "girls hostel", "boys hostel", "rules", "accommodation", "room"],
        "placement": ["placement", "placements", "tnp", "training", "internship", "package", "recruiter", "job"],
        "attendance": ["attendance", "75%", "detained", "detention", "condonation", "shortage"],
        "exam": ["exam", "examination", "datesheet", "mst", "admit card", "semester", "makeup", "supplementary", "reappear", "backlog"],
        "fee": ["fee", "fees", "payment", "scholarship", "tuition"],
        "library": ["library", "opac", "books", "digital library", "timing", "fine"],
        "calendar": ["calendar", "holiday", "academic calendar", "session", "semester"],
        "result": ["result", "results", "sgpa", "cgpa", "marks", "grade"],
        "notice": ["notice", "notices", "announcement", "circular"],
        "holiday": ["holiday", "holidays", "holiday list"],
        "portal": ["portal", "erp", "attendance", "marks", "login", "password"],
        "department": ["department", "faculty", "hod", "lab", "engineering", "course", "program", "branch"],
        "timetable": ["timetable", "schedule", "class", "section", "d1", "d2", "d3", "d4"],
        "college": ["college", "campus", "programs", "departments", "facilities", "academics"],
    }
    return mapping.get(query_type, [])


def build_campus_resource(query: str, json_tag: str = ""):
    q = normalize(query)

    if json_tag == "oat_info" or any(term in q for term in ["oat", "open air theatre", "open air theater", "anand utsav"]):
        return {
            "reply": "",
            "link": OAT_PAGE,
            "context": (
                "GNDEC's official cultural facilities resource covers the Open Air Theatre (OAT). "
                "It is the campus open venue used for cultural programs, stage events, and large student gatherings. "
                "If you need the exact venue details or latest official description, open the linked OAT resource."
            ),
            "exact": "GNDEC Open Air Theatre",
            "auto_open": False,
        }

    if json_tag == "cafeteria_info" or any(term in q for term in ["cafeteria", "canteen", "lipton", "happiness station", "blue berry", "blueberry"]):
        return {
            "reply": "",
            "link": CAMPUS_LIFE_PAGE,
            "context": (
                "At Guru Nanak Dev Engineering College (GNDEC), Ludhiana, the combination of Lipton, Blue Berry Cafe, "
                "and Happiness Station represents the most recognizable student refreshment layout and campus-food vibe. "
                "The Lipton kiosk works as the go-to point for quick tea and chilled breaks between lectures. "
                "Blue Berry Cafe is the smaller campus cafe known for thicker fruit shakes, coolers, and mocktail-style refreshments. "
                "The Coca-Cola Happiness Station near the Day Scholar Club area is a central open-air hangout where students usually gather to relax and socialize. "
                "For the exact official campus-life reference, open the linked resource below."
            ),
            "exact": "GNDEC cafeteria, Lipton, Blue Berry Cafe, and Happiness Station",
            "auto_open": False,
        }

    if json_tag == "sports_department" or any(term in q for term in ["sports", "gym", "swimming pool"]):
        return {
            "reply": "",
            "link": SPORTS_DEPARTMENT_PAGE,
            "context": (
                "GNDEC's official sports department resource covers sports infrastructure and related campus facilities. "
                "Use the linked page for the latest official details about sports spaces, support, and facility access."
            ),
            "exact": "GNDEC sports department",
            "auto_open": False,
        }

    return None


def build_sre_resource(json_links):
    return {
        "reply": "",
        "link": json_links[0] if json_links else SRE_PAGE,
        "context": (
            "The Sikh Religion Examination (SRE) is the official GNDEC-linked resource used for Sikh Minority quota queries. "
            "Use the official page for eligibility, registration, exam pattern, dates, and related admission guidance."
        ),
        "exact": "Sikh Religion Examination",
        "auto_open": False,
    }


def query_focus_terms(query: str):
    q = normalize(query)

    if any(term in q for term in ["hod", "head of department", "department head"]):
        return ["head of department", "professor and head", "email:", "phone:"]

    if "faculty" in q or "staff" in q:
        return ["list of faculty", "faculty details", "faculty", "staff", "professor", "assistant professor", "associate professor"]

    if "lab" in q or "laboratory" in q:
        return ["laboratories", "laboratory", "lab"]

    if any(term in q for term in ["contact", "phone", "email"]):
        return ["email:", "phone:", "contact"]

    return []


def clean_lines(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue

        lower = line.lower()

        if any(j in lower for j in JUNK_PATTERNS):
            continue

        if len(line) < 25:
            continue

        if len(line.split()) > 45:
            continue

        lines.append(line)

    return "\n".join(lines)


def scrape_text(url: str, max_chars: int = 14000) -> str:
    try:
        if not url or ".pdf" in url.lower():
            return ""

        res = safe_get(url)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
            tag.decompose()

        text = soup.get_text("\n", strip=True)
        return clean_lines(text)[:max_chars]

    except Exception as e:
        print("scrape_text error:", url, e)
        return ""


def scrape_structured_text(url: str, max_chars: int = 14000, min_len: int = 3) -> str:
    try:
        if not url or ".pdf" in url.lower():
            return ""

        res = safe_get(url)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        lines = []
        for line in soup.get_text("\n", strip=True).splitlines():
            line = re.sub(r"\s+", " ", line).strip()
            if not line:
                continue
            lower = line.lower()
            if any(j in lower for j in JUNK_PATTERNS):
                continue
            if len(line) < min_len:
                continue
            lines.append(line)

        return "\n".join(lines)[:max_chars]
    except Exception as e:
        print("scrape_structured_text error:", url, e)
        return ""


def score_text(query: str, text: str) -> int:
    q_words = [w for w in normalize(query).split() if len(w) > 2]
    t = normalize(text)
    score = 0
    for w in q_words:
        if w in t:
            score += 2
    return score


def extract_department_from_query(parsed):
    if isinstance(parsed, dict) and parsed.get("department"):
        return parsed["department"]

    raw = parsed if isinstance(parsed, str) else (parsed.get("raw", "") or parsed.get("normalized", ""))
    try:
        from chatbot.timetable_engine import parse_timetable_query
        info = parse_timetable_query(raw)
        if info.get("department"):
            return info["department"]
    except Exception:
        pass

    q = normalize(raw)

    if "cse" in q or "computer science" in q or re.search(r"\b(?:cs|comp\s*sci)\b", q):
        return "CSE"
    if "ece" in q or "electronics" in q:
        return "ECE"
    if re.search(r"\bee\b", q) or "electrical" in q:
        return "EE"
    if "information technology" in q or re.search(r"\b(?:btech\s+it|mtech\s+it|d[1-4]\s*it|it\s+(?:dept|department|branch|faculty|hod))\b", q):
        return "IT"
    if "civil" in q or re.search(r"\bce\b", q):
        return "CIVIL"
    if "mechanical" in q or "mech" in q or re.search(r"\b(?:btech\s+me|mtech\s+me|d[1-4]\s*me|me\s+(?:dept|department|branch|faculty|hod))\b", q):
        return "MECHANICAL"
    if "appsc" in q or "applied science" in q or "applied sciences" in q:
        return "APPSC"
    return None


def extract_group_section(parsed):
    if isinstance(parsed, dict):
        return parsed.get("group"), parsed.get("section")

    q = normalize(parsed).upper()
    m_group = re.search(r"\bD([1-4])\b", q)
    group = f"D{m_group.group(1)}" if m_group else None
    m_section = re.search(r"\b([A-F])\b", q)
    section = m_section.group(1) if m_section else None
    return group, section


COMMON_SURNAME_STOPWORDS = {"singh", "kaur", "kumar", "devi", "sharma", "verma", "gupta"}


def build_teacher_aliases(teacher_name: str):
    normalized_name = normalize(teacher_name)
    words = [word for word in re.findall(r"[a-z]+", normalized_name) if word not in {"dr", "pf", "prof", "professor", "mr", "mrs", "ms", "er"}]
    if not words:
        return set()

    aliases = {" ".join(words)}
    if len(words[0]) >= 3 and words[0] not in COMMON_SURNAME_STOPWORDS:
        aliases.add(words[0])

    if len(words) >= 2:
        if words[-1] not in COMMON_SURNAME_STOPWORDS:
            aliases.add(words[-1])
        aliases.add(f"{words[0]} {words[-1]}")
        aliases.add("".join(word[0] for word in words))

    for prefix in ["dr", "pf", "prof", "professor"]:
        aliases.add(f"{prefix} {' '.join(words)}")

    return {normalize(alias) for alias in aliases if alias.strip()}


def extract_year_score(text: str) -> int:
    matches = re.findall(r"20\d{2}", text)
    latest = max((int(item) for item in matches), default=0)
    return max(0, latest - 2000)


def extract_term_score(text: str) -> int:
    normalized = normalize(text)
    if "jan june" in normalized or "jan-june" in normalized or "jan may" in normalized:
        return 2
    if "july dec" in normalized or "july-dec" in normalized or "jul dec" in normalized:
        return 1
    return 0


def strict_filter(query: str, link: str, text: str) -> bool:
    q = normalize(query)
    l = normalize((link or "") + " " + (text or ""))

    if "admission" in q and "admission" not in l:
        return False
    if "hostel" in q and "hostel" not in l:
        return False
    if "warden" in q and not ("warden" in l or "hostel" in l):
        return False
    if "exam" in q and not ("exam" in l or "datesheet" in l or "examination" in l):
        return False
    if "datesheet" in q and not ("datesheet" in l or "exam" in l):
        return False
    if "fee" in q and not ("fee" in l or "fees" in l or "payment" in l or "scholarship" in l):
        return False
    if "library" in q and "library" not in l:
        return False
    if any(word in q for word in ["branch", "branches", "courses", "programs", "streams"]):
        if not any(x in l for x in ["program", "course", "b.tech", "m.tech", "mba", "mca", "bca", "bba", "department"]):
            return False

    return True


def topic_boost(query_type: str, full_link: str, anchor_text: str) -> int:
    link_l = normalize(full_link)
    anchor_l = normalize(anchor_text)
    boost = 0

    if query_type == "admission":
        if "admission.gndec.ac.in" in link_l:
            boost += 35
        if "admission" in link_l:
            boost += 18
        if any(k in anchor_l for k in ["admission", "apply", "eligibility", "criteria", "brochure", "program"]):
            boost += 12
    elif query_type == "hostel":
        if "hostel" in link_l:
            boost += 26
        if any(k in anchor_l for k in ["hostel", "warden", "mess", "rules", "girls hostel", "boys hostel"]):
            boost += 12
    elif query_type == "exam":
        if "exam.gndec.ac.in" in link_l:
            boost += 26
        if "datesheet" in link_l or "exam" in link_l:
            boost += 16
        if any(k in anchor_l for k in ["exam", "datesheet", "mst", "admit card"]):
            boost += 10
    elif query_type == "fee":
        if "fee" in link_l or "fees" in link_l:
            boost += 18
        if any(k in anchor_l for k in ["fee", "fees", "payment", "scholarship"]):
            boost += 10
    elif query_type == "library":
        if "library" in link_l:
            boost += 18
        if any(k in anchor_l for k in ["library", "opac", "books"]):
            boost += 10
    elif query_type == "calendar":
        if "academic" in link_l or "calendar" in link_l:
            boost += 16
    elif query_type == "result":
        if "exam" in link_l or "result" in link_l:
            boost += 16
    elif query_type == "department":
        if any(k in link_l for k in ["cse", "ece", "ee", "it", "ce", "me", "appsc", "program", "course"]):
            boost += 12

    return boost


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += max(1, chunk_size - overlap)
    return chunks


def extract_relevant_chunks(query: str, text: str, top_k: int = 4):
    q_type = classify_query(query)
    keywords = query_keywords(q_type)
    chunks = chunk_text(text)
    ranked = []

    for chunk in chunks:
        chunk_l = normalize(chunk)
        score = score_text(query, chunk)

        for keyword in keywords:
            if keyword in chunk_l:
                score += 4

        if any(j in chunk_l for j in JUNK_PATTERNS):
            score -= 12

        if score > 0:
            ranked.append((score, chunk.strip()))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in ranked[:top_k]]


def exact_extract(query: str, text: str) -> str:
    q_type = classify_query(query)
    lines = [re.sub(r"\s+", " ", item).strip() for item in text.splitlines() if item.strip()]
    useful = []
    keys = query_keywords(q_type)
    focus_terms = query_focus_terms(query)

    if focus_terms:
        for index, line in enumerate(lines):
            lower = line.lower()

            if any(j in lower for j in JUNK_PATTERNS):
                continue

            if any(term in lower for term in focus_terms):
                start = max(0, index - 1)
                end = min(len(lines), index + 5)
                return "\n".join(lines[start:end])

    for line in lines:
        lower = line.lower()

        if any(j in lower for j in JUNK_PATTERNS):
            continue

        if keys and any(key in lower for key in keys):
            useful.append(line)

        if len(useful) >= 10:
            break

    return "\n".join(useful[:8])


def find_department_resource(parsed):
    query = parsed.get("raw", "") or parsed.get("normalized", "")
    department_code = parsed.get("department")
    department_link = DEPARTMENTS.get(department_code, {}).get("page")

    if not department_link:
        return MAIN_SITE, "", ""

    normalized_query = normalize(query)
    try:
        res = safe_get(department_link)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print("find_department_resource error:", department_link, e)
        page_context = scrape_structured_text(department_link, 14000, min_len=3)
        exact = exact_extract(query, page_context)
        return department_link, page_context, exact

    candidates = [{
        "title": "Department Home",
        "link": department_link,
        "score": 10,
    }]

    for anchor in soup.find_all("a", href=True):
        title = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True)).strip()
        full_link = urljoin(department_link, anchor["href"])
        combined = normalize(f"{title} {full_link}")
        score = 0

        if "faculty" in normalized_query:
            if "list of faculty" in combined:
                score += 120
            if "faculty details" in combined:
                score += 90
            if "faculty" in combined or "staff" in combined:
                score += 70
            if ".pdf" in full_link.lower():
                score += 20
            if any(term in combined for term in ["publication", "journals", "conference", "grants", "workshop", "consultancy"]):
                score -= 120

        if any(term in normalized_query for term in ["hod", "head of department", "department head", "contact", "phone", "email"]):
            if "head of department" in combined:
                score += 120
            if "about us" in combined:
                score += 90
            if "department home" in combined or full_link.rstrip("/") == department_link.rstrip("/"):
                score += 80
            if "faculty" in combined:
                score -= 20

        if "lab" in normalized_query or "laboratory" in normalized_query:
            if "laboratories" in combined or "lab" in combined:
                score += 90

        if score > 0:
            candidates.append({
                "title": title or "Department Resource",
                "link": full_link,
                "score": score,
            })

    best = max(candidates, key=lambda item: item["score"])
    best_link = best["link"]

    if "faculty" in normalized_query and ".pdf" not in best_link.lower():
        try:
            res = safe_get(best_link)
            res.raise_for_status()
            inner_soup = BeautifulSoup(res.text, "html.parser")
            pdf_candidates = []
            for anchor in inner_soup.find_all("a", href=True):
                title = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True)).strip()
                full_link = urljoin(best_link, anchor["href"])
                combined = normalize(f"{title} {full_link}")
                score = 0
                if "list of faculty" in combined:
                    score += 120
                if "faculty details" in combined:
                    score += 90
                if "faculty" in combined:
                    score += 60
                if any(term in combined for term in ["publication", "journals", "conference", "grants", "workshop", "consultancy"]):
                    score -= 120
                if ".pdf" in full_link.lower():
                    score += 25
                if score > 0:
                    pdf_candidates.append((score, full_link))
            if pdf_candidates:
                pdf_candidates.sort(reverse=True)
                best_link = pdf_candidates[0][1]
        except Exception as e:
            print("find_department_resource nested error:", best_link, e)

    if ".pdf" in best_link.lower():
        return best_link, "", ""

    page_context = scrape_structured_text(best_link, 14000, min_len=3)
    exact = exact_extract(query, page_context)
    return best_link, page_context, exact


def find_best_resource(query: str):
    best_link = None
    best_page_text = ""
    best_score = -1
    query_type = classify_query(query)
    q = normalize(query)

    if query_type == "admission":
        return ADMISSION_SITE, ""

    if query_type == "hostel":
        if any(x in q for x in ["warden", "contact", "helpline", "girls hostel", "boys hostel"]):
            return HOSTEL_HELP_PDF, ""
        return HOSTEL_RULES_PDF, ""

    if query_type == "fee":
        return FEE_NOTICE_PDF, ""

    if query_type == "calendar":
        link, context, exact = find_academic_calendar_resource(query)
        page_text = (exact + "\n\n" + context).strip() if exact else context
        return link, page_text

    if query_type == "holiday":
        return HOLIDAY_LIST_2026_PDF, ""

    if query_type == "department" and any(x in q for x in ["branch", "branches", "courses", "programs", "streams"]):
        return PROGRAMS_LINK, scrape_text(PROGRAMS_LINK, 12000)

    if query_type == "portal":
        return ACADEMIC_PORTAL_LINK, scrape_text(ACADEMIC_PORTAL_LINK, 12000)

    if query_type == "exam":
        if any(x in q for x in ["re evaluation", "reevaluation", "re-evaluation", "admit card", "backlog", "reappear", "supplementary", "makeup", "make up", "date sheet", "datesheet", "internal marks"]):
            return EXAM_PORTAL_LINK, scrape_text(EXAM_PORTAL_LINK, 12000)

    for base in allowed_bases_for_query(query_type):
        try:
            res = safe_get(base)
            res.raise_for_status()
            soup = BeautifulSoup(res.text, "html.parser")

            page_text = soup.get_text(" ", strip=True)
            page_score = score_text(query, page_text)

            if query_type == "admission" and "admission.gndec.ac.in" in base.lower():
                page_score += 20
            elif query_type == "exam" and ("exam" in base.lower() or "academics" in base.lower()):
                page_score += 15
            elif query_type == "library" and "library" in base.lower():
                page_score += 15

            if page_score > best_score:
                best_score = page_score
                best_link = base
                best_page_text = page_text[:12000]

            for anchor in soup.find_all("a", href=True):
                anchor_text = anchor.get_text(" ", strip=True)
                href = anchor["href"].strip()
                full_link = urljoin(base, href)

                if not strict_filter(query, full_link, anchor_text):
                    continue

                score = score_text(query, anchor_text + " " + href)
                score += topic_boost(query_type, full_link, anchor_text)

                if score > best_score:
                    best_score = score
                    best_link = full_link
                    best_page_text = page_text[:12000]

        except Exception as e:
            print("find_best_resource error:", base, e)

    return best_link, best_page_text


def find_academic_calendar_resource(query: str):
    try:
        res = safe_get(ACADEMIC_CALENDAR_PAGE)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print("find_academic_calendar_resource error:", e)
        return ACADEMIC_CALENDAR_PAGE, "Official academic calendar page for GNDEC.", ""

    requested_years = re.findall(r"20\d{2}", query or "")
    requested_year = int(requested_years[0]) if requested_years else None

    resources = []
    for anchor in soup.find_all("a", href=True):
        title = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True)).strip()
        href = urljoin(ACADEMIC_CALENDAR_PAGE, anchor["href"])
        combined = normalize(f"{title} {href}")

        if "academic calendar" not in combined:
            continue

        years = [int(item) for item in re.findall(r"20\d{2}", title)]
        latest_year = max(years) if years else 0
        score = latest_year

        if requested_year and requested_year in years:
            score += 5000

        if "july" in combined or "jul" in combined:
            score += 15
        if "revised" in combined:
            score -= 2

        resources.append({
            "title": title,
            "href": href,
            "years": years,
            "score": score,
        })

    if not resources:
        return ACADEMIC_CALENDAR_PAGE, "Official academic calendar page for GNDEC.", ""

    resources.sort(key=lambda item: item["score"], reverse=True)
    best = resources[0]
    available_years = sorted({year for item in resources for year in item["years"]}, reverse=True)

    if requested_year and requested_year not in available_years:
        context = (
            f"Requested academic calendar year: {requested_year}. "
            f"No official academic calendar for {requested_year} was found on the GNDEC page. "
            f"Latest listed calendar found: {best['title']}."
        )
    else:
        context = f"Latest official academic calendar resource found: {best['title']}."

    return best["href"], context, best["title"]


def collect_timetable_resources(timetable_page: str):
    try:
        res = safe_get(timetable_page)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print("collect_timetable_resources error:", timetable_page, e)
        return []

    resources = []
    for anchor in soup.find_all("a", href=True):
        title = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True)).strip()
        href = urljoin(timetable_page, anchor["href"])

        if not title:
            continue

        combined = normalize(title + " " + href)
        if not any(keyword in combined for keyword in ["timetable", "time table", "students", "student", "groups", "group"]):
            continue

        resources.append({
            "title": title,
            "href": href,
            "kind": detect_kind(href),
        })

    return resources


def score_timetable_resource(item, department_code: str):
    title = item["title"]
    href = item["href"]
    combined = normalize(title + " " + href)
    score = 0

    if "student" in combined or "students" in combined or "group" in combined or "groups" in combined:
        score += 40
    if "ug" in combined:
        score += 18
    if "ph.d" in combined or "phd" in combined or "minor degree" in combined:
        score -= 12
    if "faculty" in combined or "class room" in combined or "rooms" in combined:
        score -= 30
    if item["kind"] == "html":
        score += 10

    score += extract_year_score(combined) * 5
    score += extract_term_score(combined) * 10

    dept_token = (department_code or "").lower()
    if dept_token and dept_token in combined:
        score += 6

    return score


def find_best_group_anchor(resource_url: str, aliases):
    try:
        res = safe_get(resource_url)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print("find_best_group_anchor error:", resource_url, e)
        return None, None

    alias_set = {normalize(alias) for alias in aliases if alias}
    best_score = -1
    best_match = None

    for anchor in soup.find_all("a", href=True):
        label = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True)).strip()
        href = anchor["href"].strip()

        if not label:
            continue

        normalized_label = normalize(label)
        score = 0

        for alias in alias_set:
            if normalized_label == alias:
                score += 100
            elif alias in normalized_label:
                score += 60

        if re.search(r"\bd[1-4]\b", normalized_label):
            score += 10

        if href.startswith("#table_"):
            score += 18

        if score > best_score:
            best_score = score
            best_match = {
                "label": label,
                "url": urljoin(resource_url, href),
            }

    if best_score <= 0:
        return None, None

    return best_match["url"], best_match["label"]


def extract_teacher_schedule_from_soup(soup, table_id: str, teacher_title: str = "") -> str:
    try:
        clean_id = (table_id or "").lstrip("#")
        if not clean_id:
            return ""
        table = soup.find("table", {"id": clean_id})
        if not table:
            return ""

        thead = table.find("thead")
        tbody = table.find("tbody")
        if not tbody:
            return ""

        if not teacher_title and thead:
            teacher_name_tag = thead.find("th", colspan=True)
            if teacher_name_tag:
                teacher_title = teacher_name_tag.get_text(strip=True)

        day_ths = thead.find_all("tr")[-1].find_all("th") if thead else []
        days = [th.get_text(strip=True) for th in day_ths if th.get_text(strip=True)]
        if not days:
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

        rows = tbody.find_all("tr")
        grid = {}
        time_slots = []
        for r_idx, tr in enumerate(rows):
            th = tr.find("th")
            time_slot = th.get_text(strip=True) if th else f"Slot {r_idx+1}"
            time_slots.append(time_slot)
            c_idx = 0
            for td in tr.find_all("td"):
                while (r_idx, c_idx) in grid:
                    c_idx += 1
                rowspan = int(td.get("rowspan", 1))
                colspan = int(td.get("colspan", 1))
                txt = td.get_text(" ", strip=True)
                for r in range(r_idx, r_idx + rowspan):
                    for c in range(c_idx, c_idx + colspan):
                        grid[(r, c)] = txt
                c_idx += colspan

        slots_summary = []
        for c_idx, day in enumerate(days):
            day_entries = []
            for r_idx, slot in enumerate(time_slots):
                cell_txt = grid.get((r_idx, c_idx), "")
                if cell_txt and cell_txt.strip() != "---":
                    clean_cell = re.sub(r"\s+", " ", cell_txt).strip()
                    if "timetable generated with fet" in clean_cell.lower():
                        continue
                    day_entries.append(f"{slot}: {clean_cell}")
            if day_entries:
                slots_summary.append(f"- **{day}:**\n  * " + "\n  * ".join(day_entries))

        if slots_summary:
            title_line = f"Official Weekly Class Schedule for {teacher_title}:" if teacher_title else "Official Weekly Class Schedule:"
            return f"### {title_line}\n" + "\n".join(slots_summary)
        return ""
    except Exception as e:
        print("extract_teacher_schedule_from_soup error:", e)
        return ""


_CSE_TEACHERS_CACHE = None


def load_cached_cse_teachers():
    global _CSE_TEACHERS_CACHE
    if _CSE_TEACHERS_CACHE is not None:
        return _CSE_TEACHERS_CACHE
    cache_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "timetable_cache", "cse_teachers_parsed.json")
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                _CSE_TEACHERS_CACHE = json.load(f)
                return _CSE_TEACHERS_CACHE
        except Exception as e:
            print("load_cached_cse_teachers error:", e)
    return {}


def find_best_teacher_anchor(resource_url: str, teacher_name: str):
    alias_set = build_teacher_aliases(teacher_name)
    if not alias_set:
        return None, None, ""

    cached = load_cached_cse_teachers()
    if cached:
        best_score = -1
        best_entry = None
        for table_key, entry in cached.items():
            title = entry.get("title", "")
            norm_title = normalize(title)
            score = 0
            for alias in alias_set:
                if norm_title == alias:
                    score += 120
                elif alias in norm_title:
                    score += 80
                elif norm_title in alias:
                    score += 30

            if "(" in title and ")" in title:
                score += 8
            if entry.get("anchor", "").startswith("#"):
                score += 18

            if score > best_score:
                best_score = score
                best_entry = entry

        if best_entry and best_score > 0:
            return best_entry["url"], best_entry["title"], best_entry.get("schedule", "")

    # Fallback to live web scraping if cache not present
    try:
        res = safe_get(resource_url)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print("find_best_teacher_anchor error:", resource_url, e)
        return None, None, ""

    best_score = -1
    best_match = None

    for anchor in soup.find_all("a", href=True):
        label = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True)).strip()
        href = anchor["href"].strip()
        if not label:
            continue

        normalized_label = normalize(label)
        score = 0

        for alias in alias_set:
            if normalized_label == alias:
                score += 120
            elif alias in normalized_label:
                score += 80
            elif normalized_label in alias:
                score += 30

        if "(" in label and ")" in label:
            score += 8
        if href.startswith("#"):
            score += 18

        if score > best_score:
            best_score = score
            best_match = {
                "label": label,
                "url": urljoin(resource_url, href),
                "href": href,
            }

    if best_score <= 0 or not best_match:
        return None, None, ""

    schedule_text = extract_teacher_schedule_from_soup(soup, best_match.get("href", ""), best_match.get("label", ""))
    return best_match["url"], best_match["label"], schedule_text


def find_static_cse_group_anchor(resource_url: str, aliases):
    alias_set = {normalize(alias) for alias in aliases if alias}
    for alias in alias_set:
        fragment = CSE_TIMETABLE_ANCHORS.get(alias)
        if fragment:
            return urljoin(resource_url, fragment), alias.upper()
    return None, None


def find_timetable_link(parsed):
    query = parsed.get("raw", "")
    teacher_name = parsed.get("teacher_name")

    if teacher_name:
        from chatbot.timetable_scraper import find_teacher_schedule, format_teacher_response
        dept_hint = parsed.get("department")
        teacher_entry = find_teacher_schedule(teacher_name, dept_hint)

        if teacher_entry:
            final_url = teacher_entry.get("url", CSE_TEACHER_TIMETABLE)
            teacher_label = teacher_entry.get("name") or teacher_entry.get("title", teacher_name.title())
            session_str = teacher_entry.get("session", "Current Semester")
            dept_name = teacher_entry.get("department_name", "GNDEC")
            lang = parsed.get("lang", "en")
            schedule_text = format_teacher_response(teacher_entry, query, lang=lang)

            context_parts = [
                f"Direct Official Resource Link: {final_url}",
                f"Teacher: {teacher_label}",
                f"Department: {dept_name}",
                f"Session: {session_str}",
                schedule_text,
                f"Matched exact teacher timetable section {teacher_label} for {teacher_name.title()} from official {session_str} publication.",
            ]
            context = "\n\n".join(context_parts)
            return {
                "reply": schedule_text,
                "link": final_url,
                "context": context,
                "exact": teacher_label,
                "auto_open": True,
            }
        else:
            # Prevent outdated fallback: strictly inform the user that teacher was not found in latest official timetable
            notice = (
                f"### Official Timetable Search Notice\n\n"
                f"Could not locate an official timetable entry for **{teacher_name.title()}** "
                f"in the latest officially published semester timetable (**July–December 2026**).\n\n"
                f"Please verify the teacher's name or check the official departmental timetable portals directly:\n"
                f"- [CSE Department Timetables](https://cse.gndec.ac.in/?q=node/5)\n"
                f"- [Mechanical Engineering Timetables](https://me.gndec.ac.in/?q=node/5)\n"
                f"- [Applied Sciences Timetables](https://appsc.gndec.ac.in/time_tables)"
            )
            fallback_link = GNDEC.get("cse_teacher_timetable", CSE_SITE)
            return {
                "reply": notice,
                "link": fallback_link,
                "context": notice,
                "exact": teacher_name.title(),
                "auto_open": False,
            }

    # Delegate class / section / group queries to timetable engine
    from chatbot.timetable_engine import resolve_timetable_query
    return resolve_timetable_query(parsed)


def live_scrape_portal_resources(query: str, department_code: str = None, query_type: str = None):
    """
    Live-scrapes official GNDEC portal(s) and department websites, properly handling
    unclosed Drupal <a> tags via next(a.stripped_strings) + URL filename decoding.
    Returns (best_link, best_title, live_context_block, top_pdf_links).
    """
    q_norm = normalize(query)
    if not department_code:
        department_code = extract_department_from_query(query)

    portals_to_check = []
    if department_code and department_code in DEPARTMENTS:
        dept_url = DEPARTMENTS[department_code].get("page")
        if dept_url:
            portals_to_check.append((f"{department_code} Department Portal", dept_url))

    # If exam/notice/datesheet/syllabus/project query without explicit department, check CSE & Main Site
    if any(k in q_norm for k in [
        "mse", "mst", "datesheet", "datehseet", "date sheet", "syllabus", "detained",
        "reappear", "synopsis", "major project", "elective", "duty leave", "training",
        "feedback", "answer sheet", "honour", "minor", "notice", "circular"
    ]):
        if not any(url == CSE_SITE for _, url in portals_to_check):
            portals_to_check.append(("CSE Department Portal", CSE_SITE))
        if not any(url == MAIN_SITE for _, url in portals_to_check):
            portals_to_check.append(("GNDEC Main Website", MAIN_SITE))
    elif query_type == "admission":
        portals_to_check.append(("GNDEC Admission Portal", ADMISSION_SITE))
    elif query_type == "exam":
        portals_to_check.append(("GNDEC Exam Portal", EXAM_SITE))
        portals_to_check.append(("GNDEC Main Website", MAIN_SITE))
    elif not portals_to_check:
        portals_to_check.append(("GNDEC Main Website", MAIN_SITE))

    stop_tokens = {
        "give", "me", "the", "of", "for", "in", "on", "at", "to", "from", "and", "or",
        "please", "tell", "show", "what", "is", "are", "about", "gndec", "college",
        "department", "branch", "btech", "mtech", "student", "students", "latest", "new"
    }
    query_tokens = [
        tok for tok in re.findall(r"[a-z0-9]+", q_norm)
        if len(tok) >= 2 and tok not in stop_tokens
    ]

    scored_links = []
    portal_notices_lines = []
    seen_urls = set()

    for portal_label, portal_url in portals_to_check[:2]:
        try:
            res = safe_get(portal_url)
            res.raise_for_status()
            soup = BeautifulSoup(res.text, "html.parser")
        except Exception as e:
            print(f"live_scrape_portal_resources error on {portal_url}:", e)
            continue

        for anchor in soup.find_all("a", href=True):
            href = (anchor.get("href") or "").strip()
            if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue
            full_url = urljoin(portal_url, href)
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)

            # Extract ONLY the immediate text of this <a> tag to avoid Drupal unclosed-tag concatenation
            own_text = next(anchor.stripped_strings, "").strip()
            own_text = re.sub(r"\s+", " ", own_text).strip()
            filename = unquote(href.split("/")[-1]).replace("_", " ").replace("-", " ").strip()
            if filename.lower().endswith(".pdf"):
                filename_clean = filename[:-4].strip()
            else:
                filename_clean = filename

            display_title = own_text if (own_text and len(own_text) < 160) else filename_clean
            if not display_title:
                continue

            combined_norm = normalize(f"{own_text} {filename_clean}")
            is_pdf = ".pdf" in full_url.lower()

            # Record PDF notices and key announcements for the live noticeboard summary
            if is_pdf and len(portal_notices_lines) < 35:
                portal_notices_lines.append(f"- [{portal_label}] **{display_title}** ({filename}): {full_url}")

            score = 0
            # Token overlap scoring
            for tok in query_tokens:
                if tok in {"cse", "ece", "ee", "it", "civil", "me", "mechanical", "appsc"}:
                    if tok in full_url.lower() or tok in combined_norm:
                        score += 12
                    continue
                if tok in combined_norm:
                    score += 28

            # High-precision intent & document type boosts
            wants_datesheet = any(k in q_norm for k in ["datesheet", "datehseet", "date sheet"])
            wants_mse = any(k in q_norm for k in ["mse", "mst", "mid sem", "mid semester"])
            wants_practical = any(k in q_norm for k in ["practical", "lab"])
            wants_syllabus = "syllabus" in q_norm

            has_datesheet = any(k in combined_norm for k in ["datesheet", "date sheet", "date for mse", "schedule"])
            has_mse = any(k in combined_norm for k in ["mse", "mst"])
            has_practical = "practical" in combined_norm
            has_theory = "theory" in combined_norm
            has_syllabus = "syllabus" in combined_norm

            if wants_mse and has_mse:
                score += 85
            if wants_datesheet and has_datesheet:
                score += 90

            if wants_datesheet or (wants_mse and not wants_syllabus):
                if has_syllabus and not wants_syllabus:
                    score -= 65
                if wants_practical:
                    if has_practical:
                        score += 90
                    elif has_theory:
                        score -= 35
                else:
                    if has_theory or "datesheet" in combined_norm:
                        score += 75
                    elif has_practical:
                        score += 25

            if wants_syllabus:
                if has_syllabus:
                    score += 120
                if has_datesheet and not has_syllabus:
                    score -= 40

            for special_kw in [
                "detained", "reappear", "synopsis", "major project", "duty leave",
                "feedback", "elective", "honour", "minor", "answer sheet", "gate",
                "training", "laboratories", "roll of honour", "subject distribution"
            ]:
                if special_kw in q_norm and special_kw in combined_norm:
                    score += 110

            if is_pdf and score > 0:
                score += 22
            if "2026" in combined_norm or "26" in combined_norm:
                score += 15

            if score >= 35:
                scored_links.append({
                    "score": score,
                    "title": display_title,
                    "filename": filename,
                    "url": full_url,
                    "is_pdf": is_pdf,
                    "portal": portal_label,
                })

    scored_links.sort(key=lambda item: item["score"], reverse=True)

    best_link = None
    best_title = ""
    top_pdf_links = []

    if scored_links and scored_links[0]["score"] >= 55:
        best_link = scored_links[0]["url"]
        best_title = f"{scored_links[0]['title']} ({scored_links[0]['filename']})"
        for item in scored_links[:2]:
            if item["is_pdf"] and item["score"] >= 65:
                top_pdf_links.append(item)

    live_sections = []
    if scored_links:
        matched_lines = [
            f"- **{item['title']}** | File: `{item['filename']}` | Official URL: {item['url']}"
            for item in scored_links[:6]
        ]
        live_sections.append(
            "### LIVE MATCHED OFFICIAL RESOURCES FROM GNDEC WEBSITE:\n" + "\n".join(matched_lines)
        )

    if portal_notices_lines:
        live_sections.append(
            "### LIVE NOTICES & CIRCULARS CURRENTLY ON WEBSITE:\n" + "\n".join(portal_notices_lines[:25])
        )

    return best_link, best_title, "\n\n".join(live_sections).strip(), top_pdf_links


def needs_live_portal_scrape(query: str, query_type: str) -> bool:
    q = normalize(query)
    if any(k in q for k in [
        "notice", "notices", "circular", "announcement",
        "datesheet", "datehseet", "date sheet", "mse", "mst", "syllabus",
        "detained", "reappear", "synopsis", "major project", "duty leave",
        "evaluation", "backlog", "supplementary", "makeup", "post matric",
        "income certificate", "bonafide", "no dues", "migration", "pms", "tfw",
        "latest", "new"
    ]):
        return True
    if query_type in ("exam", "notice"):
        return True
    return False


def resolve_official_query(parsed):
    query = parsed.get("raw", "") or parsed.get("normalized", "")
    query_type = classify_query(query)
    department_code = parsed.get("department") or extract_department_from_query(query)
    json_tag = parsed.get("json_tag")
    json_links = parsed.get("json_links") or []
    history = parsed.get("history") or []

    if parsed.get("teacher_name"):
        return find_timetable_link(parsed)

    if query_type == "timetable" or parsed.get("intent") == "timetable":
        tt_res = find_timetable_link(parsed)
        if not tt_res.get("reply") and not tt_res.get("context") and retrieve_gndec_context:
            try:
                kb_ctx, _, _ = retrieve_gndec_context(query, history=history, parsed=parsed)
                if kb_ctx:
                    tt_res["context"] = f"{tt_res.get('context', '')}\n\n{kb_ctx}".strip()
            except Exception as e:
                print("retrieve_gndec_context error in timetable:", e)
        return tt_res

    # Retrieve comprehensive, verified institutional knowledge (instant in-memory lookup)
    kb_context = ""
    kb_link = MAIN_SITE
    kb_meta = {}
    if retrieve_gndec_context:
        try:
            kb_context, kb_link, kb_meta = retrieve_gndec_context(query, history=history, parsed=parsed)
        except Exception as e:
            print("retrieve_gndec_context error:", e)

    # Principal specific query - instant response without network blocking
    if json_tag == "principal_info" or "principal" in normalize(query):
        context = kb_context or (
            "### GNDEC PRINCIPAL DESK\n"
            "- **Principal**: Dr. Sehijpal Singh\n"
            "- **Designation**: Principal, Guru Nanak Dev Engineering College, Ludhiana\n"
            "- **Official Desk**: https://www.gndec.ac.in/?q=node/5\n"
            "- **Email**: principal@gndec.ac.in\n"
            "- **Phone**: 0161-5064501\n"
            "Guru Nanak Dev Engineering College (GNDEC), Ludhiana is led by Principal Dr. Sehijpal Singh."
        )
        return {
            "reply": "",
            "link": PRINCIPAL_DESK_LINK,
            "context": context,
            "exact": "Dr. Sehijpal Singh (Principal, GNDEC)",
            "auto_open": False,
        }

    # Admission query with verified institutional knowledge - instant response without network blocking
    if (query_type == "admission" or parsed.get("intent") == "admission") and kb_context:
        return {
            "reply": "",
            "link": ADMISSION_SITE,
            "context": kb_context,
            "exact": "GNDEC Admissions & Eligibility",
            "auto_open": False,
        }

    # Hostel query with verified institutional knowledge
    if (query_type == "hostel" or parsed.get("intent") == "hostel") and kb_context:
        return {
            "reply": "",
            "link": HOSTEL_PAGE,
            "context": kb_context,
            "exact": "GNDEC Hostel Facilities & Administration",
            "auto_open": False,
        }

    # Attendance query with verified institutional regulations
    if (query_type == "attendance" or parsed.get("intent") == "attendance") and kb_context:
        return {
            "reply": "",
            "link": ACADEMICS_SITE,
            "context": kb_context,
            "exact": "GNDEC Attendance & Academic Regulations",
            "auto_open": False,
        }

    # Fee query with verified institutional fee structure
    if (query_type == "fee" or parsed.get("intent") == "fees") and kb_context:
        return {
            "reply": "",
            "link": FEE_NOTICE_PDF,
            "context": kb_context,
            "exact": "GNDEC Fee Structure & Payment Guidelines",
            "auto_open": False,
        }

    # Placement query with verified T&P records
    if (query_type == "placement" or parsed.get("intent") == "placements") and kb_context:
        return {
            "reply": "",
            "link": TNP_SITE,
            "context": kb_context,
            "exact": "GNDEC Training & Placement Cell",
            "auto_open": False,
        }

    # Library query with verified central library resources
    if (query_type == "library" or parsed.get("intent") == "library") and kb_context:
        return {
            "reply": "",
            "link": MAIN_SITE,
            "context": kb_context,
            "exact": "GNDEC Central Library",
            "auto_open": False,
        }

    # Re-evaluation / exam rules query with verified institutional knowledge
    if (query_type == "exam" or parsed.get("intent") == "exams") and kb_context and any(
        term in normalize(query) for term in ["re evaluation", "re-evaluation", "reevaluation", "rechecking", "grading", "evaluation", "makeup", "supplementary"]
    ):
        return {
            "reply": "",
            "link": EXAM_SITE,
            "context": kb_context,
            "exact": "GNDEC Autonomous Examination Branch",
            "auto_open": False,
        }

    # 1. Run live portal scraping only when query asks for live notices, datesheets, syllabi, or circulars
    live_best_link, live_best_title, live_portal_context, top_pdf_links = None, "", "", []
    if needs_live_portal_scrape(query, query_type):
        live_best_link, live_best_title, live_portal_context, top_pdf_links = live_scrape_portal_resources(
            query, department_code=department_code, query_type=query_type
        )

    # 2. Query-specific indexed document resolution (from crawler index: node/85, CSE archives, admission notices)
    indexed_matches = []
    if search_indexed_documents:
        try:
            indexed_matches = search_indexed_documents(
                query,
                department=department_code,
                top_k=5
            )
        except Exception as e:
            print("search_indexed_documents error in resolver:", e)

    # Contextual follow-up check: if user asked "iska PDF do", "pdf do", or pronoun reference
    if parsed.get("wants_pdf") and history:
        prev_pdf_link = None
        for turn in reversed(history[-4:]):
            txt = turn.get("text") or turn.get("content") or ""
            pdf_urls = re.findall(r'https?://[^\s<>"]+?\.pdf', txt, re.I)
            if pdf_urls:
                prev_pdf_link = pdf_urls[0]
                break
        if not prev_pdf_link and indexed_matches:
            for dm in indexed_matches:
                if dm.get("doc_type") == "pdf":
                    prev_pdf_link = dm.get("url")
                    break
        if prev_pdf_link:
            return {
                "reply": "",
                "link": prev_pdf_link,
                "context": f"Official requested PDF document: {prev_pdf_link}",
                "exact": "Official PDF Document",
                "auto_open": True,
                "top_pdf_links": [prev_pdf_link],
            }

    # Specific documents from node/85 or CSE (e.g. Income Certificate, PMS, Bonafide, No-Dues, Migration, Fee Waiver, MSE Datesheet, Major Project)
    if indexed_matches and any(term in normalize(query) for term in [
        "income certificate", "income affidavit", "pms", "post matric",
        "bonafide", "no dues", "no-dues", "migration", "fee waiver", "fws",
        "datesheet", "date sheet", "major project", "synopsis", "project evaluation", "project", "detainee",
        "identity card", "duplicate id", "refund policy", "refund"
    ]):
        top_doc = indexed_matches[0]
        doc_ctx_parts = [
            f"### OFFICIAL GNDEC DOCUMENT / NOTICE:\n- **Title**: {top_doc['title']}\n- **Category**: {top_doc.get('category')}\n- **Direct Link**: {top_doc['url']}"
        ]
        if top_doc.get("date"):
            doc_ctx_parts.append(f"- **Date**: {top_doc['date']}")
        if top_doc.get("extracted_text"):
            doc_ctx_parts.append(f"- **Extracted Summary**:\n{top_doc['extracted_text']}")
        if len(indexed_matches) > 1:
            doc_ctx_parts.append("### RELATED OFFICIAL DOCUMENTS:\n" + "\n".join(
                f"- **{d['title']}**: {d['url']}" for d in indexed_matches[1:4]
            ))
        combined_doc_ctx = "\n\n".join(doc_ctx_parts)
        return {
            "reply": "",
            "link": top_doc["url"],
            "context": f"{combined_doc_ctx}\n\n{live_portal_context}".strip(),
            "exact": top_doc["title"],
            "auto_open": True if top_doc.get("doc_type") == "pdf" else False,
            "top_pdf_links": [d["url"] for d in indexed_matches if d.get("doc_type") == "pdf"][:3],
        }

    # Latest CSE notice query
    if (parsed.get("intent") == "notice" and (department_code == "CSE" or "cse" in normalize(query))) or (
        "cse" in normalize(query) and any(w in normalize(query) for w in ["latest notice", "notices", "circular"])
    ):
        latest_cse = get_latest_cse_notice() if get_latest_cse_notice else None
        if latest_cse:
            cse_notice_ctx = f"### LATEST CSE DEPARTMENT OFFICIAL NOTICE:\n- **Title**: {latest_cse['title']}\n- **Date**: {latest_cse.get('date', 'Recent')}\n- **Direct Official URL**: {latest_cse['url']}"
            if latest_cse.get("extracted_text"):
                cse_notice_ctx += f"\n- **Extracted Content**:\n{latest_cse['extracted_text']}"
            return {
                "reply": "",
                "link": latest_cse["url"],
                "context": f"{cse_notice_ctx}\n\n{live_portal_context}".strip(),
                "exact": f"{latest_cse['title']} ({latest_cse.get('date', '')})",
                "auto_open": True if ".pdf" in latest_cse["url"].lower() else False,
                "top_pdf_links": [latest_cse["url"]] if ".pdf" in latest_cse["url"].lower() else [item["url"] for item in top_pdf_links],
            }

    # 3. Retrieve comprehensive, verified institutional knowledge
    kb_context = ""
    kb_link = MAIN_SITE
    kb_meta = {}
    if retrieve_gndec_context:
        try:
            kb_context, kb_link, kb_meta = retrieve_gndec_context(query, history=history, parsed=parsed)
        except Exception as e:
            print("retrieve_gndec_context error:", e)

    # Specific HOD Query (e.g. "who is hod of cse", "it hod", "civil head of department")
    is_hod_query = any(term in normalize(query) for term in [
        "hod", "head of department", "department head", "head of the department",
        "h.o.d", "vibhag pramukh", "vibhagadhyaksh", "hods"
    ])
    if is_hod_query:
        if not department_code:
            norm_q = normalize(query)
            if "cse" in norm_q or "computer science" in norm_q:
                department_code = "CSE"
            elif "ece" in norm_q or "electronics" in norm_q:
                department_code = "ECE"
            elif re.search(r"\bit\b", norm_q) or "information technology" in norm_q:
                department_code = "IT"
            elif re.search(r"\bee\b", norm_q) or "electrical" in norm_q:
                department_code = "EE"
            elif "civil" in norm_q or re.search(r"\bce\b", norm_q):
                department_code = "CIVIL"
            elif "mechanical" in norm_q or "mech" in norm_q or re.search(r"\bme\b", norm_q):
                department_code = "MECHANICAL"
            elif "applied" in norm_q or "appsc" in norm_q:
                department_code = "APPSC"
            elif "mba" in norm_q or "business" in norm_q or "management" in norm_q:
                department_code = "MBA"
            elif "mca" in norm_q or "bca" in norm_q or "computer applications" in norm_q:
                department_code = "MCA"
            elif "architecture" in norm_q or "arch" in norm_q:
                department_code = "ARCH"

        if department_code and department_code in GNDEC_DEPARTMENT_LEADERSHIP:
            leader = GNDEC_DEPARTMENT_LEADERSHIP[department_code]
            hod_context = (
                f"### OFFICIAL GNDEC HEAD OF DEPARTMENT (HOD) RECORD:\n"
                f"- **Department**: {leader['dept_name']}\n"
                f"- **Head of Department (HOD)**: {leader['hod_name']}\n"
                f"- **Designation**: {leader['designation']}\n"
                f"- **Email**: {leader['email']}\n"
                f"- **Department Portal**: {leader['portal']}\n"
                f"- **Programs Offered**: {leader.get('programs', '')}\n\n"
                f"VERIFIED INFORMATION: The official Head of Department (HOD) for {leader['dept_name']} at Guru Nanak Dev Engineering College is {leader['hod_name']}."
            )
            return {
                "reply": "",
                "link": leader["portal"],
                "context": hod_context,
                "exact": f"{leader['hod_name']} (HOD, {leader['dept_name']})",
                "auto_open": False,
            }
        else:
            seen_depts = set()
            directory_lines = []
            for code, info in GNDEC_DEPARTMENT_LEADERSHIP.items():
                if info["dept_name"] in seen_depts:
                    continue
                seen_depts.add(info["dept_name"])
                directory_lines.append(
                    f"- **{info['dept_name']}**: HOD {info['hod_name']} ({info['designation']}, Email: {info['email']}, Portal: {info['portal']})"
                )
            all_hods_ctx = (
                "### OFFICIAL GNDEC HEADS OF DEPARTMENTS (HODs) DIRECTORY:\n"
                f"- **Principal**: {GNDEC_PRINCIPAL['name']} ({GNDEC_PRINCIPAL['designation']}, Phone: {GNDEC_PRINCIPAL['phone']}, Email: {GNDEC_PRINCIPAL['email']}, Desk: {GNDEC_PRINCIPAL['desk_link']})\n"
                + "\n".join(directory_lines)
            )
            return {
                "reply": "",
                "link": MAIN_SITE,
                "context": all_hods_ctx,
                "exact": "GNDEC Heads of Departments (HODs) Directory",
                "auto_open": False,
            }

    # Department Faculty / Staff / Lab specific queries
    if query_type == "department" and department_code and any(
        term in normalize(query) for term in ["faculty", "staff", "lab", "contact", "phone", "email"]
    ):
        department_link, page_context, exact = find_department_resource(parsed)
        dept_live_context = exact if exact else page_context[:1800]
        combined = "\n\n".join(part for part in [dept_live_context, live_portal_context, kb_context] if part).strip()
        return {
            "reply": "",
            "link": live_best_link or department_link or kb_link or MAIN_SITE,
            "context": combined or DEFAULT_CONTEXT,
            "exact": exact or live_best_title or f"GNDEC Department of {department_code}",
            "auto_open": False,
        }

    # Principal specific query
    if json_tag == "principal_info" or "principal" in normalize(query):
        principal_context = scrape_structured_text(PRINCIPAL_DESK_LINK, 14000, min_len=3)
        if not principal_context:
            principal_context = scrape_text(PRINCIPAL_DESK_LINK, 14000)
        combined = f"{principal_context}\n\n{kb_context}".strip()
        return {
            "reply": "",
            "link": PRINCIPAL_DESK_LINK,
            "context": combined or "Official GNDEC principal desk resource.",
            "exact": "GNDEC Principal Desk",
            "auto_open": False,
        }

    # SRE Exam
    if json_tag == "sre_exam":
        res = build_sre_resource(json_links)
        if kb_context:
            res["context"] = f"{kb_context}\n\n{res.get('context', '')}".strip()
        return res

    # Candidate link selection: prioritize high-confidence live scraped PDF/resource link
    chosen_link = live_best_link or kb_link
    if not live_best_link:
        if json_links:
            chosen_link = json_links[0]
        elif (not chosen_link or chosen_link == MAIN_SITE) and not kb_context:
            best_found_link, _ = find_best_resource(query)
            if best_found_link:
                chosen_link = best_found_link

    # Integrate predefined responses if available from intents.json
    json_responses = parsed.get("json_responses") or []
    extra_chunks = []
    if live_portal_context:
        extra_chunks.append(live_portal_context)
    if json_responses:
        extra_chunks.append("\n".join(json_responses))

    # If chosen_link is a live HTML page (not PDF), also scrape its text if not already covered
    if chosen_link and ".pdf" not in chosen_link.lower() and chosen_link not in (MAIN_SITE, kb_link, ADMISSION_SITE) and not kb_context:
        try:
            scraped_page = scrape_structured_text(chosen_link, 8000, min_len=3)
            if scraped_page:
                extra_chunks.append(scraped_page[:3500])
        except Exception:
            pass

    if kb_context or extra_chunks:
        full_context = "\n\n".join(extra_chunks + ([kb_context] if kb_context else [])).strip()
        return {
            "reply": "",
            "link": chosen_link or MAIN_SITE,
            "context": full_context,
            "exact": live_best_title or kb_meta.get("title", ""),
            "auto_open": True if (live_best_link and ".pdf" in live_best_link.lower()) else kb_meta.get("auto_open", False),
            "top_pdf_links": [item["url"] for item in top_pdf_links],
        }

    # Fallback to web search / scrape if no kb_context matched
    link, page_text = find_best_resource(query)
    if not link:
        return {
            "reply": "",
            "link": MAIN_SITE,
            "context": DEFAULT_CONTEXT,
            "exact": "",
            "auto_open": False,
        }

    page_context = scrape_text(link, 14000)
    if not page_context:
        page_context = clean_lines(page_text)

    exact = exact_extract(query, page_context)
    chunks = extract_relevant_chunks(query, page_context, top_k=4)

    if exact.strip():
        context = exact + "\n\n" + "\n\n".join(chunks[:2])
    else:
        context = "\n\n".join(chunks) if chunks else page_context[:1400]

    if not context.strip():
        context = DEFAULT_CONTEXT

    return {
        "reply": "",
        "link": link,
        "context": context,
        "exact": exact,
        "auto_open": False,
    }
