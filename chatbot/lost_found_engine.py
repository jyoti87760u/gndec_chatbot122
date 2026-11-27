"""
GNDEC Lost & Found Backend Engine
Provides secure encapsulation, automatic lost-found matching,
admin verification, and student in-portal notifications.
"""

import json
import os
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
REPORTS_FILE = DATA_DIR / "lost_found_reports.json"
NOTIFICATIONS_FILE = DATA_DIR / "student_notifications.json"
SETTINGS_FILE = DATA_DIR / "lost_found_settings.json"

DEFAULT_SETTINGS = {
    "default_collection_location": "CSE Department Office",
    "default_collection_instructions": "Please collect it from CSE Department Office. Bring your original College ID card and proof of ownership for verification.",
}

VALID_STATUSES = [
    "Reported",
    "Matching",
    "Match Verified",
    "Ready for Collection",
    "Collected/Resolved",
    "Rejected/Invalid",
]

CATEGORIES = [
    "Wallets & Cards",
    "Electronics",
    "Documents & IDs",
    "Keys",
    "Bags & Backpacks",
    "Clothing",
    "Books & Stationery",
    "Accessories & Watches",
    "Water Bottles",
    "Other",
]

STOP_WORDS = {
    "a", "an", "the", "in", "on", "at", "by", "for", "with", "about",
    "against", "between", "into", "through", "during", "before", "after",
    "above", "below", "to", "from", "up", "down", "of", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "when",
    "where", "why", "how", "all", "any", "both", "each", "few", "more",
    "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "s", "t", "can", "will", "just",
    "don", "should", "now", "lost", "found", "my", "i", "me", "near", "please"
}


def _read_json(path: Path, default):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f".tmp_{secrets.token_hex(4)}")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(path)


def get_settings() -> dict:
    settings = _read_json(SETTINGS_FILE, DEFAULT_SETTINGS)
    return {**DEFAULT_SETTINGS, **settings}


def update_settings(updates: dict) -> dict:
    settings = get_settings()
    settings.update(updates)
    _write_json(SETTINGS_FILE, settings)
    return settings


def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", str(text or "").lower())
    return {t for t in tokens if t not in STOP_WORDS and len(t) > 1}


def _generate_report_id(report_type: str) -> str:
    prefix = "LST" if report_type.lower() == "lost" else "FND"
    year = datetime.now().year
    random_num = secrets.randbelow(9000) + 1000
    return f"{prefix}-{year}-{random_num}"


# ==============================================================================
# AUTOMATIC MATCHING ALGORITHM
# ==============================================================================

def calculate_match_score(lost_report: dict, found_report: dict) -> int:
    """
    Computes a match affinity score (0 to 100) between a Lost and a Found report.
    """
    score = 0

    # 1. Category Match (30 pts)
    cat_lost = str(lost_report.get("category") or "").strip().lower()
    cat_found = str(found_report.get("category") or "").strip().lower()
    if cat_lost and cat_found and cat_lost == cat_found:
        score += 30
    elif cat_lost in cat_found or cat_found in cat_lost:
        score += 20

    # 2. Item Name Overlap (35 pts)
    name_tokens_lost = _tokenize(lost_report.get("item_name", ""))
    name_tokens_found = _tokenize(found_report.get("item_name", ""))
    name_common = name_tokens_lost.intersection(name_tokens_found)
    if name_common:
        # Strong keyword match in title
        score += min(35, len(name_common) * 18)

    # 3. Location Overlap (20 pts)
    loc_lost = _tokenize(lost_report.get("location", ""))
    loc_found = _tokenize(found_report.get("location", ""))
    loc_common = loc_lost.intersection(loc_found)
    if loc_common:
        score += min(20, len(loc_common) * 12)

    # 4. Description & Identifying Details Overlap (15 pts)
    desc_lost = _tokenize((lost_report.get("description", "") + " " + lost_report.get("identifying_details", "")))
    desc_found = _tokenize((found_report.get("description", "") + " " + found_report.get("identifying_details", "")))
    desc_common = desc_lost.intersection(desc_found)
    if desc_common:
        score += min(15, len(desc_common) * 5)

    # 5. Date Proximity (10 pts)
    date_lost_str = lost_report.get("date_occurred", "")
    date_found_str = found_report.get("date_occurred", "")
    if date_lost_str and date_found_str:
        try:
            d_lost = datetime.fromisoformat(date_lost_str).date()
            d_found = datetime.fromisoformat(date_found_str).date()
            days_diff = abs((d_found - d_lost).days)
            if days_diff <= 3:
                score += 10
            elif days_diff <= 7:
                score += 5
        except Exception:
            pass

    return min(100, score)


