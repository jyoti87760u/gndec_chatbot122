# config.py
import os
from pathlib import Path

# Load local .env if present
_env_path = Path(__file__).resolve().parent / ".env"
if _env_path.exists():
    try:
        for _line in _env_path.read_text(encoding="utf-8").splitlines():
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))
    except Exception:
        pass

# --- AI CONFIGURATION ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# --- EMAIL / SMTP CONFIGURATION (For sending Student Login OTP to Email) ---
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_FROM = os.getenv("SMTP_FROM", "")          # Put sender Gmail address here or in .env
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")  # Put 16-digit Google App Password here or in .env


# --- COLLEGE LINKS ---
GNDEC = {
    "home": "https://www.gndec.ac.in/",
    "principal_desk": "https://www.gndec.ac.in/?q=node/5",
    "academic_calendar_pdf": "https://www.gndec.ac.in/sites/default/files/ac_jul_dec2025.pdf",
    "academic_calendar_page": "https://gndec.ac.in/?q=node/23",
    "holiday_list_page": "https://gndec.ac.in/?q=holidays",
    "holiday_list_2026_pdf": "https://gndec.ac.in/sites/default/files/LoH26.pdf",
    "fee_notice_pdf": "https://gndec.ac.in/sites/default/files/fnjd25.pdf",
    "fee_structure_page": "https://admission.gndec.ac.in/Fee_Structure.php",
    "hostel_rules_pdf": "https://gndec.ac.in/sites/default/files/Hostel%20Rules_24.pdf",
    "hostel_helpline_pdf": "https://gndec.ac.in/sites/default/files/Helpline%20Hostel%20Querries.pdf",
    "admission_portal": "https://admission.gndec.ac.in/",
    "admission_notices": "https://admission.gndec.ac.in/important_notices.php",
    "exam_portal": "https://exam.gndec.ac.in/",
    "academic_portal": "https://academics.gndec.ac.in/",
    "programs": "https://academics.gndec.ac.in/programs/",
    "library": "https://library.gndec.ac.in/?q=node/2",
    "library_home": "https://gndec.ac.in/library/",
    "sre_page": "https://www.gndec.ac.in/?q=node/509",
    "sports_department": "https://sports.gndec.ac.in/?q=node/9",
    "oat_page": "https://gndec.ac.in/cultural/?q=facilities",
    "campus_life": "https://gndec.ac.in/?q=node/58",
    "cse": "https://cse.gndec.ac.in/",
    "cse_timetable": "https://cse.gndec.ac.in/sites/default/files/TT%20July%20December%202026_groups_days_horizontal%20%283%29.html",
    "cse_teacher_timetable": "https://cse.gndec.ac.in/sites/default/files/TT%20July%20December%202026_teachers_days_horizontal%20%283%29.html",
    "ece": "https://ece.gndec.ac.in/",
    "ece_timetable": "https://ece.gndec.ac.in/sites/default/files/classes%20individual%20%283%29.html",
    "ee": "https://ee.gndec.ac.in/",
    "ee_timetable": "https://ee.gndec.ac.in/?q=node/5",
    "it": "https://it.gndec.ac.in/",
    "it_timetable": "https://it.gndec.ac.in/sites/default/files/jan_june2025_6%2027%20dec_years_days_horizontal%20%286%29.html",
    "civil": "https://ce.gndec.ac.in/",
    "civil_timetable": "https://ce.gndec.ac.in/sites/default/files/TT_19.01.2026_data_and_timetable_groups_days_horizontal.html",
    "mechanical": "https://me.gndec.ac.in/",
    "mechanical_timetable": "https://me.gndec.ac.in/sites/default/files/july%20to%20dec%202026_groups_days_horizontal%20%281%29.html",
    "me_teacher_timetable": "https://me.gndec.ac.in/sites/default/files/july%20to%20dec%202026_teachers_days_horizontal%20%281%29.html",
    "appsc": "https://appsc.gndec.ac.in/",
    "appsc_timetable": "https://appsc.gndec.ac.in/sites/default/files/2026-09/17_09_2026_groups_days_horizontal.html",
    "appsc_teacher_timetable": "https://appsc.gndec.ac.in/sites/default/files/2026-09/17_09_2026_teachers_days_horizontal.html",
    "mba": "https://mba.gndec.ac.in/",
    "mca": "https://mca.gndec.ac.in/",
    "architecture": "https://gndec.ac.in/architecture/",
}

