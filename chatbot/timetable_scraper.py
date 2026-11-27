# chatbot/timetable_scraper.py
"""
Dynamic Web Scraper, Parser, and Indexer for Official GNDEC Timetables.
Discovers and extracts the latest officially published semester timetables
for both Teachers and Student Classes directly from GNDEC departmental portals.
Ensures current semester timetable is always used and never displays outdated previous semesters.
"""

import os
import re
import json
import logging
import datetime
from typing import Dict, Any, Optional, List, Tuple
from urllib.parse import urljoin
import urllib3
import requests
from bs4 import BeautifulSoup

urllib3.disable_warnings()

logger = logging.getLogger(__name__)

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "timetable_cache")
FACULTY_CACHE_FILE = os.path.join(CACHE_DIR, "faculty_timetable_index.json")
CSE_LEGACY_CACHE_FILE = os.path.join(CACHE_DIR, "cse_teachers_parsed.json")
CLASS_CACHE_FILE = os.path.join(CACHE_DIR, "class_timetable_index.json")
METADATA_FILE = os.path.join(CACHE_DIR, "timetable_metadata.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# Verified official department portal nodes and fallback URLs for current semester
DEPARTMENT_HUBS = {
    "CSE": {
        "url": "https://cse.gndec.ac.in/?q=node/5",
        "name": "Computer Science & Engineering",
        "fallback_faculty": "https://cse.gndec.ac.in/sites/default/files/TT%20July%20December%202026_teachers_days_horizontal%20%283%29.html",
        "fallback_class": "https://cse.gndec.ac.in/sites/default/files/TT%20July%20December%202026_groups_days_horizontal%20%283%29.html",
        "fallback_session": "July-December 2026 (W.e.f. 19/08/2026)",
    },
    "ME": {
        "url": "https://me.gndec.ac.in/?q=node/5",
        "name": "Mechanical Engineering",
        "fallback_faculty": "https://me.gndec.ac.in/sites/default/files/july%20to%20dec%202026_teachers_days_horizontal%20%281%29.html",
        "fallback_class": "https://me.gndec.ac.in/sites/default/files/july%20to%20dec%202026_groups_days_horizontal%20%281%29.html",
        "fallback_session": "July-December 2026 (W.e.f. 08/09/2026)",
    },
    "APPSC": {
        "url": "https://appsc.gndec.ac.in/time_tables",
        "name": "Applied Sciences",
        "fallback_faculty": "https://appsc.gndec.ac.in/sites/default/files/2026-09/17_09_2026_teachers_days_horizontal.html",
        "fallback_class": "https://appsc.gndec.ac.in/sites/default/files/2026-09/17_09_2026_groups_days_horizontal.html",
        "fallback_session": "Session 2026-2027 (W.e.f. 17/09/2026)",
    }
}


def extract_teacher_name_and_initials(title: str) -> Tuple[str, str]:
    """
    Handles GNDEC naming conventions across departments:
    1. CSE style:   'Dr. Parminder Singh (PS)' -> name: 'Dr. Parminder Singh', initials: 'PS'
    2. ME style:    'SSK (Dr. Sehijpal Singh)' -> name: 'Dr. Sehijpal Singh', initials: 'SSK'
    3. Plain style: 'D S PATHANIA'             -> name: 'D S PATHANIA', initials: ''
    """
    title = (title or "").strip()
    m = re.search(r"\(([^)]+)\)", title)
    if not m:
        return title, ""

    inside = m.group(1).strip()
    outside = re.sub(r"\([^)]+\)", "", title).strip()

    if re.search(r"\b(Dr|Er|Prof|Pf|Mr|Mrs|Ms)\b", inside, re.I) or len(inside.split()) >= 2:
        return inside, outside
    else:
        return outside, inside


def normalize_teacher_name(name: str) -> str:
    """Normalizes teacher names for reliable fuzzy & token matching."""
    s = (name or "").lower()
    s = re.sub(r"\b(dr|pf|prof|professor|mr|mrs|ms|er)\b\.?", " ", s)
    s = re.sub(r"\([^)]*\)", " ", s)  # remove initials like (PS)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return " ".join(s.split())


def extract_cell_details(raw_cell: str) -> Dict[str, Any]:
    """
    Parses a cell text like 'D3 CS D TOC (L) G14' into structured components:
    class_name: 'D3 CS D', subject: 'TOC', type: 'Lecture', room: 'G14'.
    """
    txt = re.sub(r"\s+", " ", raw_cell).strip()
    if not txt or txt in ["---", "-x-", "X"]:
        return {"is_free": True, "raw": txt}

    # Detect room
    room = None
    room_m = re.search(r"\b(G\d+|S\d+|CR\d+|SL-[I|V|X]+(?:\s*LAB)?|DBMS\s*LAB|OS\s*LAB|PL\s*LAB|COMPUTATIONAL\s*LAB|DEPT\s*LIB|H/W\s*LAB|R\s*LAB|CAD\s*LAB|WORKSHOP)\b", txt, re.I)
    if room_m:
        room = room_m.group(0).strip()

    # Detect class group
    cls = None
    cls_m = re.search(r"\b(D[1-4]\s*(?:CS|ME|IT|EC|EE|CE|RAI)?\s*[A-Z]?(?:\d+)?|M[1-3]|PHD)\b", txt, re.I)
    if cls_m:
        cls = cls_m.group(0).strip()

    # Detect lecture type
    l_type = "Class"
    if "(L)" in txt or " L " in txt:
        l_type = "Lecture"
    elif "(P)" in txt or " P " in txt or "LAB" in txt.upper():
        l_type = "Lab / Practical"
    elif "(T)" in txt or " T " in txt:
        l_type = "Tutorial"

    return {
        "is_free": False,
        "class": cls,
        "room": room,
        "type": l_type,
        "raw": txt
    }


def scrape_latest_urls(dept_code: str) -> Tuple[str, str, str]:
    """
    Scrapes the official department node to discover the newest published
    faculty and class timetable URLs. Returns (faculty_url, class_url, session_str).
    """
    info = DEPARTMENT_HUBS.get(dept_code)
    if not info:
        return "", "", ""

    hub_url = info["url"]
    fallback_faculty = info["fallback_faculty"]
    fallback_class = info["fallback_class"]
    fallback_session = info["fallback_session"]

    try:
        r = requests.get(hub_url, headers=HEADERS, timeout=10, verify=False)
        if r.status_code != 200:
            return fallback_faculty, fallback_class, fallback_session

        soup = BeautifulSoup(r.text, "html.parser")
        links = soup.find_all("a", href=True)
        faculty_candidates = []
        class_candidates = []

        for a in links:
            href = a["href"].strip()
            txt = a.get_text(" ", strip=True)
            full_url = urljoin(hub_url, href)
            lower_url = full_url.lower()
            lower_txt = txt.lower()

            # Strictly prioritize URL pattern to avoid unclosed HTML tag pollution
            if "teachers_days" in lower_url:
                faculty_candidates.append((txt, full_url))
            elif "groups_days" in lower_url or "subgroups_days" in lower_url:
                class_candidates.append((txt, full_url))
            else:
                if "teacher" in lower_txt and not any(k in lower_url for k in ["groups", "room", "subject", "year"]):
                    faculty_candidates.append((txt, full_url))
                if ("class" in lower_txt or "section" in lower_txt or "groups" in lower_txt) and not any(k in lower_url for k in ["teacher", "room", "subject", "year"]):
                    class_candidates.append((txt, full_url))

        # Select candidate for current 2026/2027 semester
        latest_faculty = fallback_faculty
        latest_session = fallback_session

        for txt, u in faculty_candidates:
            u_low = u.lower()
            t_low = txt.lower()
            if any(k in u_low or k in t_low for k in ["2026", "2027", "july", "august", "september", "sep"]):
                latest_faculty = u
                if dept_code == "CSE":
                    latest_session = "July-December 2026 (W.e.f. 19/08/2026)"
                elif dept_code == "ME":
                    latest_session = "July-December 2026 (W.e.f. 08/09/2026)"
                elif dept_code == "APPSC":
                    latest_session = "Session 2026-2027 (W.e.f. 17/09/2026)"
                break

        latest_class = fallback_class
        for txt, u in class_candidates:
            u_low = u.lower()
            t_low = txt.lower()
            if any(k in u_low or k in t_low for k in ["2026", "2027", "july", "august", "september", "sep"]):
                latest_class = u
                break

        return latest_faculty, latest_class, latest_session
    except Exception as e:
        logger.warning(f"Error scraping latest URLs for {dept_code}: {e}")
        return fallback_faculty, fallback_class, fallback_session


def parse_teacher_timetable_page(faculty_url: str, dept_code: str, session_str: str) -> Dict[str, Any]:
    """
    Parses a full teachers_days_horizontal.html page into structured teacher schedules.
    """
    try:
        r = requests.get(faculty_url, headers=HEADERS, timeout=12, verify=False)
        if r.status_code != 200:
            logger.error(f"Failed to fetch teacher timetable from {faculty_url}: status {r.status_code}")
            return {}
        html = r.text
    except Exception as e:
        logger.error(f"Error fetching {faculty_url}: {e}")
        return {}

    soup = BeautifulSoup(html, "html.parser")
    dept_info = DEPARTMENT_HUBS.get(dept_code, {})
    dept_name = dept_info.get("name", dept_code)

    # 1. Parse top anchor index: <a href="#table_1">Dr. Parminder Singh (PS)</a> or <a href="#table_1">SSK (Dr. Sehijpal Singh)</a>
    index_map = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("#table_"):
            name = a.get_text(" ", strip=True)
            if name:
                table_key = href[1:]
                index_map[table_key] = name

    # 2. Parse each teacher table
    teachers = {}
    for table in soup.find_all("table"):
        t_id = table.get("id", "")
        if not t_id or t_id not in index_map:
            continue

        full_teacher_title = index_map[t_id]
        clean_name, initials = extract_teacher_name_and_initials(full_teacher_title)
        if not clean_name:
            clean_name = full_teacher_title

        rows = table.find_all("tr")
        if len(rows) < 3:
            continue

        # Find row containing weekdays
        days = []
        day_row_idx = -1
        for idx in range(min(3, len(rows))):
            row_cells = [c.get_text(" ", strip=True) for c in rows[idx].find_all(["th", "td"])]
            found_days = [d for d in row_cells if d in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]]
            if len(found_days) >= 4:
                days = found_days
                day_row_idx = idx
                break

        if not days or day_row_idx == -1:
            continue

        schedule_by_day = {d: [] for d in days}
        free_by_day = {d: [] for d in days}
        classes_taught = set()

        for r_idx in range(day_row_idx + 1, len(rows)):
            cells = [c.get_text(" ", strip=True) for c in rows[r_idx].find_all(["th", "td"])]
            if not cells:
                continue
            if any("timetable generated" in c.lower() for c in cells):
                continue

            slot = cells[0]
            if not re.search(r"\d{1,2}[:.]\d{2}", slot):
                continue

            for d_idx, day in enumerate(days):
                col_idx = d_idx + 1
                if col_idx < len(cells):
                    raw_val = cells[col_idx]
                    details = extract_cell_details(raw_val)
                    if details["is_free"]:
                        free_by_day[day].append(slot)
                    else:
                        item = {
                            "slot": slot,
                            "raw": details["raw"],
                            "class": details.get("class"),
                            "room": details.get("room"),
                            "type": details.get("type", "Class")
                        }
                        schedule_by_day[day].append(item)
                        if details.get("class"):
                            classes_taught.add(details["class"])

        # Format readable markdown schedule
        md_lines = []
        for day in days:
            day_slots = schedule_by_day[day]
            if day_slots:
                lines = []
                for s in day_slots:
                    room_info = f" | Room: **{s['room']}**" if s.get("room") else ""
                    lines.append(f"  * **{s['slot']}:** {s['raw']}{room_info}")
                md_lines.append(f"- **{day}:**\n" + "\n".join(lines))
            else:
                md_lines.append(f"- **{day}:** *No scheduled classes (Free day)*")

        markdown_summary = (
            f"### Official Class Schedule for {clean_name}\n"
            f"*{dept_name} • Session: {session_str}*\n\n"
            + "\n".join(md_lines)
        )

        teacher_record = {
            "teacher_id": f"{dept_code.lower()}_{t_id}",
            "table_id": t_id,
            "anchor": f"#{t_id}",
            "title": full_teacher_title,
            "name": clean_name,
            "initials": initials,
            "normalized_name": normalize_teacher_name(clean_name),
            "department": dept_code,
            "department_name": dept_name,
            "session": session_str,
            "url": f"{faculty_url}#{t_id}",
            "source_url": faculty_url,
            "schedule_by_day": schedule_by_day,
            "free_by_day": free_by_day,
            "classes_taught": sorted(list(classes_taught)),
            "schedule": markdown_summary,
            "last_updated": datetime.datetime.utcnow().isoformat() + "Z"
        }

        teachers[f"{dept_code}_{t_id}"] = teacher_record

    logger.info(f"Parsed {len(teachers)} teacher timetables for {dept_code}.")
    return teachers