def auto_match_report(target_report: dict, all_reports: list[dict]) -> tuple[dict | None, int]:
    """
    Finds the highest-scoring candidate of the opposite type that is not yet resolved.
    """
    target_type = target_report.get("type", "").lower()
    opposite_type = "found" if target_type == "lost" else "lost"
    best_candidate = None
    best_score = 0

    for candidate in all_reports:
        if candidate.get("id") == target_report.get("id"):
            continue
        if candidate.get("type", "").lower() != opposite_type:
            continue
        if candidate.get("status") != "Reported":
            continue

        lost = target_report if target_type == "lost" else candidate
        found = candidate if target_type == "lost" else target_report
        score = calculate_match_score(lost, found)

        if score >= 40 and score > best_score:
            best_score = score
            best_candidate = candidate

    return best_candidate, best_score


# ==============================================================================
# REPORT SUBMISSION & MANAGEMENT
# ==============================================================================

def create_report(
    report_type: str,
    item_name: str,
    category: str,
    description: str,
    location: str,
    date_occurred: str,
    identifying_details: str = "",
    image_url: str = "",
    student_email: str = "",
    student_name: str = "",
) -> dict:
    """
    Creates a new Lost or Found report, runs automatic matching,
    and returns the created report object.
    """
    clean_type = "lost" if str(report_type).lower() == "lost" else "found"
    settings = get_settings()
    now_iso = datetime.now(timezone.utc).isoformat()

    rid = _generate_report_id(clean_type)
    new_report = {
        "id": rid,
        "report_id": rid,
        "type": clean_type,
        "item_name": str(item_name or "").strip(),
        "title": str(item_name or "").strip(),
        "category": str(category or "Other").strip(),
        "description": str(description or "").strip(),
        "location": str(location or "").strip(),
        "date_occurred": str(date_occurred or datetime.now().strftime("%Y-%m-%d")).strip(),
        "identifying_details": str(identifying_details or "").strip(),
        "image_url": str(image_url or "").strip(),
        "student_email": str(student_email or "").strip().lower(),
        "student_name": str(student_name or "").strip(),
        "status": "Reported",
        "matched_report_id": None,
        "match_score": 0,
        "collection_location": settings.get("default_collection_location"),
        "collection_instructions": settings.get("default_collection_instructions"),
        "admin_notes": "",
        "created_at": now_iso,
        "updated_at": now_iso,
    }

    reports = _read_json(REPORTS_FILE, [])

    # Run automatic matching against existing reports
    candidate, match_score = auto_match_report(new_report, reports)
    if candidate:
        new_report["status"] = "Matching"
        new_report["matched_report_id"] = candidate["id"]
        new_report["match_score"] = match_score

        # Also update candidate to Matching if it was just Reported
        for r in reports:
            if r["id"] == candidate["id"] and r.get("status") == "Reported":
                r["status"] = "Matching"
                r["matched_report_id"] = new_report["id"]
                r["match_score"] = match_score
                r["updated_at"] = now_iso

        # Notify the students with role-appropriate messages
        if clean_type == "found":
            new_msg = f"Our system detected a potential owner for your found item '{new_report['item_name']}'. The Lost & Found administrator will verify the details shortly. If you haven't already deposited it, please hand it over to the CSE Department Office."
            new_instr = "Please hand over the found item to CSE Department Office once verified."
            cand_msg = f"A newly submitted report may correspond to your lost item '{candidate['item_name']}'. The administrator will verify before arranging collection from the CSE Department Office."
            cand_instr = "Collect it from CSE Department Office with your College ID card once verified."
        else:
            new_msg = f"Our system detected a potential match for your lost item '{new_report['item_name']}'. The Lost & Found administrator will verify the details shortly. Once verified, you can collect it from the CSE Department Office."
            new_instr = "Collect it from CSE Department Office with your College ID card once verified."
            cand_msg = f"A newly submitted report may match the item you found: '{candidate['item_name']}'. The administrator will verify before arranging handover. Please deposit it at the CSE Department Office if not already done."
            cand_instr = "Please hand over the found item to CSE Department Office once verified."

        create_notification(
            student_email=new_report["student_email"],
            title="Potential Match Detected",
            message=new_msg,
            report_id=new_report["id"],
            collection_location="CSE Department Office",
            collection_instructions=new_instr,
        )
        if candidate.get("student_email"):
            create_notification(
                student_email=candidate["student_email"],
                title="Potential Match Detected",
                message=cand_msg,
                report_id=candidate["id"],
                collection_location="CSE Department Office",
                collection_instructions=cand_instr,
            )

    reports.insert(0, new_report)
    _write_json(REPORTS_FILE, reports)
    return new_report