# --- DEPARTMENT MAPPING ---
DEPARTMENTS = {
    "CSE": {"label": "Computer Science and Engineering", "page": GNDEC["cse"], "timetable": GNDEC["cse_timetable"]},
    "ECE": {"label": "Electronics and Communication Engineering", "page": GNDEC["ece"], "timetable": GNDEC["ece_timetable"]},
    "EE": {"label": "Electrical Engineering", "page": GNDEC["ee"], "timetable": GNDEC["ee_timetable"]},
    "IT": {"label": "Information Technology", "page": GNDEC["it"], "timetable": GNDEC["it_timetable"]},
    "CIVIL": {"label": "Civil Engineering", "page": GNDEC["civil"], "timetable": GNDEC["civil_timetable"]},
    "MECHANICAL": {"label": "Mechanical and Production Engineering", "page": GNDEC["mechanical"], "timetable": GNDEC["mechanical_timetable"]},
    "APPSC": {"label": "Applied Sciences", "page": GNDEC["appsc"], "timetable": GNDEC["appsc_timetable"]},
    "MBA": {"label": "Business Administration", "page": GNDEC["mba"], "timetable": GNDEC["mba"]},
    "MCA": {"label": "Computer Applications", "page": GNDEC["mca"], "timetable": GNDEC["mca"]},
    "ARCH": {"label": "School of Architecture", "page": GNDEC["architecture"], "timetable": GNDEC["architecture"]},
}

# --- VERIFIED OFFICIAL INSTITUTIONAL LEADERSHIP & HODs ---
GNDEC_PRINCIPAL = {
    "name": "Dr. Sehijpal Singh",
    "designation": "Principal",
    "college": "Guru Nanak Dev Engineering College, Ludhiana",
    "qualifications": "Ph.D. (IIT Roorkee), Professor of Mechanical Engineering",
    "phone": "0161-5064501",
    "email": "principal@gndec.ac.in",
    "desk_link": "https://www.gndec.ac.in/?q=node/5",
}

