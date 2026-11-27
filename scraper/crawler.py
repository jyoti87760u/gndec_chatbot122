"""
GNDEC Official Document & Notice Crawler
Crawls, indexes, and maintains official GNDEC documents, notices, certificates,
and forms from official websites:
  - https://gndec.ac.in/ (Main portal notices and circulars)
  - https://gndec.ac.in/?q=node/85 (Downloads: forms, certificates, affidavits, no-dues)
  - https://cse.gndec.ac.in/ (Current CSE notices, MSE datesheets, timetables, projects)
  - https://cse.gndec.ac.in/?q=node/25 (CSE Notice Archives)
  - https://admission.gndec.ac.in/important_notices.php (Admission notices, refund policies)
  - https://erp.gndec.ac.in/noticeboard (ERP noticeboard)

Outputs structured, searchable index at: data/gndec_indexed_documents.json
"""

import json
import os
import re
import urllib.parse
from datetime import datetime
from io import BytesIO
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    from google import genai
    from google.genai import types as genai_types
except Exception:
    genai = None
    genai_types = None

try:
    from config import GEMINI_API_KEY
except ImportError:
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
INDEX_PATH = os.path.join(DATA_DIR, "gndec_indexed_documents.json")
PDF_CACHE_PATH = os.path.join(DATA_DIR, "pdf_text_cache.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
}

# Official sources
GNDEC_MAIN_URL = "https://gndec.ac.in/"
GNDEC_DOWNLOADS_URL = "https://gndec.ac.in/?q=node/85"
CSE_MAIN_URL = "https://cse.gndec.ac.in/"
CSE_ARCHIVES_URL = "https://cse.gndec.ac.in/?q=node/25"
ADMISSION_NOTICES_URL = "https://admission.gndec.ac.in/important_notices.php"
ERP_NOTICEBOARD_URL = "https://erp.gndec.ac.in/noticeboard"