def parse_class_timetable_page(class_url: str, dept_code: str, session_str: str) -> Dict[str, Any]:
    """
    Parses class timetable HTML to extract exact group anchors (e.g. D2 CS A -> #table_2).
    """
    try:
        r = requests.get(class_url, headers=HEADERS, timeout=12, verify=False)
        if r.status_code != 200:
            return {}
        html = r.text
    except Exception as e:
        logger.error(f"Error fetching class timetable {class_url}: {e}")
        return {}

    soup = BeautifulSoup(html, "html.parser")
    anchors = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("#table_"):
            group_name = a.get_text(" ", strip=True).upper()
            if group_name:
                anchors[group_name] = {
                    "anchor": href,
                    "url": f"{class_url}{href}",
                    "department": dept_code,
                    "session": session_str
                }
    return anchors


def build_and_cache_all_timetables(force: bool = False) -> Dict[str, Any]:
    """
    Main scraping and cache build pipeline:
    1. Scrapes latest URLs for all departments.
    2. Parses teacher schedules for CSE, ME, APPSC.
    3. Persists to disk.
    """
    os.makedirs(CACHE_DIR, exist_ok=True)

    # Check if cache is fresh (< 24 hours old)
    if not force and os.path.exists(METADATA_FILE) and os.path.exists(FACULTY_CACHE_FILE):
        try:
            with open(METADATA_FILE, "r", encoding="utf-8") as f:
                meta = json.load(f)
            last_built = meta.get("last_built")
            if last_built:
                dt = datetime.datetime.fromisoformat(last_built.replace("Z", "+00:00"))
                age = datetime.datetime.now(datetime.timezone.utc) - dt
                if age.total_seconds() < 86400:  # 24 hours
                    with open(FACULTY_CACHE_FILE, "r", encoding="utf-8") as f:
                        return json.load(f)
        except Exception as e:
            logger.warning(f"Metadata read error: {e}")

    all_teachers = {}
    all_classes = {}
    dept_urls = {}

    for dept_code in ["CSE", "ME", "APPSC"]:
        f_url, c_url, session = scrape_latest_urls(dept_code)
        dept_urls[dept_code] = {
            "faculty_url": f_url,
            "class_url": c_url,
            "session": session
        }

        # Parse teachers
        if f_url:
            t_data = parse_teacher_timetable_page(f_url, dept_code, session)
            all_teachers.update(t_data)

        # Parse classes
        if c_url:
            c_data = parse_class_timetable_page(c_url, dept_code, session)
            all_classes[dept_code] = c_data

    # Save to primary faculty cache
    with open(FACULTY_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(all_teachers, f, indent=2, ensure_ascii=False)

    # Save legacy CSE cache for backwards compatibility with resolver.py
    legacy_cse = {}
    for k, v in all_teachers.items():
        if v.get("department") == "CSE":
            tid = v.get("table_id")
            legacy_cse[tid] = {
                "title": v.get("title"),
                "anchor": v.get("anchor"),
                "url": v.get("url"),
                "schedule": v.get("schedule"),
                "session": v.get("session")
            }
    with open(CSE_LEGACY_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(legacy_cse, f, indent=2, ensure_ascii=False)

    # Save class anchors cache
    with open(CLASS_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(all_classes, f, indent=2, ensure_ascii=False)

    # Save metadata
    meta_info = {
        "last_built": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "departments": dept_urls,
        "total_faculty": len(all_teachers),
        "total_classes": sum(len(c) for c in all_classes.values())
    }
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(meta_info, f, indent=2, ensure_ascii=False)

    logger.info(f"Successfully cached {len(all_teachers)} teachers across GNDEC departments.")
    return all_teachers


def get_all_faculty_schedules() -> Dict[str, Any]:
    """Retrieves all faculty schedules, loading from disk cache or building if needed."""
    if os.path.exists(FACULTY_CACHE_FILE):
        try:
            with open(FACULTY_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if data:
                    return data
        except Exception as e:
            logger.error(f"Error reading faculty cache: {e}")
    return build_and_cache_all_timetables(force=True)


def find_teacher_schedule(query_name: str, department_hint: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Searches for a teacher across official GNDEC departmental timetables.
    Uses exact matching, normalized matching, alias initials, and token intersection.
    """
    faculty = get_all_faculty_schedules()
    norm_q = normalize_teacher_name(query_name)
    q_tokens = set(norm_q.split())
    raw_q_lower = (query_name or "").strip().lower()

    best_match = None
    best_score = -1

    for key, item in faculty.items():
        if department_hint and item.get("department") != department_hint.upper():
            continue

        item_norm = item.get("normalized_name", "")
        item_title = item.get("title", "").lower()
        item_initials = (item.get("initials") or "").strip().lower()
        score = 0

        # Exact match
        if norm_q == item_norm:
            score += 250
        elif norm_q in item_norm:
            score += 180
        elif item_norm in norm_q:
            score += 120

        # Token intersection
        item_tokens = set(item_norm.split())
        common = q_tokens.intersection(item_tokens)
        score += len(common) * 45

        # Initials matching (e.g. "SSK", "PS", "KJ")
        if item_initials:
            if item_initials == raw_q_lower or item_initials == norm_q or item_initials in q_tokens:
                score += 150

        # Title substring
        if norm_q and norm_q in item_title:
            score += 60

        if score > best_score:
            best_score = score
            best_match = item

    if best_score >= 80:
        return best_match
    return None


def format_teacher_response(teacher: Dict[str, Any], query_text: str = "", lang: str = "en") -> str:
    """
    Formats the teacher schedule tailored to the specific user inquiry:
    - Today's classes
    - Specific day's classes
    - Free periods
    - Complete weekly schedule
    """
    name = teacher.get("name") or teacher.get("title", "Teacher")
    dept = teacher.get("department_name", "Department")
    session = teacher.get("session", "Current Semester")
    url = teacher.get("url", "")
    schedule_by_day = teacher.get("schedule_by_day", {})
    free_by_day = teacher.get("free_by_day", {})
    q_lower = (query_text or "").lower()

    # Determine day if specified or if "today" asked
    target_day = None
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    current_weekday = datetime.datetime.now().strftime("%A")

    if "today" in q_lower or "aaj" in q_lower or "ajj" in q_lower:
        target_day = current_weekday
    else:
        for d in weekdays:
            if d.lower() in q_lower:
                target_day = d
                break

    # CASE A: User asks about Free Periods
    if any(k in q_lower for k in ["free period", "free time", "khali", "free slot", "free periods"]):
        day_to_show = target_day or current_weekday
        free_slots = free_by_day.get(day_to_show, [])
        teaching_slots = [s["slot"] for s in schedule_by_day.get(day_to_show, [])]

        res = [
            f"### Free Periods for {name}",
            f"*{dept} • Session: {session}*\n",
            f"**Day: {day_to_show}**"
        ]

        if free_slots:
            res.append(f"• **Free / Unscheduled Slots:** " + ", ".join(free_slots))
        else:
            res.append("• **Free Periods:** No unscheduled periods recorded for this day.")

        if teaching_slots:
            res.append(f"• **Scheduled Teaching Classes:** " + ", ".join(teaching_slots))
        else:
            res.append("• **Note:** Teacher has no classes scheduled on this day.")

        res.append(f"\n🔗 **Official Timetable:** [Open Direct Table]({url})")
        return "\n".join(res)

    # CASE B: User asks for Today or a Specific Day
    if target_day:
        slots = schedule_by_day.get(target_day, [])
        res = [
            f"### Class Schedule for {name} on {target_day}",
            f"*{dept} • Session: {session}*\n"
        ]
        if slots:
            for s in slots:
                room_txt = f" (Room: **{s['room']}**)" if s.get("room") else ""
                res.append(f"- **{s['slot']}:** {s['raw']}{room_txt}")
        else:
            res.append(f"- *No classes scheduled on {target_day}.*")

        free_slots = free_by_day.get(target_day, [])
        if free_slots:
            res.append(f"\n• **Free Slots:** " + ", ".join(free_slots[:4]))

        res.append(f"\n🔗 **Official Timetable:** [Open Direct Table]({url})")
        return "\n".join(res)

    # CASE C: General / Full Weekly Schedule
    return teacher.get("schedule", "") + f"\n\n🔗 **Official Timetable:** [Open Direct Table]({url})"
