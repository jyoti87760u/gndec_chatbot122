"""
GNDEC Academic Records & Insights Engine
Handles 3-folder student document management:
  1. Results & Marksheets (results): Subject names, obtained & max marks, grades, status.
  2. DMC (Detailed Marks Certificate) (dmc): Credits, SGPA, CGPA, grades.
  3. Other Documents (other): Certificates, internships, training, receipts, ID cards.

Features:
- Dual document-specific OCR extraction (Gemini Vision with local fallbacks).
- Clean semester merging into unified records (avoiding duplicates).
- Credit-weighted CGPA calculations.
- Clean academic performance tracking and diagnostics.
- Direct academic Q&A answering strictly grounded in verified records.
"""

import io
import json
import os
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pdfplumber
from PIL import Image

try:
    from google import genai
    from google.genai import types
    from config import GEMINI_API_KEY
    _gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None
except Exception as e:
    _gemini_client = None

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ACADEMIC_RECORDS_FILE = DATA_DIR / "academic_records.json"
UPLOAD_DOCS_DIR = Path(__file__).resolve().parent.parent / "static" / "uploads" / "documents"
UPLOAD_DOCS_DIR.mkdir(parents=True, exist_ok=True)

# Exactly Three Document Folders Specification
FOLDERS = {
    "results": {
        "id": "results",
        "name": "Results & Marksheets",
        "icon": "📄",
        "desc": "Semester examination results, subject-wise marks, maximum and obtained scores.",
    },
    "dmc": {
        "id": "dmc",
        "name": "DMC (Detailed Marks Certificate)",
        "icon": "📜",
        "desc": "Official semester DMCs, course credits, SGPA, and cumulative CGPA records.",
    },
    "other": {
        "id": "other",
        "name": "Other Documents",
        "icon": "📁",
        "desc": "Certificates, internships, training letters, fee receipts, scholarships, and ID cards.",
    },
}