def get_student_reports(student_email: str) -> list[dict]:
    """
    Returns only the reports created by the specified student.
    Encapsulates private student data: does NOT leak other students' info.
    """
    clean_email = str(student_email or "").strip().lower()
    if not clean_email:
        return []

    reports = _read_json(REPORTS_FILE, [])
    student_reports = []

    for r in reports:
        if r.get("student_email", "").lower() == clean_email:
            # Create a safe copy for the student
            safe_copy = dict(r)
            safe_copy["report_id"] = safe_copy.get("report_id") or safe_copy.get("id")
            safe_copy["id"] = safe_copy["report_id"]
            safe_copy["title"] = safe_copy.get("title") or safe_copy.get("item_name")
            safe_copy["item_name"] = safe_copy["title"]
            # Remove internal fields or other student details if any
            if safe_copy.get("matched_report_id"):
                # Student knows a match exists, but cannot see other student's personal contact
                safe_copy["has_match"] = True
            else:
                safe_copy["has_match"] = False
            student_reports.append(safe_copy)

    return student_reports


def get_student_report_by_id(report_id: str, student_email: str) -> dict | None:
    """
    Strict ownership check: Returns the report ONLY if owned by student_email.
    """
    clean_email = str(student_email or "").strip().lower()
    reports = _read_json(REPORTS_FILE, [])
    for r in reports:
        if (r.get("id") == report_id or r.get("report_id") == report_id) and r.get("student_email", "").lower() == clean_email:
            safe_copy = dict(r)
            safe_copy["report_id"] = safe_copy.get("report_id") or safe_copy.get("id")
            safe_copy["id"] = safe_copy["report_id"]
            safe_copy["title"] = safe_copy.get("title") or safe_copy.get("item_name")
            safe_copy["item_name"] = safe_copy["title"]
            return safe_copy
    return None


def get_all_reports_admin(filter_type: str = None, filter_status: str = None, search: str = None) -> dict:
    """
    Admin-only retrieval: returns all reports, match pairings, and dashboard statistics.
    """
    reports = _read_json(REPORTS_FILE, [])
    filtered = list(reports)

    if filter_type and filter_type.lower() in ["lost", "found"]:
        filtered = [r for r in filtered if r.get("type", "").lower() == filter_type.lower()]

    if filter_status and filter_status in VALID_STATUSES:
        filtered = [r for r in filtered if r.get("status") == filter_status]

    if search:
        search_lower = search.strip().lower()
        filtered = [
            r for r in filtered
            if search_lower in r.get("item_name", "").lower()
            or search_lower in r.get("location", "").lower()
            or search_lower in r.get("id", "").lower()
            or search_lower in r.get("student_name", "").lower()
            or search_lower in r.get("category", "").lower()
        ]

    # Compute statistics
    total = len(reports)
    total_lost = sum(1 for r in reports if r.get("type") == "lost")
    total_found = sum(1 for r in reports if r.get("type") == "found")
    matching = sum(1 for r in reports if r.get("status") == "Matching")
    verified = sum(1 for r in reports if r.get("status") in ["Match Verified", "Ready for Collection"])
    resolved = sum(1 for r in reports if r.get("status") == "Collected/Resolved")

    # Map matched reports for easy side-by-side inspection
    reports_by_id = {r.get("report_id") or r.get("id"): r for r in reports}
    enriched = []
    for r in filtered:
        item = dict(r)
        item["report_id"] = item.get("report_id") or item.get("id")
        item["id"] = item["report_id"]
        item["title"] = item.get("title") or item.get("item_name")
        item["item_name"] = item["title"]
        matched_id = item.get("matched_report_id")
        if matched_id and matched_id in reports_by_id:
            m = reports_by_id[matched_id]
            item["matched_report_summary"] = {
                "id": m.get("report_id") or m.get("id"),
                "report_id": m.get("report_id") or m.get("id"),
                "type": m["type"],
                "item_name": m.get("title") or m.get("item_name"),
                "title": m.get("title") or m.get("item_name"),
                "category": m["category"],
                "location": m["location"],
                "date_occurred": m["date_occurred"],
                "status": m["status"],
                "student_name": m["student_name"],
                "student_email": m["student_email"],
            }
        enriched.append(item)

    return {
        "reports": enriched,
        "stats": {
            "total": total,
            "lost": total_lost,
            "found": total_found,
            "matching": matching,
            "verified": verified,
            "resolved": resolved,
        },
        "settings": get_settings(),
    }


