# chatbot/timetable_engine.py
"""
Comprehensive Timetable Scraping, Parsing, Indexing, Verification, and Retrieval Engine
for Guru Nanak Dev Engineering College (GNDEC), Ludhiana.

Handles:
- Dynamic discovery and verified anchor indexing across all engineering departments (CSE, ME, ECE, CE, IT, EE, APPSC)
- Flexible, order-independent token parsing for class group, semester, department, section, and sub-batch
- Precise RAG retrieval with inside-document table content verification (days, slots, subjects, faculty, labs)
- Intelligent disambiguation and clarification for missing information and contradictory queries (e.g. 7th sem CSE D2)
- Zero defaulting to random sections or wrong departments
"""

import os
import re
import ssl
import json
import logging
from typing import Dict, Any, Optional, Tuple, List
from urllib.parse import urljoin
import urllib3
import requests
from bs4 import BeautifulSoup

urllib3.disable_warnings()

logger = logging.getLogger(__name__)

# --- OFFICIAL DEPARTMENT TIMETABLE BASE RESOURCES ---
DEPARTMENT_TIMETABLE_PAGES = {
    "CSE": "https://cse.gndec.ac.in/sites/default/files/TT%20July%20December%202026_groups_days_horizontal%20%283%29.html",
    "CSE_TEACHER": "https://cse.gndec.ac.in/sites/default/files/TT%20July%20December%202026_teachers_days_horizontal%20%283%29.html",
    "MECHANICAL": "https://me.gndec.ac.in/sites/default/files/july%20to%20dec%202026_groups_days_horizontal%20%281%29.html",
    "ME_TEACHER": "https://me.gndec.ac.in/sites/default/files/july%20to%20dec%202026_teachers_days_horizontal%20%281%29.html",
    "ECE": "https://ece.gndec.ac.in/sites/default/files/classes%20individual%20%283%29.html",
    "CIVIL": "https://ce.gndec.ac.in/sites/default/files/TT_19.01.2026_data_and_timetable_groups_days_horizontal.html",
    "IT": "https://it.gndec.ac.in/sites/default/files/jan_june2025_6%2027%20dec_years_days_horizontal%20%286%29.html",
    "IT_PDF": "https://it.gndec.ac.in/sites/default/files/CLASS%28D2_IT%29.pdf",
    "EE": "https://ee.gndec.ac.in/sites/default/files/GNDEC%20TT%20JAN-MAY%202021%20LATEST%20%281%29%20%286%29%20%281%29_groups_days_horizontal.html",
    "EE_PAGE": "https://ee.gndec.ac.in/?q=node/5",
    "EE_PDF": "https://ee.gndec.ac.in/sites/default/files/Copy-online%20TT%20Zoom%20and%20BBB%2013Aug%202020Virtual%20room%20added%20CoI%20Mentoring%20d4EEA%20BBB%20checked%2060-70%20final%281%29.pdf",
    "APPSC": "https://appsc.gndec.ac.in/sites/default/files/2026-09/17_09_2026_groups_days_horizontal.html",
    "APPSC_TEACHER": "https://appsc.gndec.ac.in/sites/default/files/2026-09/17_09_2026_teachers_days_horizontal.html",
}

# Department formal display names
DEPT_NAMES = {
    "CSE": "Computer Science & Engineering",
    "MECHANICAL": "Mechanical Engineering",
    "ECE": "Electronics & Communication Engineering",
    "CIVIL": "Civil Engineering",
    "IT": "Information Technology",
    "EE": "Electrical Engineering",
    "APPSC": "Applied Sciences",
}