def _safe_get(url: str, timeout: int = 15) -> Optional[requests.Response]:
    """Performs safe HTTP GET with certificate verification bypass for internal self-signed certs."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout, verify=False)
        resp.raise_for_status()
        return resp
    except Exception as e:
        print(f"crawler._safe_get error on {url}: {e}")
        return None


def _load_json(path: str) -> dict:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def _save_json(path: str, data: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def extract_pdf_content(url: str, max_chars: int = 10000) -> str:
    """
    Extracts text from PDF url using pdfplumber, falling back to Gemini Multimodal OCR
    for scanned image PDFs (e.g. circulars, stamp affidavits, forms).
    """
    if not url or ".pdf" not in url.lower():
        return ""

    pdf_cache = _load_json(PDF_CACHE_PATH)
    if url in pdf_cache and pdf_cache[url].strip():
        return pdf_cache[url][:max_chars]

    resp = _safe_get(url, timeout=20)
    if not resp or not resp.content:
        return ""

    text = ""
    if pdfplumber:
        try:
            with pdfplumber.open(BytesIO(resp.content)) as pdf:
                for page in pdf.pages[:6]:
                    t = page.extract_text()
                    if t:
                        text += "\n" + t
            text = re.sub(r"[ \t]+", " ", text).strip()
        except Exception as e:
            print(f"pdfplumber error on {url}: {e}")
            text = ""

    # Scanned image fallback with Gemini OCR
    if len(text.strip()) < 80 and genai and genai_types and GEMINI_API_KEY:
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
            for model_name in ["gemini-flash-lite-latest", "gemini-2.5-flash", "gemini-2.0-flash"]:
                try:
                    ocr_res = client.models.generate_content(
                        model=model_name,
                        contents=[
                            genai_types.Part.from_bytes(data=resp.content, mime_type="application/pdf"),
                            "Extract all titles, subject names, dates, notice numbers, semester info, and instructions from this GNDEC document accurately in clean Markdown.",
                        ],
                    )
                    ocr_txt = getattr(ocr_res, "text", "")
                    if ocr_txt and len(ocr_txt.strip()) >= 50:
                        text = ocr_txt.strip()
                        break
                except Exception:
                    continue
        except Exception as e:
            print(f"Gemini OCR fallback error on {url}: {e}")

    if text.strip():
        pdf_cache[url] = text.strip()
        _save_json(PDF_CACHE_PATH, pdf_cache)

    return text[:max_chars]


def _clean_title(raw: str, filename: str = "") -> str:
    t = re.sub(r"\s+", " ", raw or "").strip()
    # Strip generic Drupal button labels
    if t.lower() in {"view link", "download", "click here", "read more", "more", "pdf", "link", ""}:
        if filename:
            name_clean = urllib.parse.unquote(filename).replace("_", " ").replace("-", " ")
            if name_clean.lower().endswith(".pdf"):
                name_clean = name_clean[:-4]
            return name_clean.strip()
        return "Official GNDEC Document"
    return t


def _extract_date(text: str) -> Optional[str]:
    """Extracts date strings like 2026-09-08, 08.09.2026, 2026-08-27, etc."""
    # Pattern 1: YYYY-MM-DD
    m1 = re.search(r"\b(202[0-9])[-/.](0[1-9]|1[0-2])[-/.](0[1-9]|[12][0-9]|3[01])\b", text)
    if m1:
        return f"{m1.group(1)}-{m1.group(2)}-{m1.group(3)}"
    # Pattern 2: DD-MM-YYYY or DD.MM.YYYY
    m2 = re.search(r"\b(0[1-9]|[12][0-9]|3[01])[-/.](0[1-9]|1[0-2])[-/.](202[0-9])\b", text)
    if m2:
        return f"{m2.group(3)}-{m2.group(2)}-{m2.group(1)}"
    # Pattern 3: Month name DD, YYYY
    m3 = re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+([0-9]{1,2}),?\s+(202[0-9])\b", text, re.I)
    if m3:
        try:
            d_obj = datetime.strptime(f"{m3.group(1)[:3]} {m3.group(2)} {m3.group(3)}", "%b %d %Y")
            return d_obj.strftime("%Y-%m-%d")
        except Exception:
            pass
    # Pattern 4: WhatsApp image timestamp like WhatsApp Image 2026-09-08
    m4 = re.search(r"202[0-9][-](0[1-9]|1[0-2])[-](0[1-9]|[12][0-9]|3[01])", text)
    if m4:
        return m4.group(0)
    return None


def _classify_document(title: str, url: str, text: str = "") -> Tuple[str, str]:
    """Returns (category, doc_type)."""
    comb = f"{title} {url} {text[:300]}".lower()
    doc_type = "pdf" if ".pdf" in url.lower() else ("image" if any(ext in url.lower() for ext in [".jpg", ".png", ".jpeg"]) else "html")

    if any(k in comb for k in ["datesheet", "date sheet", "mst", "mse", "date for mse", "ese"]):
        return "datesheet", doc_type
    if any(k in comb for k in ["synopsis", "major project", "minor project", "project evaluation", "project report", "project viva"]):
        return "project", doc_type
    if any(k in comb for k in ["bonafide", "character certificate", "no dues", "no-dues", "migration", "transcript", "id card", "gate pass", "degree issue", "duplicate id", "reissuing"]):
        return "forms_certificates", doc_type
    if any(k in comb for k in ["income certificate", "pms", "post matric scholarship", "fee waiver", "affidavit", "scholarship", "tuition fee"]):
        return "scholarship_income", doc_type
    if any(k in comb for k in ["refund", "admission", "seat matrix", "counselling", "waiting list", "document verification"]):
        return "admission", doc_type
    if any(k in comb for k in ["timetable", "time table", "class routine", "fet"]):
        return "timetable", doc_type
    if any(k in comb for k in ["detained", "detainee", "reappear", "internal reappear", "makeup"]):
        return "academic_reappear", doc_type
    if any(k in comb for k in ["training", "tr-104", "tr-103", "industrial training"]):
        return "training", doc_type

    return "notices", doc_type


# ==============================================================================
# INDIVIDUAL SITE CRAWLERS
# ==============================================================================

def crawl_gndec_downloads_node85() -> List[dict]:
    """Crawls official GNDEC Downloads (node/85) for certificates, forms, and affidavits."""
    docs = []
    resp = _safe_get(GNDEC_DOWNLOADS_URL)
    if not resp:
        return docs

    soup = BeautifulSoup(resp.text, "html.parser")
    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue

        full_url = urllib.parse.urljoin(GNDEC_DOWNLOADS_URL, href)
        if not any(k in full_url.lower() for k in [".pdf", "/files/", "/doc/", "node/"]):
            continue

        raw_title = anchor.get_text(" ", strip=True)
        filename = href.split("/")[-1].split("?")[0]
        title = _clean_title(raw_title, filename)
        if len(title) < 3 or title.lower() in {"home", "downloads"}:
            continue

        category, doc_type = _classify_document(title, full_url)
        doc_date = _extract_date(f"{title} {filename}") or "2026-01-01"

        docs.append({
            "title": title,
            "url": full_url,
            "filename": filename,
            "source": "GNDEC Downloads (node/85)",
            "source_url": GNDEC_DOWNLOADS_URL,
            "department": "GNDEC",
            "category": category,
            "doc_type": doc_type,
            "date": doc_date,
            "keywords": [w.lower() for w in re.findall(r"[a-zA-Z0-9]+", f"{title} {filename}") if len(w) >= 3],
        })

    return docs


def crawl_cse_main_and_archives() -> List[dict]:
    """Crawls current CSE department portal and CSE archives (node/25)."""
    docs = []
    seen_urls = set()

    for portal_url, source_label in [
        (CSE_MAIN_URL, "CSE Department Portal (Current)"),
        (CSE_ARCHIVES_URL, "CSE Department Archives (node/25)"),
    ]:
        resp = _safe_get(portal_url)
        if not resp:
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        for anchor in soup.find_all("a", href=True):
            href = anchor.get("href", "").strip()
            if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue

            full_url = urllib.parse.urljoin(portal_url, href)
            if full_url in seen_urls:
                continue

            # Check if this link points to a document or notice page
            is_file = any(full_url.lower().endswith(ext) for ext in [".pdf", ".jpg", ".jpeg", ".png", ".html"])
            is_notice_node = "?q=node/" in full_url or "/node/" in full_url
            if not is_file and not is_notice_node:
                continue

            # Drupal fix: use immediate string or filename
            raw_title = next(anchor.stripped_strings, "").strip()
            filename = href.split("/")[-1].split("?")[0]
            title = _clean_title(raw_title, filename)

            if len(title) < 4 or any(j in title.lower() for j in ["skip to", "login", "feedback", "administration", "vision mission"]):
                continue

            seen_urls.add(full_url)
            category, doc_type = _classify_document(title, full_url)
            doc_date = _extract_date(f"{title} {filename}") or ("2026-10-01" if portal_url == CSE_MAIN_URL else "2024-01-01")

            docs.append({
                "title": title,
                "url": full_url,
                "filename": filename,
                "source": source_label,
                "source_url": portal_url,
                "department": "CSE",
                "category": category,
                "doc_type": doc_type,
                "date": doc_date,
                "keywords": [w.lower() for w in re.findall(r"[a-zA-Z0-9]+", f"{title} {filename}") if len(w) >= 3],
            })

    return docs


def crawl_admission_notices() -> List[dict]:
    """Crawls official GNDEC Admission Notices page with table row title parsing."""
    docs = []
    resp = _safe_get(ADMISSION_NOTICES_URL)
    if not resp:
        return docs

    soup = BeautifulSoup(resp.text, "html.parser")
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 2:
            continue

        row_title = tds[1].get_text(" ", strip=True) if len(tds) > 1 else ""
        anchor = tr.find("a", href=True)
        if not anchor:
            continue

        href = anchor["href"].strip()
        full_url = urllib.parse.urljoin(ADMISSION_NOTICES_URL, href)
        filename = href.split("/")[-1].split("?")[0]
        title = _clean_title(row_title, filename)

        if len(title) < 4:
            continue

        category, doc_type = _classify_document(title, full_url)
        doc_date = _extract_date(f"{title} {filename}") or "2026-08-01"

        docs.append({
            "title": title,
            "url": full_url,
            "filename": filename,
            "source": "GNDEC Admission Notices",
            "source_url": ADMISSION_NOTICES_URL,
            "department": "GNDEC",
            "category": category,
            "doc_type": doc_type,
            "date": doc_date,
            "keywords": [w.lower() for w in re.findall(r"[a-zA-Z0-9]+", f"{title} {filename}") if len(w) >= 3],
        })

    return docs


def crawl_gndec_main_notices() -> List[dict]:
    """Crawls GNDEC main homepage notices and circulars."""
    docs = []
    resp = _safe_get(GNDEC_MAIN_URL)
    if not resp:
        return docs

    soup = BeautifulSoup(resp.text, "html.parser")
    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue

        full_url = urllib.parse.urljoin(GNDEC_MAIN_URL, href)
        if not (".pdf" in full_url.lower() or "/files/" in full_url.lower()):
            continue

        raw_title = anchor.get_text(" ", strip=True)
        filename = href.split("/")[-1].split("?")[0]
        title = _clean_title(raw_title, filename)

        if len(title) < 4 or any(j in title.lower() for j in ["skip", "login", "feedback"]):
            continue

        category, doc_type = _classify_document(title, full_url)
        doc_date = _extract_date(f"{title} {filename}") or "2026-09-01"

        docs.append({
            "title": title,
            "url": full_url,
            "filename": filename,
            "source": "GNDEC Main Portal",
            "source_url": GNDEC_MAIN_URL,
            "department": "GNDEC",
            "category": category,
            "doc_type": doc_type,
            "date": doc_date,
            "keywords": [w.lower() for w in re.findall(r"[a-zA-Z0-9]+", f"{title} {filename}") if len(w) >= 3],
        })

    return docs


# Curated authoritative seed documents to guarantee 100% exact coverage
SEED_DOCUMENTS = [
    {
        "title": "Application Form for On-Roll Students (Bonafide, Character, Fee Structure, Tuition Fee, Promotion Certificate)",
        "url": "https://gndec.ac.in/sites/default/files/Form%20(on-roll).pdf",
        "filename": "Form (on-roll).pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["bonafide", "character", "fee", "structure", "tuition", "promotion", "certificate", "on-roll", "student"],
    },
    {
        "title": "Bonafide, Character, Fee Structure, CGPA Conversion Certificate Issuance Form",
        "url": "https://gndec.ac.in/sites/default/files/BCFCNew.pdf",
        "filename": "BCFCNew.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["bonafide", "character", "cgpa", "conversion", "certificate", "fee", "structure"],
    },
    {
        "title": "Application Form for Passout Students (Bonafide, Character, CGPA Conversion, Provisional Degree, Official Transcript, Backlog and Degree Completion)",
        "url": "https://gndec.ac.in/sites/default/files/Form%20(Passout).pdf",
        "filename": "Form (Passout).pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["passout", "bonafide", "transcript", "backlog", "degree", "provisional", "cgpa"],
    },
    {
        "title": "Affidavit / Self Declaration of Income for SC/ST Scholarship Students",
        "url": "https://gndec.ac.in/sites/default/files/afbscid.pdf",
        "filename": "afbscid.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "scholarship_income",
        "doc_type": "pdf",
        "date": "2026-08-01",
        "keywords": ["income", "certificate", "affidavit", "self", "declaration", "sc", "st", "scholarship", "pms"],
    },
    {
        "title": "Revised Post Matric Scholarship (PMS) Notice & Family Income Eligibility Criteria 2026-27",
        "url": "https://gndec.ac.in/sites/default/files/Rev%20PMS%202026-27.pdf",
        "filename": "Rev PMS 2026-27.pdf",
        "source": "GNDEC Main Portal",
        "source_url": GNDEC_MAIN_URL,
        "department": "GNDEC",
        "category": "scholarship_income",
        "doc_type": "pdf",
        "date": "2026-08-15",
        "keywords": ["pms", "post", "matric", "scholarship", "income", "certificate", "eligibility", "sc", "renewal"],
    },
    {
        "title": "B.Tech 1st Year Fee Waiver Scheme (FWS) Notice, Income Certificate and Form",
        "url": "https://gndec.ac.in/sites/default/files/B.Tech%201st%20Year%20(FWS)%20Form%20and%20Notice.pdf",
        "filename": "B.Tech 1st Year (FWS) Form and Notice.pdf",
        "source": "GNDEC Main Portal",
        "source_url": GNDEC_MAIN_URL,
        "department": "GNDEC",
        "category": "scholarship_income",
        "doc_type": "pdf",
        "date": "2026-08-20",
        "keywords": ["fee", "waiver", "fws", "income", "certificate", "btech", "first", "year"],
    },
    {
        "title": "SC Scholarship Renewal Form",
        "url": "https://gndec.ac.in/sites/default/files/SC%20Renewal%20Form_0.pdf",
        "filename": "SC Renewal Form_0.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "scholarship_income",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["sc", "scholarship", "renewal", "income", "form"],
    },
    {
        "title": "BC Scholarship Renewal Form",
        "url": "https://gndec.ac.in/sites/default/files/BC%20Renewal%20Form_0.pdf",
        "filename": "BC Renewal Form_0.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "scholarship_income",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["bc", "scholarship", "renewal", "income", "form"],
    },
    {
        "title": "No-Dues Form for All Students (Updated)",
        "url": "https://gndec.ac.in/sites/default/files/ndf26.pdf",
        "filename": "ndf26.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["no", "dues", "form", "clearance", "library", "hostel", "department"],
    },
    {
        "title": "Migration Application Form",
        "url": "https://gndec.ac.in/sites/default/files/MIGAF.pdf",
        "filename": "MIGAF.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["migration", "certificate", "application", "form"],
    },
    {
        "title": "Detainee Form (Updated)",
        "url": "https://gndec.ac.in/sites/default/files/DetaineeForm_130723.pdf",
        "filename": "DetaineeForm_130723.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "academic_reappear",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["detainee", "detention", "attendance", "form", "reappear"],
    },
    {
        "title": "Reissuing College Identity Card for Students (Lost, Damaged, Changes, Temporary)",
        "url": "https://gndec.ac.in/sites/default/files/REISSUEIDCARDS.pdf",
        "filename": "REISSUEIDCARDS.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["reissue", "identity", "card", "id", "lost", "duplicate"],
    },
    {
        "title": "Proforma for Students to get Duplicate Identity Card",
        "url": "https://gndec.ac.in/sites/default/files/id_duplicate2023_0.pdf",
        "filename": "id_duplicate2023_0.pdf",
        "source": "GNDEC Downloads (node/85)",
        "source_url": GNDEC_DOWNLOADS_URL,
        "department": "GNDEC",
        "category": "forms_certificates",
        "doc_type": "pdf",
        "date": "2026-01-01",
        "keywords": ["duplicate", "id", "card", "identity"],
    },
    {
        "title": "Revised Refund Policy for Admissions 2026",
        "url": "https://exam.gndec.ac.in/files/docs/cea/Revised_Refund_policy_2026%20on%20website_090926.pdf",
        "filename": "Revised_Refund_policy_2026 on website_090926.pdf",
        "source": "GNDEC Admission Notices",
        "source_url": ADMISSION_NOTICES_URL,
        "department": "GNDEC",
        "category": "admission",
        "doc_type": "pdf",
        "date": "2026-09-09",
        "keywords": ["refund", "policy", "admission", "cancellation", "fee", "withdrawal"],
    },
    {
        "title": "Seat Withdrawal Application Form 2026",
        "url": "https://exam.gndec.ac.in/files/docs/cea/Seat_withdrawl_form_2026.pdf",
        "filename": "Seat_withdrawl_form_2026.pdf",
        "source": "GNDEC Admission Notices",
        "source_url": ADMISSION_NOTICES_URL,
        "department": "GNDEC",
        "category": "admission",
        "doc_type": "pdf",
        "date": "2026-07-28",
        "keywords": ["seat", "withdrawal", "refund", "form", "admission"],
    },
    {
        "title": "Guidelines for Post Matric Scholarship Scheme (Admission Year 2026)",
        "url": "https://exam.gndec.ac.in/files/docs/cea/Guidelines%20for%20Post%20Matric%20Scholarship%20Scheme%20%28Admission%20Year%202026%29.pdf",
        "filename": "Guidelines for Post Matric Scholarship Scheme (Admission Year 2026).pdf",
        "source": "GNDEC Admission Notices",
        "source_url": ADMISSION_NOTICES_URL,
        "department": "GNDEC",
        "category": "scholarship_income",
        "doc_type": "pdf",
        "date": "2026-06-15",
        "keywords": ["post", "matric", "scholarship", "income", "certificate", "guidelines", "pms"],
    },
    {
        "title": "MSE-I Practical Datesheet of 2nd Year and 3rd Year Students (July-Dec 2026)",
        "url": "https://cse.gndec.ac.in/sites/default/files/WhatsApp%20Image%202026-10-01%20at%2011.02.pdf",
        "filename": "WhatsApp Image 2026-10-01 at 11.02.pdf",
        "source": "CSE Department Portal (Current)",
        "source_url": CSE_MAIN_URL,
        "department": "CSE",
        "category": "datesheet",
        "doc_type": "pdf",
        "date": "2026-10-01",
        "keywords": ["mse", "datesheet", "practical", "exam", "date", "sheet", "2nd", "year", "3rd", "year"],
    },
    {
        "title": "MSE-1 Theory Datesheet July-Dec 2026",
        "url": "https://cse.gndec.ac.in/sites/default/files/MSE%201%20Datesheet%20July%20-Dec%202026_0.pdf",
        "filename": "MSE 1 Datesheet July -Dec 2026_0.pdf",
        "source": "CSE Department Portal (Current)",
        "source_url": CSE_MAIN_URL,
        "department": "CSE",
        "category": "datesheet",
        "doc_type": "pdf",
        "date": "2026-09-25",
        "keywords": ["mse", "datesheet", "theory", "exam", "mid", "sem", "cse"],
    },
    {
        "title": "Reschedule Notice for Synopsis Evaluation of Major Project for 7th Sem Students",
        "url": "https://cse.gndec.ac.in/sites/default/files/WhatsApp%20Image%202026-08-27%20at%2011.11.pdf",
        "filename": "WhatsApp Image 2026-08-27 at 11.11.pdf",
        "source": "CSE Department Portal (Current)",
        "source_url": CSE_MAIN_URL,
        "department": "CSE",
        "category": "project",
        "doc_type": "pdf",
        "date": "2026-08-27",
        "keywords": ["synopsis", "evaluation", "major", "project", "7th", "sem", "presentation", "notice"],
    },
    {
        "title": "Notice regarding Major Project 7th Semester",
        "url": "https://cse.gndec.ac.in/sites/default/files/Notice%20major%20project.pdf",
        "filename": "Notice major project.pdf",
        "source": "CSE Department Portal (Current)",
        "source_url": CSE_MAIN_URL,
        "department": "CSE",
        "category": "project",
        "doc_type": "pdf",
        "date": "2026-08-25",
        "keywords": ["major", "project", "7th", "sem", "d4", "evaluation", "synopsis"],
    },
    {
        "title": "Official CSE Class Timetables (Jan-June 2026)",
        "url": "https://cse.gndec.ac.in/sites/default/files/TT%20Jan-June%202026_groups_days_horizontal%20%282%29_0.html",
        "filename": "TT Jan-June 2026_groups_days_horizontal (2)_0.html",
        "source": "CSE Department Portal (Current)",
        "source_url": CSE_MAIN_URL,
        "department": "CSE",
        "category": "timetable",
        "doc_type": "html",
        "date": "2026-01-10",
        "keywords": ["timetable", "schedule", "cse", "cs", "d1", "d2", "d3", "d4", "classes", "routine"],
    },
]


def crawl_all_sources(force: bool = False, max_ocr_extractions: int = 15) -> dict:
    """
    Crawls and indexes all official GNDEC sources:
    node/85 downloads, CSE portal, CSE node/25 archives, admission portal, and main site.
    Returns the comprehensive index dict.
    """
    existing_index = _load_json(INDEX_PATH)
    if existing_index and not force:
        # Check if already populated with substantial items
        docs = existing_index.get("documents", [])
        if len(docs) >= 50:
            return existing_index

    all_docs = []
    seen_urls = set()

    # 1. Add seeds first to guarantee high-priority official documents
    for doc in SEED_DOCUMENTS:
        if doc["url"] not in seen_urls:
            seen_urls.add(doc["url"])
            all_docs.append(doc)

    # 2. Live crawl node/85 Downloads (Forms & Certificates)
    try:
        n85_docs = crawl_gndec_downloads_node85()
        for doc in n85_docs:
            if doc["url"] not in seen_urls:
                seen_urls.add(doc["url"])
                all_docs.append(doc)
    except Exception as e:
        print("Crawler error on node/85:", e)

    # 3. Live crawl CSE Main & Archives (node/25)
    try:
        cse_docs = crawl_cse_main_and_archives()
        for doc in cse_docs:
            if doc["url"] not in seen_urls:
                seen_urls.add(doc["url"])
                all_docs.append(doc)
    except Exception as e:
        print("Crawler error on CSE portals:", e)

    # 4. Live crawl Admission Notices
    try:
        adm_docs = crawl_admission_notices()
        for doc in adm_docs:
            if doc["url"] not in seen_urls:
                seen_urls.add(doc["url"])
                all_docs.append(doc)
    except Exception as e:
        print("Crawler error on Admission notices:", e)

    # 5. Live crawl GNDEC Main notices
    try:
        main_docs = crawl_gndec_main_notices()
        for doc in main_docs:
            if doc["url"] not in seen_urls:
                seen_urls.add(doc["url"])
                all_docs.append(doc)
    except Exception as e:
        print("Crawler error on Main site notices:", e)

    # Run OCR / text extraction on top priority PDFs (certificates & current notices)
    ocr_count = 0
    for doc in all_docs:
        if ocr_count >= max_ocr_extractions:
            break
        if doc.get("doc_type") == "pdf" and not doc.get("extracted_text"):
            url = doc.get("url")
            try:
                txt = extract_pdf_content(url, max_chars=4000)
                if txt:
                    doc["extracted_text"] = txt[:2000]
                    ocr_count += 1
            except Exception:
                pass

    index_data = {
        "last_updated": datetime.now().isoformat(),
        "total_documents": len(all_docs),
        "documents": all_docs,
    }

    _save_json(INDEX_PATH, index_data)
    print(f"Crawl completed. Indexed {len(all_docs)} official GNDEC documents into {INDEX_PATH}")
    return index_data


def get_indexed_documents() -> List[dict]:
    """Retrieves list of all indexed documents, loading or crawling on first access."""
    data = _load_json(INDEX_PATH)
    if not data or not data.get("documents"):
        data = crawl_all_sources(force=False)
    return data.get("documents", [])


def search_indexed_documents(
    query: str,
    department: Optional[str] = None,
    category: Optional[str] = None,
    doc_type: Optional[str] = None,
    top_k: int = 5,
) -> List[dict]:
    """
    Ranks indexed documents by semantic token relevance, category fit, and date recency.
    Returns top_k matching document dictionaries.
    """
    docs = get_indexed_documents()
    if not docs:
        return []

    q_lower = (query or "").lower().strip()
    stop_words = {"the", "a", "an", "is", "in", "on", "at", "for", "to", "of", "and", "or", "gndec", "college", "please", "give", "show", "tell", "me", "ka", "ki", "ke", "da", "di", "de"}
    tokens = [w for w in re.findall(r"[a-z0-9]+", q_lower) if len(w) >= 2 and w not in stop_words]

    scored = []
    for doc in docs:
        score = 0
        comb = f"{doc.get('title', '')} {doc.get('filename', '')} {' '.join(doc.get('keywords', []))}".lower()

        # Department match
        doc_dept = doc.get("department", "").upper()
        if department:
            if doc_dept == department.upper():
                score += 35
            elif doc_dept != "GNDEC":
                score -= 25

        # Category match
        if category and doc.get("category") == category:
            score += 45

        # Doc type match
        if doc_type and doc.get("doc_type") == doc_type:
            score += 20

        # Exact token match
        for tok in tokens:
            if tok in comb:
                score += 25
            if doc.get("extracted_text") and tok in doc["extracted_text"].lower():
                score += 15

        # Special query phrase matches
        if any(term in q_lower for term in ["income certificate", "income affidavit", "pms"]):
            if any(term in comb for term in ["income", "pms", "affidavit", "fws", "sc scholarship"]):
                score += 80
        if any(term in q_lower for term in ["datesheet", "date sheet", "mse"]):
            if any(term in comb for term in ["datesheet", "date sheet", "mse"]):
                score += 80
        if any(term in q_lower for term in ["major project", "synopsis", "project evaluation"]):
            if any(term in comb for term in ["synopsis", "major project", "project"]):
                score += 80
        if any(term in q_lower for term in ["bonafide", "fee certificate", "character certificate"]):
            if any(term in comb for term in ["bonafide", "bcfc", "on-roll", "character"]):
                score += 80
        if any(term in q_lower for term in ["no dues", "no-dues"]):
            if "ndf26" in comb or "no dues" in comb or "no-dues" in comb:
                score += 90
        if any(term in q_lower for term in ["migration"]):
            if "migaf" in comb or "migration" in comb:
                score += 90
        if any(term in q_lower for term in ["refund"]):
            if "refund" in comb:
                score += 90

        # Date recency boost (newer documents get a boost)
        doc_date = doc.get("date", "")
        if "2026" in doc_date:
            score += 18
        elif "2025" in doc_date:
            score += 8

        if score > 20:
            scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def get_latest_cse_notice() -> Optional[dict]:
    """Returns the most recent CSE official notice or circular."""
    cse_docs = [
        d for d in get_indexed_documents()
        if d.get("department") == "CSE" and d.get("category") in {"notices", "datesheet", "project"}
    ]
    if not cse_docs:
        return None
    # Sort by date descending
    cse_docs.sort(key=lambda d: d.get("date", "2000-01-01"), reverse=True)
    return cse_docs[0]


if __name__ == "__main__":
    print("Running GNDEC document & notice crawler...")
    res = crawl_all_sources(force=True, max_ocr_extractions=10)
    print(f"Indexed {res.get('total_documents', 0)} documents.")