def update_report_status_admin(
    report_id: str,
    new_status: str,
    collection_location: str = None,
    collection_instructions: str = None,
    admin_notes: str = None,
) -> tuple[bool, str, dict | None]:
    """
    Updates the status and collection parameters of a report.
    Notifies the student automatically when appropriate.
    """
    if new_status not in VALID_STATUSES:
        return False, f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}", None

    reports = _read_json(REPORTS_FILE, [])
    target = None

    for r in reports:
        if r.get("id") == report_id or r.get("report_id") == report_id:
            target = r
            break

    if not target:
        return False, "Report not found.", None

    now_iso = datetime.now(timezone.utc).isoformat()
    old_status = target.get("status")
    target["status"] = new_status
    target["updated_at"] = now_iso

    if collection_location is not None:
        target["collection_location"] = str(collection_location).strip()
    if collection_instructions is not None:
        target["collection_instructions"] = str(collection_instructions).strip()
    if admin_notes is not None:
        target["admin_notes"] = str(admin_notes).strip()

    _write_json(REPORTS_FILE, reports)

    # Trigger student notifications based on status update
    if new_status == "Match Verified" and old_status != "Match Verified":
        create_notification(
            student_email=target["student_email"],
            title="Match Confirmed by Administration",
            message=f"Good news! The college administration has verified a match for your {target['type']} item '{target['item_name']}'. It is currently being processed for collection.",
            report_id=target["id"],
            collection_location=target.get("collection_location"),
            collection_instructions=target.get("collection_instructions"),
        )
    elif new_status == "Ready for Collection":
        loc = target.get("collection_location") or "CSE Department Office"
        instr = target.get("collection_instructions") or "Please collect it from the CSE Department Office with your student ID card."
        create_notification(
            student_email=target["student_email"],
            title="Item Ready for Collection!",
            message=f"Your {target['type']} item '{target['item_name']}' is now ready for collection at {loc}. {instr}",
            report_id=target["id"],
            collection_location=loc,
            collection_instructions=instr,
        )
    elif new_status == "Collected/Resolved":
        create_notification(
            student_email=target["student_email"],
            title="Report Resolved",
            message=f"Your report for '{target['item_name']}' has been marked as Collected and Resolved. Thank you for using the GNDEC Lost & Found portal!",
            report_id=target["id"],
        )

    return True, f"Report {report_id} status updated to '{new_status}'.", target