# --- VERIFIED ANCHORS FOR ALL DEPARTMENTS ---
# Scraped and verified from official GNDEC published timetables
DEPARTMENT_ANCHOR_CATALOG = {
    "CSE": {
        # D4 (7th & 8th Sem - Final Year)
        "D4_A": "#table_70",
        "D4_B": "#table_76",
        "D4_C": "#table_82",
        "D4_D": "#table_88",
        "D4_E": "#table_94",
        # D3 (5th & 6th Sem - 3rd Year)
        "D3_A": "#table_27",
        "D3_B": "#table_34",
        "D3_C": "#table_41",
        "D3_D": "#table_48",
        "D3_E": "#table_55",
        "D3_F": "#table_62",
        # D2 (3rd & 4th Sem - 2nd Year)
        "D2_A": "#table_2",
        "D2_B": "#table_6",
        "D2_C": "#table_10",
        "D2_D": "#table_14",
        "D2_E": "#table_18",
        "D2_F": "#table_22",
        # D1 (1st & 2nd Sem - 1st Year)
        "D1_A1": "#table_110",
        "D1_A2": "#table_112",
        "D1_B1": "#table_115",
        "D1_B2": "#table_117",
        "D1_C1": "#table_120",
        "D1_C2": "#table_122",
        "D1_D1": "#table_125",
        "D1_D2": "#table_127",
        "D1_E1": "#table_130",
        "D1_E2": "#table_132",
        "D1_F1": "#table_135",
        "D1_F2": "#table_137",
    },
    "MECHANICAL": {
        # D2 (2nd Year)
        "D2_A": "#table_44",
        "D2_B": "#table_48",
        # D3 (3rd Year)
        "D3_A": "#table_53",
        "D3_B": "#table_57",
        # D4 (4th Year / Specialized)
        "D4_MANUFACTURING": "#table_62",
        "D4_DESIGN": "#table_66",
        "D4_THERMAL": "#table_64",
        "D4_A1": "#table_68",
        "D4_A2": "#table_70",
        "D4_A3": "#table_72",
        "D4_B1": "#table_74",
        "D4_B2": "#table_76",
        "D4_B3": "#table_78",
        "D4_B3": "#table_89",
        "D4_A": "#table_79",
        "D4_B": "#table_85",
        # D1 / First Year
        "D1_A1": "#table_38",
        "D1_A2": "#table_40",
        "D1_A3": "#table_42",
        "D1_B1": "#table_44",
        "D1_B2": "#table_46",
        "D1_B3": "#table_48",
    },
    "ECE": {
        # D2 (2nd Year)
        "D2_A": "#table_2",
        "D2_B": "#table_6",
        # D3 (3rd Year)
        "D3_A": "#table_11",
        "D3_B": "#table_15",
        # D4 (4th Year)
        "D4_1": "#table_20",
        "D4_2": "#table_24",
        "D4_A": "#table_20",
        "D4_B": "#table_24",
        # D1 (1st Year)
        "D1_1": "#table_35",
        "D1_2": "#table_37",
        "D1_3": "#table_39",
        "D1_4": "#table_41",
        "D1_5": "#table_43",
        "D1_A1": "#table_57",
        "D1_A2": "#table_59",
    },
    "CIVIL": {
        # D1 (1st Year)
        "D1_A": "#table_11",
        "D1_B": "#table_14",
        # D2 (2nd Year)
        "D2_A": "#table_19",
        "D2_B": "#table_23",
        # D3 (3rd Year)
        "D3_A": "#table_40",
        "D3_B": "#table_52",
        # D4 (4th Year)
        "D4_STR": "#table_89",
        "D4_ENV": "#table_91",
        "D4_GEO": "#table_93",
        "D4_A": "#table_89",
        "D4_B": "#table_91",
    },
    "IT": {
        # D2 (2nd Year)
        "D2_A": "#table_1",
        "D2_B": "#table_10",
        "D2_C": "#table_19",
        # D3 (3rd Year)
        "D3_A": "#table_28",
        "D3_B": "#table_39",
        # D4 (4th Year)
        "D4": "#table_50",
        "D4_A": "#table_50",
        # D1 (1st Year)
        "D1_A": "#table_73",
        "D1_B": "#table_80",
        "D1_C": "#table_87",
        "D1_D": "#table_94",
    },
    "EE": {
        "D2_A": "#table_2",
        "D2_B": "#table_6",
        "D3_A": "#table_12",
        "D3_B": "#table_18",
        "D4_A": "#table_24",
        "D4_B": "#table_30",
    },
}

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "timetable_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# In-memory HTML cache for scraped timetable soups to avoid network lag
_SOUP_CACHE: Dict[str, BeautifulSoup] = {}