GNDEC_DEPARTMENT_LEADERSHIP = {
    "CSE": {
        "dept_code": "CSE",
        "dept_name": "Computer Science & Engineering",
        "hod_name": "Dr. Kiran Jyoti",
        "designation": "Professor & Head of Department",
        "email": "hs_cse@gndec.ac.in",
        "alt_email": "cse@gndec.ac.in",
        "portal": "https://cse.gndec.ac.in/",
        "programs": "B.Tech CSE, B.Tech CSE (AI & ML), B.Tech CSE (IoT & Cyber Security), M.Tech CSE, Ph.D.",
    },
    "IT": {
        "dept_code": "IT",
        "dept_name": "Information Technology",
        "hod_name": "Dr. K.S. Mann",
        "full_name": "Dr. Kulvinder Singh Mann",
        "designation": "Professor & Head of Department",
        "email": "it@gndec.ac.in",
        "alt_email": "ksmaan@gndec.ac.in",
        "portal": "https://it.gndec.ac.in/",
        "programs": "B.Tech IT, BCA, MCA, Ph.D.",
    },
    "ECE": {
        "dept_code": "ECE",
        "dept_name": "Electronics & Communication Engineering",
        "hod_name": "Dr. Munish Rattan",
        "designation": "Professor & Head of Department",
        "email": "ece@gndec.ac.in",
        "alt_email": "munishrattan@gndec.ac.in",
        "portal": "https://ece.gndec.ac.in/",
        "programs": "B.Tech ECE, M.Tech ECE, Ph.D.",
    },
    "EE": {
        "dept_code": "EE",
        "dept_name": "Electrical Engineering",
        "hod_name": "Dr. K.D. Singh",
        "full_name": "Dr. Kanwardeep Singh",
        "designation": "Professor & Head of Department",
        "email": "ee@gndec.ac.in",
        "alt_email": "kdsingh@gndec.ac.in",
        "portal": "https://ee.gndec.ac.in/",
        "programs": "B.Tech EE, M.Tech Power Engineering, Ph.D.",
    },
    "CIVIL": {
        "dept_code": "CIVIL",
        "dept_name": "Civil Engineering",
        "hod_name": "Dr. Jagbir Singh",
        "designation": "Professor & Head of Department",
        "email": "ce@gndec.ac.in",
        "alt_email": "jagbirsingh@gndec.ac.in",
        "portal": "https://ce.gndec.ac.in/",
        "programs": "B.Tech CE, M.Tech Structural / Geotechnical / Environmental Engineering, Ph.D.",
    },
    "MECHANICAL": {
        "dept_code": "MECHANICAL",
        "dept_name": "Mechanical and Production Engineering",
        "hod_name": "Dr. Harmeet Singh",
        "designation": "Professor & Head of Department",
        "email": "me@gndec.ac.in",
        "alt_email": "harmeetsingh@gndec.ac.in",
        "portal": "https://me.gndec.ac.in/",
        "programs": "B.Tech ME, B.Tech Production Engg, M.Tech Industrial / Production Engg, Ph.D.",
    },
    "APPSC": {
        "dept_code": "APPSC",
        "dept_name": "Applied Sciences",
        "hod_name": "Dr. Harpreet Kaur Grewal",
        "designation": "Professor & Head of Department",
        "email": "applied@gndec.ac.in",
        "alt_email": "hkgrewal@gndec.ac.in",
        "phone": "0161-5064531",
        "location": "First Floor, Admin Block",
        "portal": "https://appsc.gndec.ac.in/",
        "programs": "1st Year B.Tech, Physics, Chemistry, Mathematics, Humanities",
    },
    "MBA": {
        "dept_code": "MBA",
        "dept_name": "Department of Business Administration",
        "hod_name": "Dr. Parampal Singh",
        "designation": "Professor & Head of Department",
        "email": "mba@gndec.ac.in",
        "portal": "https://mba.gndec.ac.in/",
        "programs": "MBA, BBA",
    },
    "MCA": {
        "dept_code": "MCA",
        "dept_name": "Computer Applications & Computer Centre",
        "hod_name": "Dr. Jasbir Singh Saini",
        "designation": "Professor & Head of Department",
        "email": "mca@gndec.ac.in",
        "alt_email": "cc@gndec.ac.in",
        "portal": "https://mca.gndec.ac.in/",
        "programs": "MCA, BCA",
    },
    "ARCH": {
        "dept_code": "ARCH",
        "dept_name": "GNDEC School of Architecture",
        "hod_name": "Ar. Akanksha Sharma",
        "designation": "Professor & Head of Department",
        "email": "hod_arch@gndec.ac.in",
        "phone": "0161-5064801 (Ext: 4801)",
        "portal": "https://gndec.ac.in/architecture/",
        "programs": "B.Arch, B.Sc. Interior Design",
    },
}

# Alias mappings for consistent resolution
GNDEC_DEPARTMENT_LEADERSHIP["CE"] = GNDEC_DEPARTMENT_LEADERSHIP["CIVIL"]
GNDEC_DEPARTMENT_LEADERSHIP["ME"] = GNDEC_DEPARTMENT_LEADERSHIP["MECHANICAL"]
DEPARTMENTS["CE"] = DEPARTMENTS["CIVIL"]
DEPARTMENTS["ME"] = DEPARTMENTS["MECHANICAL"]

# --- ACADEMIC GRADING SYSTEM THRESHOLDS (Configurable according to GNDEC / IKGPTU grading system) ---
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