def verify_match_admin(
    report_id: str,
    action: str,  # "approve" | "reject"
    collection_location: str = None,
    collection_instructions: str = None,
) -> tuple[bool, str]:
    """
    Approves or rejects a detected match between two reports.
    """
    reports = _read_json(REPORTS_FILE, [])
    r1 = next((r for r in reports if r.get("id") == report_id or r.get("report_id") == report_id), None)
    if not r1:
        return False, "Report not found."

    matched_id = r1.get("matched_report_id")
    if not matched_id:
        return False, "This report has no linked match to verify."

    r2 = next((r for r in reports if r.get("id") == matched_id or r.get("report_id") == matched_id), None)
    now_iso = datetime.now(timezone.utc).isoformat()
    settings = get_settings()

    loc = collection_location or r1.get("collection_location") or settings.get("default_collection_location") or "CSE Department Office"
    instr = collection_instructions or r1.get("collection_instructions") or settings.get("default_collection_instructions") or "Please collect it from CSE Department Office. Bring your original GNDEC Student ID card."

    if action.lower() == "approve":
        lost_rep = r1 if r1.get("type") == "lost" else r2
        found_rep = r2 if r1.get("type") == "lost" else r1

        if lost_rep:
            lost_rep["status"] = "Match Verified"
            lost_rep["collection_location"] = loc
            lost_rep["collection_instructions"] = instr
            lost_rep["updated_at"] = now_iso

        if found_rep:
            found_rep["status"] = "Match Verified"
            found_rep["collection_location"] = loc
            found_rep["collection_instructions"] = f"Thank you for reporting this found item! The rightful owner has been identified and verified. Custody location: {loc}."
            found_rep["updated_at"] = now_iso

        _write_json(REPORTS_FILE, reports)

        # Notify the student who lost the item
        lost_rep = r1 if r1["type"] == "lost" else r2
        found_rep = r2 if r1["type"] == "lost" else r1

        if lost_rep and lost_rep.get("student_email"):
            create_notification(
                student_email=lost_rep["student_email"],
                title="Match Verified by Administration!",
                message=f"Good news! The college administration has verified a match for your lost item '{lost_rep['item_name']}'. Collection instructions: {loc}. {instr}",
                report_id=lost_rep.get("report_id") or lost_rep.get("id"),
                collection_location=loc,
                collection_instructions=instr,
            )
        if found_rep and found_rep.get("student_email"):
            create_notification(
                student_email=found_rep["student_email"],
                title="Found Item Verified",
                message=f"Thank you for turning in '{found_rep['item_name']}'. The match has been verified and the owner notified.",
                report_id=found_rep.get("report_id") or found_rep.get("id"),
                collection_location=loc,
            )

        return True, "Match approved! Both reports updated to 'Match Verified' and students notified."

    elif action.lower() == "reject":
        r1["status"] = "Reported"
        r1["matched_report_id"] = None
        r1["match_score"] = 0
        r1["updated_at"] = now_iso

        if r2 and r2.get("matched_report_id") == r1["id"]:
            r2["status"] = "Reported"
            r2["matched_report_id"] = None
            r2["match_score"] = 0
            r2["updated_at"] = now_iso

        _write_json(REPORTS_FILE, reports)
        return True, "Match rejected. Both reports unlinked and restored to 'Reported'."

    return False, "Invalid action. Choose 'approve' or 'reject'."


# ==============================================================================
# IN-PORTAL STUDENT NOTIFICATIONS
# ==============================================================================

def create_notification(
    student_email: str,
    title: str,
    message: str,
    report_id: str = None,
    collection_location: str = None,
    collection_instructions: str = None,
) -> dict:
    clean_email = str(student_email or "").strip().lower()
    if not clean_email:
        return {}

    notifications = _read_json(NOTIFICATIONS_FILE, [])
    nid = f"NOTIF-{secrets.token_hex(4).upper()}"
    notif = {
        "id": nid,
        "notification_id": nid,
        "student_email": clean_email,
        "title": str(title or "Lost & Found Notification").strip(),
        "message": str(message or "").strip(),
        "report_id": report_id,
        "collection_location": collection_location,
        "collection_instructions": collection_instructions,
        "is_read": False,
        "read": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    notifications.insert(0, notif)
    _write_json(NOTIFICATIONS_FILE, notifications)
    return notif


def get_student_notifications(student_email: str) -> list[dict]:
    clean_email = str(student_email or "").strip().lower()
    if not clean_email:
        return []
    notifications = _read_json(NOTIFICATIONS_FILE, [])
    results = []
    for n in notifications:
        if n.get("student_email", "").lower() == clean_email:
            item = dict(n)
            nid = item.get("notification_id") or item.get("id")
            item["notification_id"] = nid
            item["id"] = nid
            item["read"] = item.get("read", item.get("is_read", False))
            item["is_read"] = item["read"]
            results.append(item)
    return results


def mark_notification_read(notification_id: str, student_email: str) -> bool:
    clean_email = str(student_email or "").strip().lower()
    notifications = _read_json(NOTIFICATIONS_FILE, [])
    found = False
    for n in notifications:
        if (n.get("id") == notification_id or n.get("notification_id") == notification_id) and n.get("student_email", "").lower() == clean_email:
            n["is_read"] = True
            n["read"] = True
            found = True
            break
    if found:
        _write_json(NOTIFICATIONS_FILE, notifications)
    return found