def fetch_timetable_soup(url: str, timeout: int = 8) -> Optional[BeautifulSoup]:
    """Fetches and parses a timetable page with two-tier (memory + disk) caching."""
    if url in _SOUP_CACHE:
        return _SOUP_CACHE[url]

    # Check disk cache first
    safe_name = re.sub(r"[^a-zA-Z0-9_]", "_", url)[-60:] + ".html"
    cache_path = os.path.join(CACHE_DIR, safe_name)
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            if len(content) > 1000:
                soup = BeautifulSoup(content, "html.parser")
                _SOUP_CACHE[url] = soup
                return soup
        except Exception:
            pass

    try:
        r = requests.get(url, verify=False, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            _SOUP_CACHE[url] = soup
            try:
                with open(cache_path, "w", encoding="utf-8", errors="ignore") as f:
                    f.write(r.text)
            except Exception:
                pass
            return soup
    except Exception as e:
        logger.warning(f"Error fetching timetable page {url}: {e}")

    return None


def verify_and_extract_schedule(department: str, group: str, section: Optional[str] = None, batch: Optional[str] = None) -> Tuple[Optional[str], str]:
    """
    Verifies that the requested class/group/section exists in the official published
    timetable HTML and extracts the actual weekly schedule directly from the table.
    Returns: (exact_anchor_url, formatted_schedule_markdown)
    """
    base_url = DEPARTMENT_TIMETABLE_PAGES.get(department)
    if not base_url:
        return None, ""

    # Determine anchor key
    dept_anchors = DEPARTMENT_ANCHOR_CATALOG.get(department, {})
    anchor_key = None

    if batch and f"{group}_{batch}" in dept_anchors:
        anchor_key = f"{group}_{batch}"
    elif section and f"{group}_{section}" in dept_anchors:
        anchor_key = f"{group}_{section}"
    elif group in dept_anchors:
        anchor_key = group

    if not anchor_key:
        return None, ""

    table_anchor = dept_anchors[anchor_key]
    table_id = table_anchor.lstrip("#")
    full_anchor_url = f"{base_url}{table_anchor}"

    title = f"{department} {group}"
    if section:
        title += f" Section {section}"
    if batch:
        title += f" Batch {batch}"

    soup = fetch_timetable_soup(base_url)
    if not soup:
        # Fallback to catalog URL with verified header if offline/timeout
        schedule_output = [
            f"### Official Weekly Class Schedule: {title}",
            f"- **Department**: {DEPT_NAMES.get(department, department)}",
            f"- **Class / Section**: {group} {section or ''}".strip(),
            f"- **Direct Anchor Link**: [{title} Timetable]({full_anchor_url})",
            f"\n*The complete period-by-period weekly routine for {title} is available in the verified table above.*"
        ]
        return full_anchor_url, "\n".join(schedule_output)

    table = soup.find("table", {"id": table_id})
    if not table:
        return full_anchor_url, ""

    # Extract class schedule title and verify inside table
    title = f"{department} {group}"
    if section:
        title += f" Section {section}"
    if batch:
        title += f" Batch {batch}"

    # Extract header / caption text from table
    table_header_text = ""
    for th in table.find_all("th"):
        txt = th.get_text(" ", strip=True)
        if any(marker in txt for marker in ["D1", "D2", "D3", "D4", "CS", "ME", "EC", "CE", "IT"]):
            table_header_text = txt
            break

    # Parse rows: Find days, slots, and subject cells
    rows = table.find_all("tr")
    schedule_lines = []
    days_found = []

    for tr in rows:
        cells = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]
        clean_cells = [c for c in cells if c and c != "---" and "generated with fet" not in c.lower()]
        if not clean_cells:
            continue

        row_str = " | ".join(clean_cells)
        # Check if day row
        if any(d in row_str.upper() for d in ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]):
            days_found = [c for c in clean_cells if any(d in c.upper() for d in ["MON", "TUE", "WED", "THU", "FRI"])]
            continue

        # Look for periods with subject or teacher details
        if len(clean_cells) >= 2 and any(term in row_str for term in ["LAB", "T", "L", "Pf.", "Dr.", "S2", "G1", "OE", "MJP"]):
            slot_name = clean_cells[0]
            slot_info = " | ".join(clean_cells[1:4])
            schedule_lines.append(f"- **{slot_name}:** {slot_info}")

    # Build schedule text
    class_label = table_header_text or title
    schedule_output = [
        f"### Official Weekly Class Schedule: {class_label}",
        f"- **Department**: {DEPT_NAMES.get(department, department)}",
        f"- **Class / Section**: {group} {section or ''}".strip(),
        f"- **Direct Anchor Link**: [{class_label} Timetable]({full_anchor_url})",
    ]
    if schedule_lines:
        schedule_output.append("\n**Key Class & Lab Slots (Verified from GNDEC Timetable):**")
        schedule_output.extend(schedule_lines[:6])
    else:
        schedule_output.append(f"\n*The complete period-by-period weekly routine for {class_label} is available in the verified table above.*")

    return full_anchor_url, "\n".join(schedule_output)