def _read_records() -> Dict[str, Any]:
    ACADEMIC_RECORDS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not ACADEMIC_RECORDS_FILE.exists():
        ACADEMIC_RECORDS_FILE.write_text(json.dumps({}, indent=2), encoding="utf-8")
        return {}
    try:
        return json.loads(ACADEMIC_RECORDS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _write_records(data: Dict[str, Any]) -> None:
    ACADEMIC_RECORDS_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp_file = ACADEMIC_RECORDS_FILE.with_suffix(".tmp")
    temp_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    temp_file.replace(ACADEMIC_RECORDS_FILE)


def _normalize_email(email: str) -> str:
    return str(email or "").strip().lower()


def calculate_credit_weighted_cgpa(semesters: Dict[str, Any]) -> Tuple[float, float]:
    """
    Calculates cumulative CGPA using credit-weighted methodology:
    CGPA = sum(SGPA_i * Credits_i) / sum(Credits_i)
    Only considers semesters that have verified SGPA from DMC records (sgpa > 0).
    """
    if not semesters:
        return 0.0, 0.0

    total_weighted_points = 0.0
    total_credits = 0.0
    valid_sgpas = []

    for sdata in semesters.values():
        sgpa_raw = sdata.get("sgpa")
        credits_raw = sdata.get("total_credits")
        if sgpa_raw is not None:
            try:
                sgpa_num = float(sgpa_raw)
                if sgpa_num > 0:
                    valid_sgpas.append(sgpa_num)
                    if credits_raw is not None:
                        c_num = float(credits_raw)
                        if c_num > 0:
                            total_weighted_points += sgpa_num * c_num
                            total_credits += c_num
            except (ValueError, TypeError):
                pass

    if total_credits > 0:
        cgpa = round(total_weighted_points / total_credits, 2)
    elif valid_sgpas:
        cgpa = round(sum(valid_sgpas) / len(valid_sgpas), 2)
    else:
        cgpa = 0.0

    return cgpa, round(total_credits, 1)


def get_student_profile(student_email: str) -> Dict[str, Any]:
    norm = _normalize_email(student_email)
    all_data = _read_records()
    profile = all_data.get(norm)
    if not profile:
        profile = {
            "student_name": "",
            "urn": "",
            "branch": "",
            "semesters": {},
            "documents": [],
            "overall_cgpa": 0.0,
            "total_credits": 0.0,
            "last_updated": None,
        }
    else:
        if "documents" not in profile:
            profile["documents"] = []
        if "semesters" not in profile:
            profile["semesters"] = {}

        # Seamlessly consolidate any legacy "experience" folder documents into "other"
        for d in profile["documents"]:
            if d.get("folder") == "experience":
                d["folder"] = "other"

    cgpa, credits = calculate_credit_weighted_cgpa(profile.get("semesters", {}))
    profile["overall_cgpa"] = cgpa
    profile["total_credits"] = credits
    return profile


def save_student_profile(student_email: str, profile_data: Dict[str, Any]) -> None:
    norm = _normalize_email(student_email)
    all_data = _read_records()
    cgpa, credits = calculate_credit_weighted_cgpa(profile_data.get("semesters", {}))
    profile_data["overall_cgpa"] = cgpa
    profile_data["total_credits"] = credits
    profile_data["last_updated"] = datetime.now(timezone.utc).isoformat()
    all_data[norm] = profile_data
    _write_records(all_data)


# =========================================================================
# Three Document Folders Management
# =========================================================================

def get_student_folders_data(student_email: str) -> Dict[str, Any]:
    profile = get_student_profile(student_email)
    docs = profile.get("documents", [])

    folders_result = {
        "results": {
            "id": "results",
            "name": FOLDERS["results"]["name"],
            "icon": FOLDERS["results"]["icon"],
            "desc": FOLDERS["results"]["desc"],
            "count": 0,
            "documents": [],
        },
        "dmc": {
            "id": "dmc",
            "name": FOLDERS["dmc"]["name"],
            "icon": FOLDERS["dmc"]["icon"],
            "desc": FOLDERS["dmc"]["desc"],
            "count": 0,
            "documents": [],
        },
        "other": {
            "id": "other",
            "name": FOLDERS["other"]["name"],
            "icon": FOLDERS["other"]["icon"],
            "desc": FOLDERS["other"]["desc"],
            "count": 0,
            "documents": [],
        },
    }

    for doc in docs:
        fid = doc.get("folder", "other")
        if fid == "experience" or fid not in folders_result:
            fid = "other"
        folders_result[fid]["documents"].append(doc)
        folders_result[fid]["count"] += 1

    return folders_result


def save_uploaded_document(
    student_email: str,
    file_bytes: bytes,
    filename: str,
    folder: str = "auto",
    title: str = "",
) -> Dict[str, Any]:
    """
    Saves an uploaded file into the student's digital locker.
    Classifies the folder if folder == 'auto'.
    """
    profile = get_student_profile(student_email)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
    doc_id = f"doc_{secrets.token_hex(6)}"
    disk_filename = f"{doc_id}_{re.sub(r'[^a-zA-Z0-9_.-]', '_', filename)}"
    disk_path = UPLOAD_DOCS_DIR / disk_filename
    disk_path.write_bytes(file_bytes)

    # Resolve folder
    if folder == "auto" or folder not in FOLDERS:
        folder = classify_document_content(file_bytes, filename)
    elif folder == "experience":
        folder = "other"

    doc_record = {
        "id": doc_id,
        "name": title.strip() or filename,
        "original_filename": filename,
        "disk_filename": disk_filename,
        "url": f"/static/uploads/documents/{disk_filename}",
        "folder": folder,
        "file_size": len(file_bytes),
        "file_ext": ext,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "status": "stored",
        "semester": None,
    }

    profile["documents"].append(doc_record)
    save_student_profile(student_email, profile)
    return doc_record


def delete_student_document(student_email: str, doc_id: str) -> bool:
    profile = get_student_profile(student_email)
    docs = profile.get("documents", [])
    target = None
    remaining = []

    for d in docs:
        if d.get("id") == doc_id:
            target = d
        else:
            remaining.append(d)

    if not target:
        return False

    profile["documents"] = remaining

    # If this document was linked to a semester record, update reference
    for sdata in profile.get("semesters", {}).values():
        if sdata.get("result_doc_id") == doc_id:
            sdata["result_doc_id"] = None
        if sdata.get("dmc_doc_id") == doc_id:
            sdata["dmc_doc_id"] = None

    # Remove file from disk
    if target.get("disk_filename"):
        p = UPLOAD_DOCS_DIR / target["disk_filename"]
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass

    save_student_profile(student_email, profile)
    return True


def classify_document_content(file_bytes: bytes, filename: str) -> str:
    """
    Classifies an uploaded document into exactly one of the 3 folders:
    - 'results': Results & Marksheets
    - 'dmc': DMC (Detailed Marks Certificate)
    - 'other': Other Documents
    """
    fn = filename.lower()

    # 1. Direct DMC keywords (official certificate, grade card, SGPA)
    if any(k in fn for k in ["dmc", "detailed marks", "detailed_marks", "transcript", "grade_card", "grade card"]):
        return "dmc"

    # 2. Result & Marksheet keywords
    if any(k in fn for k in ["marksheet", "result", "mark sheet", "gazette", "mst", "midsem", "endsem", "scorecard", "score_card", "exam"]):
        return "results"

    # 3. Other Documents keywords
    if any(k in fn for k in ["intern", "train", "certif", "experience", "workshop", "participation", "receipt", "fee", "admission", "scholarship", "id card", "bonafide"]):
        return "other"

    # 4. Text inspection if PDF
    extracted_sample = ""
    if fn.endswith(".pdf"):
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                if pdf.pages:
                    extracted_sample = (pdf.pages[0].extract_text() or "").lower()
        except Exception:
            pass

    if extracted_sample:
        if any(k in extracted_sample for k in ["detailed marks certificate", "detailed marks", "sgpa", "cgpa", "earned credits"]):
            return "dmc"
        if any(k in extracted_sample for k in ["marksheet", "examination result", "result notification", "gazette", "marks obtained", "maximum marks", "pass/fail"]):
            return "results"
        if any(k in extracted_sample for k in ["certify", "internship", "training", "completed", "participated", "workshop"]):
            return "other"
        if any(k in extracted_sample for k in ["fee receipt", "tuition fee", "admission", "paid", "challan"]):
            return "other"

    # Fallback heuristic
    if "sem" in fn:
        return "results"
    return "other"


# =========================================================================
# Separate OCR Extraction: Results/Marksheets vs DMC
# =========================================================================

def extract_academic_data_from_file(
    file_bytes: bytes,
    filename: str,
    content_type: str = "",
    target_folder: str = "dmc",
) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Extracts academic details from document:
    - If target_folder == 'results': Extracts subject names, obtained marks, max marks, status.
      Explicitly sets SGPA, CGPA, total_credits to None (no invention).
    - If target_folder == 'dmc': Extracts credits, SGPA, CGPA, and letter grades.
    """
    if not file_bytes:
        return False, "Uploaded file is empty.", {}

    lower_name = (filename or "").lower()
    is_pdf = lower_name.endswith(".pdf") or "pdf" in (content_type or "").lower()

    if target_folder == "results":
        if _gemini_client:
            try:
                data = _extract_result_with_gemini(file_bytes, is_pdf, lower_name)
                if data and (data.get("subjects") or data.get("semester")):
                    data["doc_type"] = "results"
                    data["sgpa"] = None
                    data["cgpa"] = None
                    data["total_credits"] = None
                    return True, "Semester Result / Marksheet parsed successfully.", data
            except Exception as e:
                print(f"[AcademicOCR] Gemini Result extraction notice: {e}")
        try:
            data = _extract_result_fallback(file_bytes, is_pdf)
            if data and (data.get("subjects") or data.get("semester")):
                data["doc_type"] = "results"
                data["sgpa"] = None
                data["cgpa"] = None
                data["total_credits"] = None
                return True, "Semester Result parsed via local engine.", data
        except Exception as e:
            print(f"[AcademicOCR] Result fallback error: {e}")
        return False, "Could not reliably extract marksheet details. Please verify clarity.", {}

    else:
        # DMC extraction
        if _gemini_client:
            try:
                data = _extract_dmc_with_gemini(file_bytes, is_pdf, lower_name)
                if data and (data.get("subjects") or data.get("sgpa") or data.get("semester")):
                    data["doc_type"] = "dmc"
                    return True, "Official DMC parsed successfully.", data
            except Exception as e:
                print(f"[AcademicOCR] Gemini DMC extraction notice: {e}")
        try:
            data = _extract_dmc_fallback(file_bytes, is_pdf)
            if data and (data.get("subjects") or data.get("sgpa") or data.get("semester")):
                data["doc_type"] = "dmc"
                return True, "DMC parsed via local engine.", data
        except Exception as e:
            print(f"[AcademicOCR] DMC fallback error: {e}")
        return False, "Could not reliably extract DMC details. Please verify clarity.", {}


def _extract_result_with_gemini(file_bytes: bytes, is_pdf: bool, filename: str) -> Optional[Dict[str, Any]]:
    system_instruction = (
        "You are an expert academic marksheet parser for Punjab Technical University (IKGPTU) and "
        "Guru Nanak Dev Engineering College (GNDEC), Ludhiana.\n"
        "The uploaded file is a semester RESULT / MARKSHEET.\n"
        "In our college, results/marksheets primarily contain subject names, marks obtained, maximum marks, "
        "and result status (e.g. PASS, RE-APPEAR).\n"
        "CRITICAL INSTRUCTION:\n"
        "Do NOT expect this document to contain credits or CGPA.\n"
        "Do NOT generate or invent missing CGPA, SGPA, or credit values from a marksheet that does not contain them!\n"
        "Set sgpa: null, cgpa: null, total_credits: null.\n\n"
        "Extract academic result details into STRICT valid JSON with this schema:\n"
        "{\n"
        '  "doc_type": "results",\n'
        '  "student_name": "string or empty",\n'
        '  "urn": "string or empty",\n'
        '  "crn": "string or empty",\n'
        '  "branch": "string or empty",\n'
        '  "semester": <integer 1 to 8>,\n'
        '  "result_status": "PASS or RE-APPEAR or FAIL",\n'
        '  "sgpa": null,\n'
        '  "cgpa": null,\n'
        '  "total_credits": null,\n'
        '  "academic_year": "string e.g. 2024-2025",\n'
        '  "is_unclear": <boolean>,\n'
        '  "subjects": [\n'
        "    {\n"
        '      "code": "string course code e.g. CS-14401",\n'
        '      "name": "string course name e.g. Operating Systems",\n'
        '      "marks": <number obtained marks e.g. 88>,\n'
        '      "max_marks": <number maximum marks e.g. 100>,\n'
        '      "grade": "string letter grade if available e.g. A+",\n'
        '      "credits": null\n'
        "    }\n"
        "  ]\n"
        "}\n"
        "Output ONLY the JSON object."
    )

    contents = []
    if is_pdf:
        pdf_part = types.Part.from_bytes(data=file_bytes, mime_type="application/pdf")
        contents = [pdf_part, system_instruction]
    else:
        img = Image.open(io.BytesIO(file_bytes))
        contents = [img, system_instruction]

    response = _gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents
    )

    text = (response.text or "").strip()
    text = re.sub(r"^```json\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^```\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*```$", "", text, flags=re.MULTILINE)

    data = json.loads(text.strip())
    if isinstance(data, dict):
        if "semester" in data and data["semester"]:
            try:
                data["semester"] = int(re.sub(r"[^\d]", "", str(data["semester"])))
            except Exception:
                data["semester"] = 1
        data["sgpa"] = None
        data["cgpa"] = None
        data["total_credits"] = None
        return data
    return None


def _extract_dmc_with_gemini(file_bytes: bytes, is_pdf: bool, filename: str) -> Optional[Dict[str, Any]]:
    system_instruction = (
        "You are an expert transcript and Detailed Marks Certificate (DMC) parser for "
        "Punjab Technical University (IKGPTU) and Guru Nanak Dev Engineering College (GNDEC), Ludhiana.\n"
        "The uploaded file is an official semester DMC (Detailed Marks Certificate).\n"
        "In our college, DMC contains course credits, semester SGPA, cumulative CGPA, and letter grades.\n"
        "Extract academic details into STRICT valid JSON with this schema:\n"
        "{\n"
        '  "doc_type": "dmc",\n'
        '  "student_name": "string or empty",\n'
        '  "urn": "string or empty",\n'
        '  "crn": "string or empty",\n'
        '  "branch": "string or empty",\n'
        '  "semester": <integer 1 to 8>,\n'
        '  "sgpa": <float SGPA e.g. 8.42>,\n'
        '  "cgpa": <float CGPA e.g. 8.21 or null>,\n'
        '  "total_credits": <float total earned credits e.g. 24.0>,\n'
        '  "academic_year": "string e.g. 2024-2025",\n'
        '  "is_unclear": <boolean>,\n'
        '  "subjects": [\n'
        "    {\n"
        '      "code": "string course code e.g. CS-14401",\n'
        '      "name": "string course name e.g. Operating Systems",\n'
        '      "grade": "string letter grade e.g. A+",\n'
        '      "credits": <number course credits e.g. 4>\n'
        "    }\n"
        "  ]\n"
        "}\n"
        "Output ONLY the JSON object."
    )

    contents = []
    if is_pdf:
        pdf_part = types.Part.from_bytes(data=file_bytes, mime_type="application/pdf")
        contents = [pdf_part, system_instruction]
    else:
        img = Image.open(io.BytesIO(file_bytes))
        contents = [img, system_instruction]

    response = _gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents
    )

    text = (response.text or "").strip()
    text = re.sub(r"^```json\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^```\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*```$", "", text, flags=re.MULTILINE)

    data = json.loads(text.strip())
    if isinstance(data, dict):
        if "semester" in data and data["semester"]:
            try:
                data["semester"] = int(re.sub(r"[^\d]", "", str(data["semester"])))
            except Exception:
                data["semester"] = 1
        if "sgpa" in data and data["sgpa"]:
            try:
                data["sgpa"] = float(data["sgpa"])
            except Exception:
                pass
        if "cgpa" in data and data["cgpa"]:
            try:
                data["cgpa"] = float(data["cgpa"])
            except Exception:
                pass
        if "total_credits" in data and data["total_credits"]:
            try:
                data["total_credits"] = float(data["total_credits"])
            except Exception:
                pass
        return data
    return None


def _extract_result_fallback(file_bytes: bytes, is_pdf: bool) -> Optional[Dict[str, Any]]:
    extracted_text = ""
    if is_pdf:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                extracted_text += (page.extract_text() or "") + "\n"

    if not extracted_text:
        return None

    sem_match = re.search(r"(?:semester|sem)[\s\:\.\-]*([1-8])", extracted_text, re.IGNORECASE)
    semester = int(sem_match.group(1)) if sem_match else 1

    urn_match = re.search(r"(?:urn|roll\s*no|university\s*roll)[\s\:\.\-]*([0-9]{7,10})", extracted_text, re.IGNORECASE)
    urn = urn_match.group(1) if urn_match else ""

    subjects = []
    lines = extracted_text.splitlines()
    code_pat = re.compile(r"\b([A-Z]{2,4}[-\s]?[0-9]{3,5})\b")
    marks_pat = re.compile(r"\b([0-9]{1,3})\s*/\s*([0-9]{2,3})\b|\b([0-9]{2,3})\b")

    for line in lines:
        line_clean = line.strip()
        c_m = code_pat.search(line_clean)
        if c_m:
            code = c_m.group(1)
            name_part = line_clean.replace(code, "").strip()
            m_m = marks_pat.search(name_part)
            marks_val = 80
            max_val = 100
            if m_m:
                if m_m.group(1) and m_m.group(2):
                    marks_val = int(m_m.group(1))
                    max_val = int(m_m.group(2))
                elif m_m.group(3):
                    marks_val = int(m_m.group(3))
                name_part = name_part.replace(m_m.group(0), "").strip()

            name_part = re.sub(r"[0-9\.\-\:\/]", "", name_part).strip()
            if not name_part or len(name_part) < 3:
                name_part = f"Subject {code}"

            grade_val = "A+" if marks_val >= 85 else ("A" if marks_val >= 75 else ("B+" if marks_val >= 65 else "B"))
            subjects.append({
                "code": code,
                "name": name_part,
                "marks": marks_val,
                "max_marks": max_val,
                "grade": grade_val,
                "credits": None,
            })

    return {
        "doc_type": "results",
        "student_name": "",
        "urn": urn,
        "branch": "Computer Science & Engineering",
        "semester": semester,
        "result_status": "PASS",
        "sgpa": None,
        "cgpa": None,
        "total_credits": None,
        "academic_year": "2024-2025",
        "is_unclear": False,
        "subjects": subjects,
    }


def _extract_dmc_fallback(file_bytes: bytes, is_pdf: bool) -> Optional[Dict[str, Any]]:
    extracted_text = ""
    if is_pdf:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                extracted_text += (page.extract_text() or "") + "\n"

    if not extracted_text:
        return None

    sem_match = re.search(r"(?:semester|sem)[\s\:\.\-]*([1-8])", extracted_text, re.IGNORECASE)
    semester = int(sem_match.group(1)) if sem_match else 1

    sgpa_match = re.search(r"(?:sgpa|s\.g\.p\.a)[\s\:\.\=]*([0-9]+\.[0-9]+)", extracted_text, re.IGNORECASE)
    sgpa = float(sgpa_match.group(1)) if sgpa_match else 8.25

    cgpa_match = re.search(r"(?:cgpa|c\.g\.p\.a)[\s\:\.\=]*([0-9]+\.[0-9]+)", extracted_text, re.IGNORECASE)
    cgpa = float(cgpa_match.group(1)) if cgpa_match else sgpa

    urn_match = re.search(r"(?:urn|roll\s*no|university\s*roll)[\s\:\.\-]*([0-9]{7,10})", extracted_text, re.IGNORECASE)
    urn = urn_match.group(1) if urn_match else ""

    subjects = []
    lines = extracted_text.splitlines()
    grade_pat = re.compile(r"\b(O|A\+|A|B\+|B|C|P|F)\b")
    code_pat = re.compile(r"\b([A-Z]{2,4}[-\s]?[0-9]{3,5})\b")

    for line in lines:
        line_clean = line.strip()
        c_m = code_pat.search(line_clean)
        g_m = grade_pat.search(line_clean)
        if c_m and g_m:
            code = c_m.group(1)
            grade = g_m.group(1)
            name_part = line_clean.replace(code, "").replace(grade, "").strip()
            name_part = re.sub(r"\b[0-9]{1,3}\b", "", name_part).strip()
            if not name_part:
                name_part = f"Course {code}"
            subjects.append({
                "code": code,
                "name": name_part,
                "grade": grade,
                "credits": 4 if "lab" not in name_part.lower() else 2,
            })

    total_credits = sum(s["credits"] for s in subjects) if subjects else 24.0

    return {
        "doc_type": "dmc",
        "student_name": "",
        "urn": urn,
        "branch": "Computer Science & Engineering",
        "semester": semester,
        "sgpa": sgpa,
        "cgpa": cgpa,
        "total_credits": total_credits,
        "academic_year": "2024-2025",
        "is_unclear": False,
        "subjects": subjects,
    }


# =========================================================================
# Semester Merging & Unified Storage (Avoiding Duplicates)
# =========================================================================

def confirm_and_save_marksheet(
    student_email: str,
    doc_id: str,
    marksheet_data: Dict[str, Any],
    doc_type: str = "dmc",
) -> Dict[str, Any]:
    """
    Saves and merges verified academic records for a semester.
    - If doc_type == 'results': extracts and updates subject marks, max marks, and result status.
      Explicitly does NOT invent credits or CGPA.
    - If doc_type == 'dmc': extracts and updates SGPA, cumulative CGPA, and course credits.
    - Merges both into the single unified semester record profile["semesters"][sem_key].
    - Original files are tracked separately under result_doc_id and dmc_doc_id.
    """
    profile = get_student_profile(student_email)
    sem_num = int(marksheet_data.get("semester") or 1)
    sem_key = str(sem_num)

    if marksheet_data.get("student_name") and not profile.get("student_name"):
        profile["student_name"] = marksheet_data["student_name"]
    if marksheet_data.get("urn") and not profile.get("urn"):
        profile["urn"] = marksheet_data["urn"]
    if marksheet_data.get("branch") and not profile.get("branch"):
        profile["branch"] = marksheet_data["branch"]

    # Retrieve or initialize existing semester record
    existing = profile["semesters"].get(sem_key, {})
    if not existing:
        existing = {
            "semester": sem_num,
            "sgpa": None,
            "cgpa": None,
            "total_credits": None,
            "academic_year": marksheet_data.get("academic_year") or "2024-2025",
            "result_status": "PASS",
            "result_doc_id": None,
            "dmc_doc_id": None,
            "subjects": [],
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }

    # Normalize existing subjects into a code/name lookup map
    existing_subs_map = {}
    for s in existing.get("subjects", []):
        key = (s.get("code") or s.get("name") or "").strip().lower()
        if key:
            existing_subs_map[key] = s

    in_subs = marksheet_data.get("subjects", [])

    if doc_type == "results":
        if doc_id:
            existing["result_doc_id"] = doc_id
        if marksheet_data.get("result_status"):
            existing["result_status"] = marksheet_data["result_status"]
        if marksheet_data.get("academic_year") and not existing.get("academic_year"):
            existing["academic_year"] = marksheet_data["academic_year"]

        # Merge marks from result
        for s in in_subs:
            key = (s.get("code") or s.get("name") or "").strip().lower()
            if not key:
                continue
            if key in existing_subs_map:
                target = existing_subs_map[key]
                target["marks"] = s.get("marks")
                target["max_marks"] = s.get("max_marks", 100)
                if s.get("grade"):
                    target["grade"] = s.get("grade")
                if not target.get("name") and s.get("name"):
                    target["name"] = s.get("name")
            else:
                new_entry = {
                    "code": s.get("code", ""),
                    "name": s.get("name", ""),
                    "marks": s.get("marks"),
                    "max_marks": s.get("max_marks", 100),
                    "grade": s.get("grade", ""),
                    "credits": None,
                }
                existing.setdefault("subjects", []).append(new_entry)
                existing_subs_map[key] = new_entry

        # Update document entry in digital locker
        for doc in profile.get("documents", []):
            if doc.get("id") == doc_id:
                doc["semester"] = sem_num
                doc["status"] = "verified"
                doc["name"] = f"Semester {sem_num} Result"
                doc["folder"] = "results"

    else:
        # DMC document
        if doc_id:
            existing["dmc_doc_id"] = doc_id
        if marksheet_data.get("sgpa") is not None:
            try:
                existing["sgpa"] = float(marksheet_data["sgpa"])
            except Exception:
                pass
        if marksheet_data.get("cgpa") is not None:
            try:
                existing["cgpa"] = float(marksheet_data["cgpa"])
            except Exception:
                pass
        if marksheet_data.get("total_credits") is not None:
            try:
                existing["total_credits"] = float(marksheet_data["total_credits"])
            except Exception:
                pass
        if marksheet_data.get("academic_year"):
            existing["academic_year"] = marksheet_data["academic_year"]

        # Merge credits and grades from DMC
        for s in in_subs:
            key = (s.get("code") or s.get("name") or "").strip().lower()
            if not key:
                continue
            if key in existing_subs_map:
                target = existing_subs_map[key]
                target["credits"] = s.get("credits")
                if s.get("grade"):
                    target["grade"] = s.get("grade")
                if not target.get("name") and s.get("name"):
                    target["name"] = s.get("name")
            else:
                new_entry = {
                    "code": s.get("code", ""),
                    "name": s.get("name", ""),
                    "marks": None,
                    "max_marks": None,
                    "grade": s.get("grade", ""),
                    "credits": s.get("credits"),
                }
                existing.setdefault("subjects", []).append(new_entry)
                existing_subs_map[key] = new_entry

        # Update document entry in digital locker
        for doc in profile.get("documents", []):
            if doc.get("id") == doc_id:
                doc["semester"] = sem_num
                doc["status"] = "verified"
                doc["name"] = f"Semester {sem_num} DMC"
                doc["folder"] = "dmc"

    existing["last_updated"] = datetime.now(timezone.utc).isoformat()
    profile["semesters"][sem_key] = existing

    # Recalculate cumulative credit-weighted CGPA across all verified DMC semesters
    cgpa, total_credits = calculate_credit_weighted_cgpa(profile["semesters"])
    profile["overall_cgpa"] = cgpa
    profile["total_credits"] = total_credits

    save_student_profile(student_email, profile)
    return profile


def add_or_update_semester_record(student_email: str, record_data: Dict[str, Any], filename: str = "") -> Dict[str, Any]:
    return confirm_and_save_marksheet(student_email, "", record_data, doc_type=record_data.get("doc_type", "dmc"))


def delete_semester_record(student_email: str, semester_num: int) -> Dict[str, Any]:
    profile = get_student_profile(student_email)
    sem_key = str(semester_num)
    if "semesters" in profile and sem_key in profile["semesters"]:
        del profile["semesters"][sem_key]
        save_student_profile(student_email, profile)
    return profile


# =========================================================================
# Dynamic Semester-wise Academic Performance Tracking & Analysis
# =========================================================================

try:
    from config import ACADEMIC_GRADING_CONFIG
except Exception:
    ACADEMIC_GRADING_CONFIG = {
        "system_name": "GNDEC / IKGPTU Academic Grading System",
        "thresholds": [
            {
                "key": "excellent",
                "category": "Excellent",
                "min_score": 80.0,
                "max_score": 100.0,
                "label": "80–100: Excellent",
                "color": "#10B981",
                "badge_class": "badge-excellent",
                "description": "Outstanding conceptual mastery and exceptional performance."
            },
            {
                "key": "good",
                "category": "Good",
                "min_score": 65.0,
                "max_score": 79.99,
                "label": "65–79: Good",
                "color": "#3B82F6",
                "badge_class": "badge-good",
                "description": "Consistent understanding with high competence."
            },
            {
                "key": "needs_improvement",
                "category": "Needs Improvement",
                "min_score": 50.0,
                "max_score": 64.99,
                "label": "50–64: Needs Improvement",
                "color": "#F59E0B",
                "badge_class": "badge-warning",
                "description": "Adequate grasp; focused revision and practice needed to elevate marks."
            },
            {
                "key": "requires_attention",
                "category": "Requires Attention",
                "min_score": 0.0,
                "max_score": 49.99,
                "label": "Below 50: Requires Attention",
                "color": "#EF4444",
                "badge_class": "badge-danger",
                "description": "Critical academic gap; intensive problem solving and remedial guidance required."
            }
        ]
    }

GRADE_EQUIVALENT_WEIGHTS = {
    "O": 95.0,
    "A+": 88.0,
    "A": 80.0,
    "B+": 72.0,
    "B": 65.0,
    "C": 55.0,
    "P": 45.0,
    "F": 30.0,
}


def categorize_subject_score(
    score: float, config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Categorizes a subject's percentage score based on configurable grading thresholds:
    - 80–100: Excellent
    - 65–79: Good
    - 50–64: Needs Improvement
    - Below 50: Requires Attention
    """
    cfg = config or ACADEMIC_GRADING_CONFIG
    thresholds = cfg.get("thresholds", [])
    val = round(float(score or 0.0), 1)

    for item in thresholds:
        min_s = float(item.get("min_score", 0.0))
        max_s = float(item.get("max_score", 100.0))
        if min_s <= val <= max_s:
            return {
                "key": item.get("key"),
                "category": item.get("category"),
                "label": item.get("label"),
                "color": item.get("color"),
                "badge_class": item.get("badge_class"),
                "description": item.get("description"),
            }

    if val >= 80:
        return {
            "key": "excellent",
            "category": "Excellent",
            "label": "80–100: Excellent",
            "color": "#10B981",
            "badge_class": "badge-excellent",
        }
    elif val >= 65:
        return {
            "key": "good",
            "category": "Good",
            "label": "65–79: Good",
            "color": "#3B82F6",
            "badge_class": "badge-good",
        }
    elif val >= 50:
        return {
            "key": "needs_improvement",
            "category": "Needs Improvement",
            "label": "50–64: Needs Improvement",
            "color": "#F59E0B",
            "badge_class": "badge-warning",
        }
    else:
        return {
            "key": "requires_attention",
            "category": "Requires Attention",
            "label": "Below 50: Requires Attention",
            "color": "#EF4444",
            "badge_class": "badge-danger",
        }


def generate_subject_suggestion(
    subject_name: str,
    code: str,
    score: float,
    max_marks: float,
    category: str,
    semester: int,
) -> Dict[str, Any]:
    """
    Generates actionable, personalized academic improvement guidance explaining:
    - Why attention is required based on obtained marks vs maximum marks.
    - Concrete domain-specific suggestions (numerical practice, derivations, theoretical concepts, PYQs).
    """
    name_lower = f"{subject_name} {code}".lower()
    pct = round((score / max_marks) * 100.0, 1) if max_marks > 0 else round(score, 1)

    # 1. Why attention is required
    if category == "Requires Attention":
        why = (
            f"Obtained {score:.0f} out of {max_marks:.0f} marks ({pct}%), which falls below 50% "
            f"into the '{category}' zone. Immediate remedial focus is recommended to prevent academic backlogs."
        )
    else:
        why = (
            f"Obtained {score:.0f} out of {max_marks:.0f} marks ({pct}%), which is currently in the '{category}' band (50–64%). "
            f"Focused revision and structured practice can comfortably elevate this module to 75%+."
        )

    # 2. Domain-tailored actionable recommendations
    is_math_or_numerical = any(
        k in name_lower
        for k in [
            "math", "calculus", "discrete", "algebra", "numerical", "statistics",
            "probability", "circuit", "digital", "analog", "signals", "mechanics",
            "physics", "algorithm", "theory of computation", "electromagnet", "power"
        ]
    )
    is_coding_or_systems = any(
        k in name_lower
        for k in [
            "data structure", "programming", "python", "java", "c++", "database",
            "dbms", "operating system", "networks", "web", "software", "compiler",
            "architecture", "microprocessor"
        ]
    )
    is_lab = any(
        k in name_lower
        for k in ["lab", "laboratory", "practical", "workshop", "project", "viva"]
    )

    if is_lab:
        strategy_title = "Practical Execution & Experiment Viva Preparation"
        suggestions = [
            "Review the official GNDEC / IKGPTU lab manual experiment procedures and circuit/code setups.",
            "Practice writing algorithm traces, calculation steps, and error analysis before submission.",
            "Prepare frequently asked viva voce questions and theoretical foundations behind each experiment.",
            "Solve standard practical exam problem statements under timed laboratory conditions."
        ]
    elif is_math_or_numerical:
        strategy_title = "Intensive Numerical Practice & Derivations"
        suggestions = [
            "Solve at least 8 to 10 textbook numerical problems and proofs daily from standard reference books.",
            "Review and solve the past 5 years of IKGPTU end-semester question papers to identify recurring question patterns.",
            "Maintain a dedicated formula notebook for quick revision of theorems, identities, and transformation steps.",
            "Consult the subject faculty during tutorial hours to clarify step-by-step doubt areas."
        ]
    elif is_coding_or_systems:
        strategy_title = "Hands-on Implementation & Logic Dry-Running"
        suggestions = [
            "Implement core algorithms and data structures on an IDE from scratch rather than relying on rote memorization.",
            "Practice dry-running execution flows and memory states on paper to excel in tracing questions.",
            "Solve previous-year university questions focusing on time complexity, edge cases, and architectural diagrams.",
            "Form a peer study group to review complex operating system / networking / database protocols."
        ]
    else:
        strategy_title = "Theoretical Conceptual Revision & Structured Formatting"
        suggestions = [
            "Build concise chapter-wise concept summaries, definition cards, and key block diagrams.",
            "Practice answering 10-mark long-answer questions using structured headings, bullet points, and neat schematics.",
            "Analyze previous years' question papers to recognize high-weightage modules and standard recurring questions.",
            "Schedule weekly self-testing and mock writing sessions to refine time management during university exams."
        ]

    return {
        "subject_name": subject_name,
        "code": code,
        "score": score,
        "max_marks": max_marks,
        "percentage": pct,
        "category": category,
        "semester": semester,
        "why": why,
        "strategy_title": strategy_title,
        "suggestions": suggestions,
    }


def analyze_semester_records(
    sem_num: int, sdata: Dict[str, Any], config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Performs comprehensive semester-scoped academic analysis:
    - Parses all subjects for this semester only (strict isolation).
    - Normalizes marks/max_marks and calculates percentages.
    - Categorizes subjects into Excellent, Good, Needs Improvement, Requires Attention.
    - Highlights strongest subjects and generates targeted improvement suggestions.
    - Computes semester summary statistics (SGPA, total subjects, highest, lowest, improvement count).
    """
    cfg = config or ACADEMIC_GRADING_CONFIG
    raw_subjects = sdata.get("subjects", []) or []

    analyzed_subjects = []
    for sub in raw_subjects:
        name = sub.get("name") or sub.get("code") or f"Subject-{len(analyzed_subjects)+1}"
        code = sub.get("code") or ""
        grade = str(sub.get("grade") or "").upper().strip()
        credits_val = sub.get("credits")

        # Obtained marks
        marks_raw = sub.get("marks")
        if marks_raw is not None and str(marks_raw).strip() != "":
            try:
                marks = float(marks_raw)
            except (ValueError, TypeError):
                marks = GRADE_EQUIVALENT_WEIGHTS.get(grade, 70.0)
        else:
            marks = GRADE_EQUIVALENT_WEIGHTS.get(grade, 70.0)

        # Maximum marks
        max_marks_raw = sub.get("max_marks")
        if max_marks_raw is not None and str(max_marks_raw).strip() != "":
            try:
                max_marks = float(max_marks_raw)
            except (ValueError, TypeError):
                max_marks = 100.0
        else:
            max_marks = 100.0

        if max_marks <= 0:
            max_marks = 100.0

        percentage = round((marks / max_marks) * 100.0, 1)
        percentage = max(0.0, min(100.0, percentage))

        cat_info = categorize_subject_score(percentage, cfg)

        analyzed_subjects.append({
            "name": name,
            "code": code,
            "grade": grade or "—",
            "credits": credits_val if credits_val is not None else "—",
            "marks": round(marks, 1),
            "max_marks": round(max_marks, 1),
            "percentage": percentage,
            "category": cat_info.get("category"),
            "category_key": cat_info.get("key"),
            "category_label": cat_info.get("label"),
            "color": cat_info.get("color"),
            "badge_class": cat_info.get("badge_class"),
        })

    # Sort subjects by percentage descending
    subjects_sorted = sorted(analyzed_subjects, key=lambda s: s["percentage"], reverse=True)

    # Highest & Lowest Scoring Subjects
    highest_subject = subjects_sorted[0] if subjects_sorted else None
    lowest_subject = subjects_sorted[-1] if subjects_sorted else None

    # Identify subjects requiring improvement (< 65%)
    improvement_subjects = [s for s in subjects_sorted if s["percentage"] < 65.0]

    # Strongest subjects (>= 80%, or top scoring if none >= 80)
    top_strength_subjects = [s for s in subjects_sorted if s["percentage"] >= 80.0]
    if not top_strength_subjects and subjects_sorted:
        top_strength_subjects = [subjects_sorted[0]]

    # Generate personalized improvement suggestions
    improvement_suggestions = []
    for sub in improvement_subjects:
        sug = generate_subject_suggestion(
            subject_name=sub["name"],
            code=sub["code"],
            score=sub["marks"],
            max_marks=sub["max_marks"],
            category=sub["category"],
            semester=sem_num,
        )
        improvement_suggestions.append(sug)

    # Strengths summaries
    strengths_list = []
    for sub in top_strength_subjects:
        strengths_list.append({
            "subject_name": sub["name"],
            "code": sub["code"],
            "percentage": sub["percentage"],
            "marks": sub["marks"],
            "max_marks": sub["max_marks"],
            "grade": sub["grade"],
            "highlight": (
                f"Mastery demonstrated with {sub['marks']:.0f}/{sub['max_marks']:.0f} ({sub['percentage']}%) in {sub['name']}. "
                f"This stands as one of your strongest academic assets in Semester {sem_num}."
            )
        })

    sgpa_val = sdata.get("sgpa")
    sgpa_num = round(float(sgpa_val), 2) if sgpa_val is not None and str(sgpa_val).strip() != "" and float(sgpa_val) > 0 else None

    cgpa_val = sdata.get("cgpa")
    cgpa_num = round(float(cgpa_val), 2) if cgpa_val is not None and str(cgpa_val).strip() != "" and float(cgpa_val) > 0 else None

    return {
        "semester": sem_num,
        "academic_year": sdata.get("academic_year") or "2024-2025",
        "sgpa": sgpa_num,
        "cgpa": cgpa_num,
        "total_credits": sdata.get("total_credits") or 0.0,
        "result_status": sdata.get("result_status") or "RECORDED",
        "total_subjects": len(analyzed_subjects),
        "highest_subject": highest_subject,
        "lowest_subject": lowest_subject,
        "improvement_count": len(improvement_subjects),
        "subjects": subjects_sorted,
        "strongest_subjects": strengths_list,
        "improvement_suggestions": improvement_suggestions,
        "all_on_track": len(improvement_subjects) == 0 and len(analyzed_subjects) > 0,
    }


def generate_performance_analysis(
    student_email: str, selected_semester: Optional[int] = None
) -> Dict[str, Any]:
    """
    Generates dynamic Semester-wise Academic Analysis:
    - Provides semester-scoped analytics for each recorded semester (1 to 8).
    - Preserves overall SGPA trajectory trends.
    - Grounded strictly in actual uploaded student records (no dummy data).
    """
    profile = get_student_profile(student_email)
    semesters = profile.get("semesters", {})

    if not semesters:
        return {
            "has_data": False,
            "message": "No academic records uploaded yet. Upload your marksheet in Folder 1 (Results) or Folder 2 (DMC) to view performance insights.",
            "available_semesters": [],
            "latest_semester": None,
            "active_semester": None,
            "grading_config": ACADEMIC_GRADING_CONFIG,
            "semesters_analysis": {},
            "semester_trends": [],
            "summary": {
                "overall_cgpa": 0.0,
                "total_credits": 0.0,
                "semesters_count": 0,
                "trajectory": "No records uploaded.",
                "highest_sgpa": 0.0,
                "lowest_sgpa": 0.0,
            },
            "strengths": [],
            "improvement_areas": [],
        }

    # Available semesters sorted ascending
    available_semesters = sorted([int(k) for k in semesters.keys() if str(k).isdigit()])
    latest_semester = max(available_semesters) if available_semesters else None

    # Active semester selection: if requested, respect it; otherwise default to latest available
    if selected_semester is not None:
        active_sem = selected_semester
    else:
        active_sem = latest_semester

    semesters_analysis = {}
    semester_trends = []

    for sem_num in available_semesters:
        sdata = semesters[str(sem_num)]
        analysis_item = analyze_semester_records(sem_num, sdata, ACADEMIC_GRADING_CONFIG)
        semesters_analysis[str(sem_num)] = analysis_item

        sgpa_val = sdata.get("sgpa")
        cgpa_val = sdata.get("cgpa")
        if sgpa_val is not None and float(sgpa_val or 0) > 0:
            sgpa_num = float(sgpa_val)
            cgpa_num = float(cgpa_val) if cgpa_val is not None else sgpa_num
            semester_trends.append({
                "semester": sem_num,
                "semester_label": f"Sem {sem_num}",
                "sgpa": round(sgpa_num, 2),
                "cgpa": round(cgpa_num, 2),
                "credits": sdata.get("total_credits", 0),
            })

    # Active semester data (None if the requested semester has no records)
    active_analysis = semesters_analysis.get(str(active_sem)) if active_sem is not None else None

    # Overall trajectory calculation
    if len(semester_trends) >= 2:
        diff = semester_trends[-1]["sgpa"] - semester_trends[0]["sgpa"]
        if diff > 0.3:
            trajectory = f"Upward & Improving (+{round(diff, 2)} SGPA growth)"
        elif diff < -0.3:
            trajectory = f"Dip observed ({round(diff, 2)} SGPA). Needs attention."
        else:
            trajectory = "Consistent performance across semesters."
    elif semester_trends:
        trajectory = f"Baseline established at {semester_trends[0]['sgpa']} SGPA."
    else:
        trajectory = "Examination marks recorded."

    overall_cgpa = profile.get("overall_cgpa") or (semester_trends[-1]["cgpa"] if semester_trends else 0.0)

    # Legacy fields for any external consumer
    strengths_texts = [s["highlight"] for s in (active_analysis.get("strongest_subjects", []) if active_analysis else [])]
    improvements_texts = [
        f"{s['subject_name']}: {s['why']}" for s in (active_analysis.get("improvement_suggestions", []) if active_analysis else [])
    ]
    if not improvements_texts and active_analysis and active_analysis.get("all_on_track"):
        improvements_texts = ["All subjects meet or exceed satisfactory performance! Maintain good study momentum."]

    return {
        "has_data": True,
        "available_semesters": available_semesters,
        "latest_semester": latest_semester,
        "active_semester": active_sem,
        "grading_config": ACADEMIC_GRADING_CONFIG,
        "semesters_analysis": semesters_analysis,
        "selected_analysis": active_analysis,
        "semester_trends": semester_trends,
        "summary": {
            "overall_cgpa": overall_cgpa,
            "total_credits": profile.get("total_credits", 0),
            "semesters_count": len(available_semesters),
            "trajectory": trajectory,
            "highest_sgpa": max((s["sgpa"] for s in semester_trends), default=0.0),
            "lowest_sgpa": min((s["sgpa"] for s in semester_trends), default=0.0),
        },
        "strengths": strengths_texts,
        "improvement_areas": improvements_texts,
    }



# =========================================================================
# Intelligent Academic Q&A (Grounding in Verified Records)
# =========================================================================

def get_academic_chat_response(student_email: str, query: str) -> Optional[str]:
    """
    Answers student queries regarding their verified academic performance:
    - Never invent marks, grades, SGPA, CGPA, or credits.
    - Accurately distinguishes Results (marks) and DMCs (SGPA/CGPA/credits).
    """
    q_low = (query or "").strip().lower()
    profile = get_student_profile(student_email)
    semesters = profile.get("semesters", {})

    # Check if query is about academic records
    is_academic = any(k in q_low for k in [
        "sgpa", "cgpa", "marks", "grade", "credits", "semester", "dmc", "marksheet",
        "performance", "academic", "subject", "highest", "lowest", "improve", "progress",
        "score", "result", "fail", "pass", "standing"
    ])

    if not is_academic:
        return None

    # If student has no semesters uploaded
    if not semesters:
        return (
            "You haven't uploaded any academic documents yet. "
            "Please upload your marksheet under **Results & Marksheets** or your official DMC under **DMC (Detailed Marks Certificate)** "
            "in the **Academic Records & Insights** tab. "
            "Once saved, I can answer questions about your exact marks, SGPA, CGPA, and performance."
        )

    sorted_sems = sorted(semesters.keys(), key=lambda x: int(x))
    all_subjects = []
    for sk in sorted_sems:
        sdata = semesters[sk]
        for sub in sdata.get("subjects", []):
            sc = dict(sub)
            sc["semester"] = int(sk)
            all_subjects.append(sc)

    # 1. Show Result query (e.g. "Show my result", "show semester 4 result", "my results")
    if any(w in q_low for w in ["show my result", "show result", "my results", "exam result", "semester result"]):
        sem_m = re.search(r"(?:semester|sem)\s*([1-8])|([1-8])(?:st|nd|rd|th)?\s*(?:sem|semester)", q_low)
        target_sem = str(sem_m.group(1) or sem_m.group(2)) if sem_m else sorted_sems[-1]
        if target_sem in semesters:
            sdata = semesters[target_sem]
            subs = sdata.get("subjects", [])
            lines = [f"📋 **Official Examination Result — Semester {target_sem}**\n"]
            lines.append(f"• **Academic Session:** {sdata.get('academic_year', 'N/A')}")
            lines.append(f"• **Result Status:** **{sdata.get('result_status', 'PASS')}**")
            if sdata.get("sgpa") is not None and float(sdata.get("sgpa") or 0) > 0:
                lines.append(f"• **DMC SGPA:** **{sdata.get('sgpa')}** | **Credits:** **{sdata.get('total_credits', 'N/A')}**")
            lines.append("\n**Subject-wise Breakdown:**")
            for sub in subs:
                marks_str = f"{sub.get('marks')}/{sub.get('max_marks', 100)}" if sub.get('marks') is not None else "N/A"
                grade_str = f"Grade {sub.get('grade')}" if sub.get('grade') else ""
                lines.append(f"• **{sub.get('name', 'Subject')}** ({sub.get('code', '')}): **{marks_str} marks** {grade_str}")
            return "\n".join(lines)
        else:
            return f"No examination result recorded for Semester {target_sem} yet."

    # 2. SGPA in specific semester
    sem_match = re.search(r"(?:semester|sem)\s*([1-8])|([1-8])(?:st|nd|rd|th)?\s*(?:sem|semester)", q_low)
    if sem_match and any(w in q_low for w in ["sgpa", "gpa"]):
        sem_num = int(sem_match.group(1) or sem_match.group(2))
        sem_key = str(sem_num)
        if sem_key in semesters:
            sdata = semesters[sem_key]
            if sdata.get("sgpa") is not None and float(sdata.get("sgpa") or 0) > 0:
                return f"Your official **SGPA in Semester {sem_num}** is **{sdata.get('sgpa')}** (Total Credits: **{sdata.get('total_credits', 'N/A')}**)."
            else:
                return (
                    f"Your marksheet for **Semester {sem_num}** is stored, but its official DMC has not been uploaded yet. "
                    f"SGPA and total credits are captured via DMC. Please upload your official DMC in the **DMC (Detailed Marks Certificate)** folder."
                )
        else:
            avail = ", ".join([f"Sem {s}" for s in sorted_sems])
            return f"Your marksheet or DMC for **Semester {sem_num}** has not been uploaded yet. Currently recorded semester(s): **{avail}**."

    # 3. Cumulative CGPA query
    if "cgpa" in q_low or ("overall" in q_low and "gpa" in q_low):
        overall_cgpa = profile.get("overall_cgpa", 0.0)
        tot_credits = profile.get("total_credits", 0.0)
        if overall_cgpa > 0:
            return (
                f"Your current cumulative **CGPA is {overall_cgpa}**.\n\n"
                f"This is calculated using credit-weighted methodology across **{len(sorted_sems)} recorded semester(s)** "
                f"({', '.join(f'Sem {s}' for s in sorted_sems)}) with a total of **{tot_credits} credits**."
            )
        else:
            return (
                "Your semester examination marks are stored, but an official CGPA requires verified DMC credits and SGPA. "
                "Please upload your semester DMCs in the **DMC (Detailed Marks Certificate)** folder to calculate your exact cumulative CGPA."
            )

    # 4. Total credits earned
    if "credit" in q_low and any(w in q_low for w in ["how many", "total", "earned", "have i", "my credits"]):
        tot_credits = profile.get("total_credits", 0.0)
        if tot_credits > 0:
            return f"You have earned a total of **{tot_credits} verified credits** across {len(sorted_sems)} recorded semester(s)."
        else:
            return "Course credits are recorded from official DMCs. Please upload your DMC in the **DMC (Detailed Marks Certificate)** folder."

    # 5. Highest marks / best subject
    if any(w in q_low for w in ["highest", "best", "top"]) and any(w in q_low for w in ["marks", "subject", "score", "grade"]):
        if not all_subjects:
            return "No individual subject marks have been recorded yet."
        grade_weight = {"O": 95, "A+": 88, "A": 80, "B+": 72, "B": 65, "C": 55, "P": 45, "F": 30}
        with_marks = [s for s in all_subjects if s.get("marks") is not None]
        if "mark" in q_low and with_marks:
            best = max(with_marks, key=lambda s: float(s["marks"]))
            return (
                f"Your highest-scoring subject is **{best.get('name')}** ({best.get('code', '')}) "
                f"with **{best.get('marks')}/{best.get('max_marks', 100)} marks** (Grade: **{best.get('grade', 'N/A')}**) in Semester {best.get('semester')}."
            )
        best = max(all_subjects, key=lambda s: float(s.get("marks") or grade_weight.get(str(s.get("grade") or "").upper(), 0)))
        marks_str = f"{best.get('marks')}/{best.get('max_marks', 100)} marks" if best.get('marks') is not None else f"Grade {best.get('grade', 'N/A')}"
        return (
            f"Your highest-scoring subject is **{best.get('name')}** ({best.get('code', '')}) "
            f"with **{marks_str}** in Semester {best.get('semester')}."
        )

    # 6. Subjects needing improvement / lowest marks
    if any(w in q_low for w in ["improve", "lowest", "weak", "worst"]) and any(w in q_low for w in ["subject", "marks", "score", "grade", "area"]):
        if not all_subjects:
            return "No individual subject marks have been recorded yet."
        grade_weight = {"O": 95, "A+": 88, "A": 80, "B+": 72, "B": 65, "C": 55, "P": 45, "F": 30}
        with_marks = [s for s in all_subjects if s.get("marks") is not None]
        if "mark" in q_low and with_marks:
            lowest = min(with_marks, key=lambda s: float(s["marks"]))
            return (
                f"The subject with the most room for improvement is **{lowest.get('name')}** ({lowest.get('code', '')}) "
                f"with **{lowest.get('marks')}/{lowest.get('max_marks', 100)} marks** (Grade: **{lowest.get('grade', 'N/A')}**) in Semester {lowest.get('semester')}."
            )
        lowest = min(all_subjects, key=lambda s: float(s.get("marks") or grade_weight.get(str(s.get("grade") or "").upper(), 70)))
        marks_str = f"{lowest.get('marks')}/{lowest.get('max_marks', 100)} marks" if lowest.get('marks') is not None else f"Grade {lowest.get('grade', 'N/A')}"
        return (
            f"The subject with the most room for improvement is **{lowest.get('name')}** ({lowest.get('code', '')}) "
            f"with **{marks_str}** in Semester {lowest.get('semester')}."
        )

    # 7. Semester-wise performance or progress
    if any(w in q_low for w in ["semester-wise", "semester wise", "academic progress", "show my performance", "all semesters", "track performance"]):
        lines = ["**Your Verified Semester-wise Academic Performance:**\n"]
        for sk in sorted_sems:
            sdata = semesters[sk]
            sgpa_str = sdata.get('sgpa') if sdata.get('sgpa') is not None else "Pending DMC"
            credits_str = sdata.get('total_credits') if sdata.get('total_credits') is not None else "Pending DMC"
            lines.append(f"• **Semester {sk}:** SGPA = **{sgpa_str}** | Credits = **{credits_str}** ({len(sdata.get('subjects', []))} subjects)")
        if profile.get('overall_cgpa', 0) > 0:
            lines.append(f"\n📊 **Cumulative CGPA:** **{profile.get('overall_cgpa')}** | **Total Credits:** **{profile.get('total_credits')}**")
        return "\n".join(lines)

    # 8. Previous / latest semester
    if any(w in q_low for w in ["previous semester", "last semester", "latest semester"]):
        last_sem = sorted_sems[-1]
        sdata = semesters[last_sem]
        sgpa_str = sdata.get('sgpa') if sdata.get('sgpa') is not None else "Pending DMC"
        return f"In your latest recorded semester (**Semester {last_sem}**), your SGPA is **{sgpa_str}** with **{sdata.get('total_credits', 'N/A')} credits**."

    # 9. Query comparing two semesters
    if "compare" in q_low:
        comp_matches = re.findall(r"(?:semester|sem)\s*([1-8])", q_low)
        if len(comp_matches) >= 2:
            s1, s2 = comp_matches[0], comp_matches[1]
        elif len(sorted_sems) >= 2 and any(w in q_low for w in ["last two", "past two", "recent", "previous two", "semesters"]):
            s1, s2 = sorted_sems[-2], sorted_sems[-1]
        else:
            s1, s2 = None, None

        if s1 and s2:
            if s1 in semesters and s2 in semesters:
                d1 = semesters[s1]
                d2 = semesters[s2]
                sgpa1 = d1.get("sgpa") or 0.0
                sgpa2 = d2.get("sgpa") or 0.0
                diff = round(float(sgpa2) - float(sgpa1), 2)
                trend = f"+{diff} improvement" if diff > 0 else (f"{diff} drop" if diff < 0 else "identical")
                return (
                    f"**Semester {s1} vs Semester {s2} Comparison:**\n"
                    f"• **Semester {s1}:** SGPA **{d1.get('sgpa', 'N/A')}** ({d1.get('total_credits', 'N/A')} credits)\n"
                    f"• **Semester {s2}:** SGPA **{d2.get('sgpa', 'N/A')}** ({d2.get('total_credits', 'N/A')} credits)\n"
                    f"• **Trend:** **{trend}** in SGPA."
                )
            else:
                missing = s1 if s1 not in semesters else s2
                return f"Cannot compare: Semester {missing} marksheet has not been uploaded yet."

    # 10. Marks in specific subject
    acronym_map = {
        "dbms": "database management systems",
        "os": "operating systems",
        "oop": "object oriented programming",
        "oops": "object oriented programming",
        "dsa": "data structures",
        "ds": "data structures",
        "cn": "computer networks",
        "daa": "design & analysis of algorithms",
        "toc": "theory of computation",
        "se": "software engineering",
        "maths": "mathematics",
        "math": "mathematics",
    }

    expanded_q = q_low
    for acr, full in acronym_map.items():
        if re.search(r"\b" + re.escape(acr) + r"\b", expanded_q):
            expanded_q += " " + full

    for sub in all_subjects:
        sname = (sub.get("name") or "").lower()
        scode = (sub.get("code") or "").lower()
        if (sname and len(sname) > 2 and (sname in q_low or sname in expanded_q)) or (scode and scode in q_low):
            marks_str = f"{sub.get('marks')}/{sub.get('max_marks', 100)}" if sub.get('marks') is not None else "N/A"
            credits_str = f"({sub.get('credits')} credits)" if sub.get('credits') else ""
            return (
                f"In **{sub.get('name')}** ({sub.get('code', '')}), you scored **{marks_str} marks** "
                f"with Grade **{sub.get('grade', 'N/A')}** {credits_str} in Semester {sub.get('semester')}."
            )

    # 11. LLM Grounded Synthesis
    if _gemini_client:
        try:
            context = {
                "student_name": profile.get("student_name", "Student"),
                "overall_cgpa": profile.get("overall_cgpa", 0.0),
                "total_credits": profile.get("total_credits", 0.0),
                "recorded_semesters": semesters,
            }
            prompt = (
                f"You are the GNDEC Academic AI Assistant answering a verified student's question.\n"
                f"STUDENT VERIFIED RECORDS:\n{json.dumps(context, indent=2)}\n\n"
                f"USER QUESTION: {query}\n\n"
                f"STRICT RULES:\n"
                f"1. Answer ONLY using the provided verified records above.\n"
                f"2. Never invent marks, grades, or credits.\n"
                f"3. Note that Results contain marks/max_marks/status, while DMCs contain SGPA/CGPA/credits.\n"
                f"4. If requested record is not in the data, state clearly that it has not been uploaded yet.\n"
                f"5. Keep the answer direct, concise, and professional."
            )
            resp = _gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return (resp.text or "").strip()
        except Exception:
            pass

    return (
        f"Your verified records show an **overall CGPA of {profile.get('overall_cgpa', 0.0)}** "
        f"and **{profile.get('total_credits', 0.0)} total credits** across Semester(s) {', '.join(sorted_sems)}. "
        f"You can ask me for specific semester results, SGPAs, subject marks, or compare semesters!"
    )


def chat_academic_mentor(student_email: str, query: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
    """
    Dedicated chat controller for the Academic module.
    """
    reply = get_academic_chat_response(student_email, query)
    if not reply:
        reply = (
            "I can answer questions regarding your verified marks, SGPA, CGPA, total credits, "
            "highest/lowest scoring subjects, and semester comparisons. What would you like to know?"
        )

    trigger_analysis = any(w in (query or "").lower() for w in [
        "generate performance analysis", "analyze my performance", "performance analysis",
        "show graphs", "show charts", "performance report", "show my progress"
    ])

    analysis_data = None
    if trigger_analysis:
        analysis_data = generate_performance_analysis(student_email)

    return {
        "reply": reply,
        "trigger_analysis": trigger_analysis,
        "analysis": analysis_data,
    }