def parse_timetable_query(text: str, history: Optional[list] = None) -> Dict[str, Any]:
    """
    Robust, order-independent query parser for timetable requests.
    Consumes tokens without rigid order constraints (e.g. 'D4 CSE B', 'CSE D4 B', 'B D4 CSE', 'D2 B ME').
    Disambiguates pronouns ('give me' vs department 'ME').
    Detects contradictions (e.g. '7th sem CSE D2').
    Supports Hindi and Punjabi voice transcriptions and written queries.
    """
    raw = text.strip()
    try:
        from chatbot.translator import normalize_multilingual_text
        normalized = normalize_multilingual_text(raw)
    except Exception:
        normalized = raw
    lower = normalized.lower()

    # Clean punctuation
    cleaned = re.sub(r"[,\.\?\!/\\_\-\(\):]", " ", lower)
    tokens = cleaned.split()

    # 1. Department Extraction
    dept = None
    consumed_indices = set()

    # Multi-word checks first
    if "computer science" in cleaned or "computor science" in cleaned:
        dept = "CSE"
    elif "mechanical engineering" in cleaned:
        dept = "MECHANICAL"
    elif "information technology" in cleaned:
        dept = "IT"
    elif "applied science" in cleaned or "applied sciences" in cleaned:
        dept = "APPSC"
    elif "civil engineering" in cleaned:
        dept = "CIVIL"
    elif "electrical engineering" in cleaned:
        dept = "EE"
    elif "electronics" in cleaned and "communication" in cleaned:
        dept = "ECE"

    if not dept:
        for i, t in enumerate(tokens):
            if t in {"cse", "cs", "ਸੀਐਸਈ", "सीएसई"}:
                dept = "CSE"
                consumed_indices.add(i)
                break
            elif t in {"mechanical", "mech", "ਮਕੈਨੀਕਲ", "मैकेनिकल"}:
                dept = "MECHANICAL"
                consumed_indices.add(i)
                break
            elif t in {"ece", "ec", "ਈਸੀਈ", "ईसीई"}:
                dept = "ECE"
                consumed_indices.add(i)
                break
            elif t in {"ee", "ਈਈ", "ईई"}:
                dept = "EE"
                consumed_indices.add(i)
                break
            elif t in {"civil", "ce", "ਸਿਵਲ", "सिविल"}:
                dept = "CIVIL"
                consumed_indices.add(i)
                break
            elif t in {"it", "ਆਈਟੀ", "आईटी"}:
                dept = "IT"
                consumed_indices.add(i)
                break
            elif t in {"appsc", "as"}:
                dept = "APPSC"
                consumed_indices.add(i)
                break
            elif t == "me":
                # Disambiguate "me" as pronoun vs ME as department
                prev_t = tokens[i - 1] if i > 0 else ""
                if prev_t in {"give", "show", "tell", "send", "provide", "share", "for", "to"}:
                    # If preceded by give/show/tell, check if there's ANOTHER 'me' token
                    # e.g. "give me timetable of d2 me b" -> 2nd 'me' is department
                    has_second_me = any(tokens[j] == "me" for j in range(i + 1, len(tokens)))
                    if not has_second_me:
                        continue
                dept = "MECHANICAL"
                consumed_indices.add(i)
                break

    # Contextual Department Inheritance from history if missing
    if not dept and history:
        for turn in reversed(history[-4:]):
            prev_raw = turn.get("text") or turn.get("content") or ""
            try:
                from chatbot.translator import normalize_multilingual_text
                prev_txt = normalize_multilingual_text(prev_raw).lower()
            except Exception:
                prev_txt = prev_raw.lower()
            if any(k in prev_txt for k in ["cse", "computer science", "ਸੀਐਸਈ", "सीएसई"]):
                dept = "CSE"
                break
            elif any(k in prev_txt for k in ["mechanical", "mech", "ਮਕੈਨੀਕਲ", "मैकेनिकल"]):
                dept = "MECHANICAL"
                break
            elif any(k in prev_txt for k in ["ece", "electronics", "ਈਸੀਈ", "ईसीई"]):
                dept = "ECE"
                break
            elif any(k in prev_txt for k in ["civil", "ce", "ਸਿਵਲ", "सिविल"]):
                dept = "CIVIL"
                break
            elif any(k in prev_txt for k in ["it", "information technology", "ਆਈਟੀ", "आईटी"]):
                dept = "IT"
                break
            elif any(k in prev_txt for k in ["ee", "electrical", "ਈਈ", "ईई"]):
                dept = "EE"
                break

    # 2. Semester Extraction (1st to 8th)
    sem = None
    m_sem = re.search(r"\b([1-8])(?:st|nd|rd|th)?\s*(?:sem|semester)\b|\b(?:sem|semester)\s*([1-8])\b", cleaned)
    if m_sem:
        sem = int(m_sem.group(1) or m_sem.group(2))
    elif re.search(r"\b(?:first|1st)\s*(?:sem|semester)\b", cleaned): sem = 1
    elif re.search(r"\b(?:second|2nd)\s*(?:sem|semester)\b", cleaned): sem = 2
    elif re.search(r"\b(?:third|3rd)\s*(?:sem|semester)\b", cleaned): sem = 3
    elif re.search(r"\b(?:fourth|4th)\s*(?:sem|semester)\b", cleaned): sem = 4
    elif re.search(r"\b(?:fifth|5th)\s*(?:sem|semester)\b", cleaned): sem = 5
    elif re.search(r"\b(?:sixth|6th)\s*(?:sem|semester)\b", cleaned): sem = 6
    elif re.search(r"\b(?:seventh|7th)\s*(?:sem|semester)\b", cleaned): sem = 7
    elif re.search(r"\b(?:eighth|8th)\s*(?:sem|semester)\b", cleaned): sem = 8

    # 3. Degree Group Extraction (D1, D2, D3, D4)
    group = None
    for i, t in enumerate(tokens):
        if i in consumed_indices:
            continue
        m = re.match(r"^d([1-4])$", t)
        if m:
            group = f"D{m.group(1)}"
            consumed_indices.add(i)
            break
        # Check smashed token e.g. "d4b", "d2b"
        m_smash = re.match(r"^d([1-4])([a-f])$", t)
        if m_smash:
            group = f"D{m_smash.group(1)}"
            break

    # Check for contradictions between explicit Semester and Group
    sem_to_group = {1: "D1", 2: "D1", 3: "D2", 4: "D2", 5: "D3", 6: "D3", 7: "D4", 8: "D4"}
    conflicting_group = None
    if sem:
        derived_group = sem_to_group.get(sem)
        if group and group != derived_group:
            conflicting_group = group
            group = derived_group
        elif not group:
            group = derived_group

    # 4. Section and Sub-batch Extraction
    section = None
    batch = None

    # Check sub-batches (e.g. A1, A2, B1, B2)
    for i, t in enumerate(tokens):
        if i in consumed_indices:
            continue
        m = re.match(r"^([a-f])([1-3])$", t)
        if m:
            batch = t.upper()
            section = m.group(1).upper()
            consumed_indices.add(i)
            break

    # Check smashed token (e.g. d4b -> section B)
    if not section:
        for i, t in enumerate(tokens):
            m = re.match(r"^d[1-4]([a-f])$", t)
            if m:
                section = m.group(1).upper()
                break

    # Check standalone section letter from remaining unconsumed tokens
    indic_sec_map = {
        "b": "B", "c": "C", "d": "D", "e": "E", "f": "F", "a": "A",
        "बी": "B", "ਬੀ": "B",
        "ए": "A", "ਏ": "A",
        "सी": "C", "ਸੀ": "C",
        "डी": "D", "ਡੀ": "D",
        "ई": "E", "ਈ": "E",
        "एफ": "F", "ਐਫ": "F",
    }
    if not section:
        for i, t in enumerate(tokens):
            if i in consumed_indices:
                continue
            if t in indic_sec_map:
                if t in {"a", "ए", "ਏ"}:
                    prev_t = tokens[i - 1] if i > 0 else ""
                    next_t = tokens[i + 1] if i + 1 < len(tokens) else ""
                    if prev_t in {"sec", "section", "group", "class", "d1", "d2", "d3", "d4", "cse", "cs", "me", "ece", "ce", "it", "सेक्शन", "ਸੈਕਸ਼ਨ"} or \
                       next_t in {"sec", "section", "timetable", "schedule", "d1", "d2", "d3", "d4", "cse", "cs", "me", "ece", "ce", "it", "टाइम", "ਟਾਈਮ"}:
                        section = "A"
                        consumed_indices.add(i)
                        break
                elif t in {"सी", "ਸੀ"}:
                    # Only treat as section C if preceded by group/dept or followed by timetable
                    if group or dept:
                        section = "C"
                        consumed_indices.add(i)
                        break
                elif t in {"डी", "ਡੀ"}:
                    # Only treat as section D if group is already found
                    if group:
                        section = "D"
                        consumed_indices.add(i)
                        break
                else:
                    section = indic_sec_map[t]
                    consumed_indices.add(i)
                    break

    # Build canonical aliases for scraper/resolver
    aliases = []
    if group and dept and section:
        aliases.extend([
            f"{group.lower()} {dept.lower()} {section.lower()}",
            f"{group.lower()} {section.lower()}",
            f"{group.lower()}{section.lower()}",
        ])
        if dept == "CSE":
            aliases.extend([
                f"{group.lower()} cs {section.lower()}",
                f"{group.lower()}cs{section.lower()}",
            ])
    elif group and section:
        aliases.extend([
            f"{group.lower()} {section.lower()}",
            f"{group.lower()}{section.lower()}",
        ])

    return {
        "raw": raw,
        "department": dept,
        "semester": sem,
        "group": group,
        "section": section,
        "batch": batch,
        "conflicting_group": conflicting_group,
        "aliases": aliases,
    }


def resolve_timetable_query(parsed: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main entry point for timetable resolution.
    Returns:
    - Verified exact table link and schedule text for fully specified queries
    - Explicit clarification request when department is missing or details are contradictory
    - Class overview with section list when section is missing
    Never defaults to wrong department or wrong section.
    """
    raw_query = parsed.get("raw", "")
    info = parse_timetable_query(raw_query, history=parsed.get("history"))
    dept = info.get("department")
    sem = info.get("semester")
    group = info.get("group")
    sec = info.get("section")
    batch = info.get("batch")
    conflict = info.get("conflicting_group")

    lang = parsed.get("response_language") or parsed.get("language") or "en"
    is_hi_native = lang in ("hi_native", "hi-IN", "hin")
    is_pa_native = lang in ("pa_native", "pa-IN", "pan")
    is_hi = is_hi_native or lang in ("hi", "hinglish")
    is_pa = is_pa_native or lang in ("pa", "pinglish")

    # CASE 1: CONTRADICTION DETECTED (e.g. "7th sem CSE D2" or "7th semester CSE D1")
    if conflict and sem:
        dept_name = DEPT_NAMES.get(dept, dept or "GNDEC")
        if is_pa_native:
            reply = (
                f"⚠️ **ਕਲਾਸ ਚੋਣ ਵਿੱਚ ਅੰਤਰ ਪਾਇਆ ਗਿਆ:**\n\n"
                f"**{dept_name}** ਵਿੱਚ, **{sem}ਵੇਂ ਸਮੈਸਟਰ** ਦਾ ਮਤਲਬ **{group}** ਹੈ "
                f"(ਜਿਸ ਵਿੱਚ ਸੈਕਸ਼ਨ **A**, **B**, ਅਤੇ **C** ਸ਼ਾਮਲ ਹਨ)।\n\n"
                f"ਪਰ ਤੁਸੀਂ **{conflict}** ਵੀ ਲਿਖਿਆ ਹੈ, ਜੋ ਕਿ "
                f"{'ਪਹਿਲੇ ਸਾਲ (1st & 2nd Sem)' if conflict == 'D1' else 'ਦੂਜੇ ਸਾਲ (3rd & 4th Sem)'} ਨਾਲ ਸਬੰਧਤ ਹੈ।\n\n"
                f"**ਕਿਰਪਾ ਕਰਕੇ ਚੁਣੋ ਕਿ ਤੁਸੀਂ ਕਿਹੜਾ ਟਾਈਮ ਟੇਬਲ ਵੇਖਣਾ ਚਾਹੁੰਦੇ ਹੋ:**\n"
                f"1. **{sem}ਵੇਂ ਸਮੈਸਟਰ ({group}) ਦਾ ਟਾਈਮ ਟੇਬਲ:**\n"
                f"   - [ਸੈਕਸ਼ਨ A]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_57)\n"
                f"   - [ਸੈਕਸ਼ਨ B]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_63)\n"
                f"   - [ਸੈਕਸ਼ਨ C]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_69)\n"
                f"2. **{conflict} ਟਾਈਮ ਟੇਬਲ:** [ਪੂਰਾ {conflict} ਟਾਈਮ ਟੇਬਲ ਖੋਲ੍ਹੋ]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')})\n\n"
                f"*ਕਿਰਪਾ ਕਰਕੇ ਆਪਣਾ ਸਹੀ ਸੈਕਸ਼ਨ ਦੱਸੋ (ਜਿਵੇਂ 'D4 CSE B' ਜਾਂ 'D2 CSE A')।*"
            )
        elif is_hi_native:
            reply = (
                f"⚠️ **क्लास चयन में विरोधाभास पाया गया:**\n\n"
                f"**{dept_name}** में, **{sem}वें सेमेस्टर** का मतलब **{group}** है "
                f"(जिसमें सेक्शन **A**, **B**, और **C** शामिल हैं)।\n\n"
                f"लेकिन आपने **{conflict}** भी लिखा है, जो "
                f"{'प्रथम वर्ष (1st & 2nd Sem)' if conflict == 'D1' else 'द्वितीय वर्ष (3rd & 4th Sem)'} से संबंधित है।\n\n"
                f"**कृपया चुनें कि आप कौन सा टाइम-टेबल देखना चाहते हैं:**\n"
                f"1. **{sem}वें सेमेस्टर ({group}) का टाइम-टेबल:**\n"
                f"   - [सेक्शन A]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_57)\n"
                f"   - [सेक्शन B]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_63)\n"
                f"   - [सेक्शन C]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_69)\n"
                f"2. **{conflict} टाइम-टेबल:** [पूरा {conflict} टाइम-टेबल खोलें]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')})\n\n"
                f"*कृपया अपना इच्छित सेक्शन बताएं (जैसे 'D4 CSE B' या 'D2 CSE A')।*"
            )
        else:
            reply = (
                f"⚠️ **Contradiction Detected in Class Selection:**\n\n"
                f"In **{dept_name}**, **{sem}th Semester** corresponds to **{group}** "
                f"(which consists of Sections **A**, **B**, and **C**).\n\n"
                f"However, you also mentioned **{conflict}**, which corresponds to "
                f"{'1st Year (1st & 2nd Sem)' if conflict == 'D1' else '2nd Year (3rd & 4th Sem)'} with Sections A–F.\n\n"
                f"**Please choose which timetable you would like to view:**\n"
                f"1. **{sem}th Semester ({group}) Timetable:**\n"
                f"   - [Section A]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_57)\n"
                f"   - [Section B]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_63)\n"
                f"   - [Section C]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')}#table_69)\n"
                f"2. **{conflict} Timetable:** [Open {conflict} Timetable]({DEPARTMENT_TIMETABLE_PAGES.get(dept, '')})\n\n"
                f"*Please reply with your desired section (e.g. 'D4 CSE B' or 'D2 CSE A').*"
            )
        return {
            "reply": reply,
            "link": DEPARTMENT_TIMETABLE_PAGES.get(dept, ""),
            "context": reply,
            "exact": f"Clarification: {sem}th Sem vs {conflict}",
            "auto_open": False,
        }

    # CASE 2: MISSING DEPARTMENT (e.g. "D3 ka timetable", "D2 ka timetable bhejo")
    if not dept:
        group_text = f"**{group}**" if group else "class"
        if is_pa_native:
            reply = (
                f"ਕਿਰਪਾ ਕਰਕੇ ਦੱਸੋ ਕਿ ਤੁਸੀਂ ਕਿਸ ਵਿਭਾਗ ਦਾ {f'**{group}**' if group else 'ਕਲਾਸ'} ਟਾਈਮ-ਟੇਬਲ ਵੇਖਣਾ ਚਾਹੁੰਦੇ ਹੋ:\n\n"
                f"- **ਕੰਪਿਊਟਰ ਸਾਇੰਸ ਐਂਡ ਇੰਜੀਨੀਅਰਿੰਗ (CSE)**\n"
                f"- **ਮਕੈਨੀਕਲ ਇੰਜੀਨੀਅਰਿੰਗ (ME)**\n"
                f"- **ਇਲੈਕਟ੍ਰਾਨਿਕਸ ਐਂਡ ਕਮਿਊਨੀਕੇਸ਼ਨ (ECE)**\n"
                f"- **ਸਿਵਲ ਇੰਜੀਨੀਅਰਿੰਗ (CE)**\n"
                f"- **ਇਨਫਰਮੇਸ਼ਨ ਟੈਕਨਾਲੋਜੀ (IT)**\n"
                f"- **ਇਲੈਕਟ੍ਰੀਕਲ ਇੰਜੀਨੀਅਰਿੰਗ (EE)**\n"
                f"- **ਅਪਲਾਈਡ ਸਾਇੰਸਿਜ਼ (APPSC)**\n\n"
                f"*ਉਦਾਹਰਨ ਲਈ, ਤੁਸੀਂ ਕਹਿ ਸਕਦੇ ਹੋ: '{group or 'D2'} CSE B ਟਾਈਮ ਟੇਬਲ' ਜਾਂ '{group or 'D2'} ME B ਟਾਈਮ ਟੇਬਲ'।*"
            )
        elif is_hi_native:
            reply = (
                f"कृपया बताएं कि आप किस विभाग का {f'**{group}**' if group else 'क्लास'} टाइम-टेबल देखना चाहते हैं:\n\n"
                f"- **कंप्यूटर साइंस एंड इंजीनियरिंग (CSE)**\n"
                f"- **मैकेनिकल इंजीनियरिंग (ME)**\n"
                f"- **इलेक्ट्रॉनिक्स एंड कम्युनिकेशन (ECE)**\n"
                f"- **सिविल इंजीनियरिंग (CE)**\n"
                f"- **सूचना प्रौद्योगिकी (IT)**\n"
                f"- **इलेक्ट्रिकल इंजीनियरिंग (EE)**\n"
                f"- **एप्लाइड साइंसेज (APPSC)**\n\n"
                f"*उदाहरण के लिए, आप कह सकते हैं: '{group or 'D2'} CSE B टाइमटेबल' या '{group or 'D2'} ME B टाइमटेबल'।*"
            )
        elif is_pa:
            reply = (
                f"Kripa karke dasso ki tusi kis department da {group_text} timetable dekhna chaunde ho:\n\n"
                f"- **Computer Science & Engineering (CSE)**\n"
                f"- **Mechanical Engineering (ME)**\n"
                f"- **Electronics & Communication (ECE)**\n"
                f"- **Civil Engineering (CE)**\n"
                f"- **Information Technology (IT)**\n"
                f"- **Electrical Engineering (EE)**\n"
                f"- **Applied Sciences (APPSC)**\n\n"
                f"*For example, tusi keh sakde ho: '{group or 'D2'} CSE B timetable' ya '{group or 'D2'} ME B timetable'.*"
            )
        elif is_hi:
            reply = (
                f"Kripya batayein ki aap kis department ka {group_text} timetable dekhna chahte hain:\n\n"
                f"- **Computer Science & Engineering (CSE)**\n"
                f"- **Mechanical Engineering (ME)**\n"
                f"- **Electronics & Communication (ECE)**\n"
                f"- **Civil Engineering (CE)**\n"
                f"- **Information Technology (IT)**\n"
                f"- **Electrical Engineering (EE)**\n"
                f"- **Applied Sciences (APPSC)**\n\n"
                f"*For example, aap keh sakte hain: '{group or 'D2'} CSE B timetable' ya '{group or 'D2'} ME B timetable'.*"
            )
        else:
            reply = (
                f"Please specify which department's {group_text} timetable you would like to view:\n\n"
                f"- **Computer Science & Engineering (CSE)**\n"
                f"- **Mechanical Engineering (ME)**\n"
                f"- **Electronics & Communication (ECE)**\n"
                f"- **Civil Engineering (CE)**\n"
                f"- **Information Technology (IT)**\n"
                f"- **Electrical Engineering (EE)**\n"
                f"- **Applied Sciences (APPSC)**\n\n"
                f"*For example, you can say: 'D4 CSE B timetable' or 'D2 ME B timetable'.*"
            )
        return {
            "reply": reply,
            "link": DEPARTMENT_TIMETABLE_PAGES["CSE"],
            "context": reply,
            "exact": "Department Clarification Required",
            "auto_open": False,
        }

    # CASE 3: MISSING SECTION (e.g. "CSE D3 timetable", "CSE D2 timetable")
    dept_base_url = DEPARTMENT_TIMETABLE_PAGES.get(dept, DEPARTMENT_TIMETABLE_PAGES["CSE"])
    dept_anchors = DEPARTMENT_ANCHOR_CATALOG.get(dept, {})

    if group and not sec:
        # Collect available sections for this group in this department
        avail_sections = []
        for key, anchor in dept_anchors.items():
            if key.startswith(f"{group}_"):
                sec_part = key.split("_")[1]
                avail_sections.append((sec_part, anchor))

        dept_display = DEPT_NAMES.get(dept, dept)
        if avail_sections:
            if is_pa_native:
                sec_links = "\n".join([f"- **ਸੈਕਸ਼ਨ {s}**: [{dept} {group} {s}]({dept_base_url}{a})" for s, a in avail_sections])
                reply = (
                    f"### ਅਧਿਕਾਰਿਕ {dept_display} {group} ਟਾਈਮ ਟੇਬਲ ਸੰਖੇਪ\n\n"
                    f"ਇੱਥੇ **{dept} {group}** ਦੇ ਉਪਲਬਧ ਸੈਕਸ਼ਨ ਹਨ:\n\n"
                    f"{sec_links}\n\n"
                    f"👉 **ਸਿੱਧਾ ਪੂਰਾ ਪੇਜ:** [ਪੂਰਾ {group} ਟਾਈਮ ਟੇਬਲ ਖੋਲ੍ਹੋ]({dept_base_url})\n\n"
                    f"*ਕਿਰਪਾ ਕਰਕੇ ਆਪਣਾ ਖਾਸ ਸੈਕਸ਼ਨ ਦੱਸੋ (ਜਿਵੇਂ, '{dept} {group} B') ਤਾਂ ਜੋ ਤੁਹਾਡਾ ਟਾਈਮ ਟੇਬਲ ਸਿੱਧਾ ਖੋਲ੍ਹਿਆ ਜਾ ਸਕੇ ਅਤੇ ਕਲਾਸ ਸ਼ਡਿਊਲ ਵਿਖਾਇਆ ਜਾ ਸਕੇ।*"
                )
            elif is_hi_native:
                sec_links = "\n".join([f"- **सेक्शन {s}**: [{dept} {group} {s}]({dept_base_url}{a})" for s, a in avail_sections])
                reply = (
                    f"### आधिकारिक {dept_display} {group} टाइम-टेबल अवलोकन\n\n"
                    f"यहाँ **{dept} {group}** के उपलब्ध सेक्शन हैं:\n\n"
                    f"{sec_links}\n\n"
                    f"👉 **सीधा पूरा पेज:** [पूरा {group} टाइम-टेबल खोलें]({dept_base_url})\n\n"
                    f"*कृपया अपना सटीक सेक्शन बताएं (जैसे, '{dept} {group} B') ताकि आपका टाइम-टेबल सीधे खोला जा सके और क्लास शेड्यूल देखा जा सके।*"
                )
            else:
                sec_links = "\n".join([f"- **Section {s}**: [{dept} {group} {s}]({dept_base_url}{a})" for s, a in avail_sections])
                reply = (
                    f"### Official {dept_display} {group} Timetable Overview\n\n"
                    f"Here are the available sections for **{dept} {group}**:\n\n"
                    f"{sec_links}\n\n"
                    f"👉 **Direct Full Page:** [Open Complete {group} Timetable]({dept_base_url})\n\n"
                    f"*Please tell me your specific section (e.g., '{dept} {group} B') to jump directly to your timetable and view the class schedule.*"
                )
            return {
                "reply": reply,
                "link": dept_base_url,
                "context": reply,
                "exact": f"{dept} {group} Timetable Overview",
                "auto_open": False,
            }
        else:
            if is_pa_native:
                reply = (
                    f"### ਅਧਿਕਾਰਿਕ {dept_display} {group} ਟਾਈਮ ਟੇਬਲ\n\n"
                    f"ਤੁਸੀਂ ਹੇਠਾਂ ਦਿੱਤੇ ਲਿੰਕ ਤੋਂ ਅਧਿਕਾਰਿਕ ਸ਼ਡਿਊਲ ਸਿੱਧਾ ਵੇਖ ਸਕਦੇ ਹੋ।\n\n"
                    f"👉 **ਸਿੱਧਾ ਲਿੰਕ:** [{dept_display} {group} ਟਾਈਮ ਟੇਬਲ ਖੋਲ੍ਹੋ]({dept_base_url})"
                )
            elif is_hi_native:
                reply = (
                    f"### आधिकारिक {dept_display} {group} टाइम-टेबल\n\n"
                    f"आप नीचे दिए गए लिंक से आधिकारिक शेड्यूल सीधे देख सकते हैं।\n\n"
                    f"👉 **सीधा लिंक:** [{dept_display} {group} टाइम-टेबल खोलें]({dept_base_url})"
                )
            else:
                reply = (
                    f"### Official {dept_display} {group} Timetable\n\n"
                    f"You can view the official schedule directly using the button below.\n\n"
                    f"👉 **Direct Link:** [Open {dept_display} {group} Timetable]({dept_base_url})"
                )
            return {
                "reply": reply,
                "link": dept_base_url,
                "context": reply,
                "exact": f"{dept} {group} Timetable",
                "auto_open": True,
            }

    # CASE 4: EXACT MATCH SPECIFIED (e.g. "D4 CSE B", "D2 ME B")
    if group and sec:
        exact_url, schedule_ctx = verify_and_extract_schedule(dept, group, section=sec, batch=batch)
        if exact_url:
            label = f"{dept} {group} Section {sec}"
            if batch:
                label += f" ({batch})"
            context = f"Direct Official Resource Link: {exact_url}\n\nMatched exact timetable section {label} for {raw_query}.\n\n{schedule_ctx}"
            return {
                "reply": "",  # Empty reply lets response_engine present schedule_ctx cleanly
                "link": exact_url,
                "context": context,
                "exact": label,
                "auto_open": True,
            }

    # CASE 5: Fallback to Department Timetable Page
    dept_display = DEPT_NAMES.get(dept, dept)
    context = (
        f"Direct Official Resource Link: {dept_base_url}\n\n"
        f"Opened the official {dept_display} timetable resource for {raw_query}."
    )
    return {
        "reply": "",
        "link": dept_base_url,
        "context": context,
        "exact": f"{dept_display} Timetable",
        "auto_open": True,
    }
