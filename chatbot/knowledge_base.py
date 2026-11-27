"""
GNDEC Knowledge Base & Context Retrieval Engine
Provides authoritative, verified, and detailed GNDEC institutional data
to ground Gemini LLM responses and eliminate hallucinations.
"""

import json
import os
import re
from config import DEPARTMENTS, GNDEC
from chatbot.translator import normalize_multilingual_text

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
INTENTS_FILE = os.path.join(BASE_DIR, "intents.json")

# Core official portals and documents
MAIN_SITE = "https://www.gndec.ac.in/"
ADMISSION_SITE = "https://admission.gndec.ac.in/"
ACADEMICS_SITE = "https://academics.gndec.ac.in/"
EXAM_SITE = "https://exam.gndec.ac.in/"
TNP_SITE = "https://www.tnpgndec.com/"
HOSTEL_PAGE = "https://www.gndec.ac.in/?q=node/147"
HOSTEL_HELPLINE_PDF = "https://gndec.ac.in/sites/default/files/Helpline%20Hostel%20Querries.pdf"
HOSTEL_RULES_PDF = "https://gndec.ac.in/sites/default/files/Hostel%20Rules_24.pdf"
FEE_NOTICE_PDF = "https://gndec.ac.in/sites/default/files/fnjd25.pdf"
ACADEMIC_CALENDAR_PDF = "https://www.gndec.ac.in/sites/default/files/ac_jul_dec2025.pdf"
HOLIDAY_LIST_PDF = "https://gndec.ac.in/sites/default/files/LoH26.pdf"
PRINCIPAL_DESK_URL = GNDEC.get("principal_desk", "https://www.gndec.ac.in/?q=node/5")

# ==============================================================================
# STRUCTURED GNDEC INSTITUTIONAL KNOWLEDGE
# ==============================================================================

GNDEC_KNOWLEDGE = {
    "hostel": {
        "title": "GNDEC Hostel Facilities & Administration",
        "link": HOSTEL_PAGE,
        "pdf_link": HOSTEL_HELPLINE_PDF,
        "content": """
### Guru Nanak Dev Engineering College (GNDEC) - Hostel Facilities Overview
- **Hostel Network**: GNDEC provides separate, fully-equipped residential hostels on campus for male and female outstation students, accommodating over 1,200 students.
- **Boys' Hostels**:
  * **Hostel No. 1**: Designated for M.Tech & Senior students. Caretaker: Mr. Iqbal Singh (88375-48016). Warden: Dr. Satinderpal Singh (82890-33132).
  * **Hostel No. 2**: Designated for B.Tech 2nd Year & Lateral Entry (LEET) students. Caretaker: Mr. Bikramjit Singh (70097-42137). Warden: Pf. Kuldeepak Singh (95011-80009).
  * **Hostel No. 5**: Designated for B.Tech 1st Year (freshmen) boys to ensure a focused, ragging-free environment. Caretaker: Mr. Gurdev Singh (99143-61995). Warden: Pf. Karanbir Singh (88727-13231).
- **Girls' Hostel**:
  * **Hostel No. 4**: Dedicated secure residence for all female students (B.Tech, B.Arch, MBA, MCA, M.Tech, Ph.D.). Capacity of approximately 350 residents across multiple floors.
  * Security: High-level 24/7 security personnel, full CCTV surveillance at perimeter and entry points, strict night gate timings (entry by 7:00 PM - 8:00 PM).
  * Amenities: Air-cooled common room with LCD TV, indoor games (table tennis, carrom), reading area, daily newspapers, dedicated gymnasium inside hostel, cooperative mess, and on-campus health dispensary with a resident lady doctor.
  * Administration: Warden Dr. Chahat Jain (78370-05620), Chief/Senior Wardens, and Caretaker Mrs. Sukhwinder Kaur (94646-28144).
- **Room Allotment & Furniture**:
  * Freshmen and sophomore students (1st & 2nd Year) typically stay in triple or four-sharing rooms.
  * Senior students (3rd & 4th Year) have options for single or double occupancy rooms based on academic merit and availability.
  * Each student is provided with standard essential furniture: a personal bed, almirah (wardrobe), study desk, study chair, and ceiling fan.
- **Utilities & Living Infrastructure**:
  * High-speed Wi-Fi connectivity across all hostel blocks and common zones.
  * 24/7 uninterrupted electric power backup with dedicated heavy generators.
  * Water purifiers with modern RO systems on every floor.
  * Commercial washing machines and geysers for hot water in winter.
  * Recreation: Common rooms with Dish TV, Table Tennis, Carrom, Chess, and daily English/Punjabi/Hindi newspapers.
  * Emergency & Medical: 24/7 standby emergency ambulance on campus and college health dispensary.
- **Dining & Mess**:
  * Each hostel features its own spacious, clean, and air-cooled dining hall.
  * Wholesome, hygienic vegetarian meals with a balanced weekly menu (paneer, seasonal vegetables, pulses, rajma, kheer/sweets).
  * Cooperative mess run on a no-profit no-loss basis. Monthly mess diet is roughly ₹2,700 - ₹3,200. Fixed semester mess charges are approx. ₹15,200.
- **Hostel Fee Structure (Per Semester)**:
  * Boys' Hostel Rent: Approximately ₹14,272 per semester (B.Tech 1st Sem approx ₹19,300 including one-time securities).
  * Girls' Hostel Rent: Approximately ₹11,108 - ₹11,908 per semester (1st Sem approx ₹16,900 including one-time securities).
  * Refundable Security: Mess security ₹7,000 (refundable) and Hostel security ₹5,000 (refundable) payable at initial admission.
- **Rules & Discipline**:
  * Zero tolerance for ragging with strict anti-ragging committees and round-the-clock flying squads.
  * Mandatory night biometric/attendance register. Smoking, alcohol, and illicit substances are strictly prohibited.
  * Day scholars and unauthorized guests are strictly prohibited from staying overnight.
- **Hostel Applications**:
  * Allotment and renewal applications are submitted online through the GNDEC Academic/Hostel Portal at the start of each semester.
- **Chief Warden**: Dr. S.S. Brar (Contact: 98779-33535).
"""
    },

    "attendance": {
        "title": "GNDEC Academic & Attendance Regulations",
        "link": ACADEMICS_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Attendance Rules & Academic Policy
- **Minimum Attendance Requirement**:
  * Under GNDEC Autonomous Academic Regulations and I.K. Gujral Punjab Technical University (IKGPTU) guidelines, a student must maintain a **minimum of 75% attendance** in lectures, tutorials, and practical classes in each registered subject to be eligible to appear in the End Semester Examinations (ESE).
- **Condonation of Attendance Shortage**:
  * A shortage of attendance of up to **10%** (i.e., attendance between 65% and 74.9%) may be condoned by the Head of Department (HOD) and approved by the Principal / Dean Academics exclusively on genuine medical grounds or for authorized participation in university/state/national sports, cultural events, NCC/NSS camps, or technical symposiums.
  * For medical condonation, authentic medical certificates issued by a registered medical practitioner must be submitted to the department within 7 working days of returning to classes.
  * Under no circumstances can attendance below 65% be condoned.
- **Detention Policy**:
  * Students failing to meet the minimum attendance requirement (below 75%, or below 65% with valid condonation) are strictly **detained** in that course.
  * Detained students are not permitted to sit for the End Semester Examination in that specific subject and receive a detention grade ('F' / 'I').
  * To clear a detained course, the student must re-register for the course and attend regular or remedial/summer classes as specified by the academic council.
- **Monitoring & Attendance Records**:
  * Subject teachers upload attendance regularly on the **GNDEC Academic Portal** (https://academics.gndec.ac.in/).
  * Students and parents can log in to check real-time subject-wise lecture counts and percentage attendance.
  * Defaulter lists are officially displayed on departmental notice boards prior to Mid Semester Tests (MSTs) and final examinations.
"""
    },

    "fees": {
        "title": "GNDEC Fee Structure & Payment Guidelines",
        "link": FEE_NOTICE_PDF,
        "content": """
### Guru Nanak Dev Engineering College - Fee Structure & Scholarships
- **Estimated Academic Program Fees**:
  * **B.Tech (4 Years - CSE, IT, ECE, Civil, ME, EE)**: Approx. ₹1,24,639 for 1st Year; total course fee is approximately ₹4.49 Lakhs.
  * **B.Tech Lateral Entry (3 Years - 2nd Year Entry)**: Total fee is approximately ₹3.32 Lakhs - ₹3.39 Lakhs.
  * **B.Architecture (5 Years)**: Approx. ₹1,01,539 for 1st Year; total course fee approx. ₹4.42 Lakhs.
  * **MBA / MCA (2 Years)**: Total course fee is approximately ₹2.06 Lakhs.
  * **BBA / BCA (3 Years)**: Total course fee is approximately ₹2.09 Lakhs.
  * **B.Com (3 Years)**: Total course fee is approximately ₹2.30 Lakhs.
  * **M.Tech (2 Years)**: Total course fee is approximately ₹1.62 Lakhs.
- **Hostel & Living Costs**:
  * Hostel Rent: Approx. ₹11,900 - ₹14,300 per semester.
  * Mess Charges: Approx. ₹15,200 per semester (approx. ₹2,800 - ₹3,200/month).
  * Refundable Security: Mess security ₹7,000 + Hostel security ₹5,000 payable at admission.
- **Fee Concessions & Scholarships**:
  * **Post Matric Scholarship (PMS)**: Eligible SC/ST students from Punjab with family income under prescribed limits pay nominal fees (starting around ₹5,000 - ₹12,500/sem).
  * **Tuition Fee Waiver (TFW)**: State quota students with lower family income are eligible for full tuition fee exemption, paying only development and examination charges (~₹11,450 - ₹17,190/sem).
  * **Sikh Minority Quota**: 50% seats in all programs are reserved for candidates qualifying the Sikh Religion Examination (SRE).
  * **Alumni & Trust Scholarships**: Merit-cum-means financial aid from GNDEC alumni associations and charitable trusts.
- **Payment Method**:
  * Semester fees are deposited online via the official **GNDEC Academic Portal** (https://academics.gndec.ac.in/) using Credit/Debit Card, Net Banking, or UPI.
  * Offline payments are accepted through Demand Draft (DD) in favor of 'Principal, Guru Nanak Dev Engg. College, Ludhiana' payable at Punjab and Sind Bank, Gill Branch, Ludhiana. Cheques and cash are not accepted.
"""
    },

    "admission": {
        "title": "GNDEC Admissions, Eligibility & Procedures",
        "link": ADMISSION_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Admissions & Eligibility
- **Admission Overview**: GNDEC is an autonomous college accredited with NAAC 'A' Grade and NBA.
- **B.Tech Eligibility**:
  * Passed 10+2 examination with Physics and Mathematics as compulsory subjects along with Chemistry / Biotechnology / Computer Science / Biology.
  * Obtained at least 45% marks (40% in case of candidates belonging to reserved category).
  * Admissions are conducted based on JEE (Main) ranks and qualifying marks through centralized IKGPTU counseling and direct college counseling.
  * **Seat Quotas**: 85% seats reserved for Punjab residents, 15% open for Other States (All India). 50% seats reserved for Sikh Minority candidates who pass the Sikh Religion Examination (SRE).
- **B.Tech Lateral Entry (LEET)**:
  * Passed minimum 3-year diploma examination with at least 45% marks (40% for reserved category) in relevant engineering branch, OR B.Sc. Degree with Mathematics. Admitted directly to 2nd year (3rd semester).
- **Sikh Religion Examination (SRE)**:
  * Compulsory entrance test conducted annually by GNDEC under the aegis of SGPC to verify candidate eligibility for the 50% Sikh Minority reserved seats.
- **Key Documents Required for Admission**:
  1. 10th Class DMC / Birth Certificate (for Date of Birth proof).
  2. 12th Class DMC / Diploma Marksheets.
  3. JEE (Main) Scorecard / Admit Card.
  4. Character Certificate from the last attended institution.
  5. Migration Certificate (for boards other than PSEB / CBSE / ICSE).
  6. Punjab Resident / Domicile Certificate (for 85% Punjab quota).
  7. Category Certificate (SC/ST/OBC/BC) & Income Certificate (if applicable).
  8. SRE Qualified Certificate (for Sikh Minority quota).
  9. Medical Fitness Certificate from an authorized medical officer.
  10. Recent passport-sized color photographs.
- **Admission Portal & Helpdesk**:
  * Official Admission Portal: https://admission.gndec.ac.in/
  * Admission Office: Student Section / Central Admission Cell, GNDEC Ludhiana.
"""
    },

    "timetable": {
        "title": "GNDEC Class & Faculty Timetables",
        "link": ACADEMICS_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Timetables & Academic Schedules
- **Class Timetables**:
  * GNDEC publishes updated class timetables for all departments (CSE, IT, ECE, EE, Civil, Mechanical, Applied Sciences) at the beginning of each semester (Odd sem: July-Dec, Even sem: Jan-June).
  * Sections and groups are categorized by year:
    - **D1**: 1st Year (B.Tech semesters 1 and 2, managed by Applied Sciences / respective branches).
    - **D2**: 2nd Year (3rd & 4th semesters).
    - **D3**: 3rd Year (5th & 6th semesters).
    - **D4**: 4th Year (7th & 8th semesters).
    - Sections: A, B, C, D, E, F depending on branch strength.
- **Faculty / Teacher Timetables**:
  * Published on the respective departmental websites (e.g. cse.gndec.ac.in) and departmental notice boards detailing lecture hours, tutorial slots, lab sessions, and consultation times.
- **Official Timetable Portals**:
  * CSE Department Timetable: https://cse.gndec.ac.in/
  * Academics Portal: https://academics.gndec.ac.in/
"""
    },

    "departments": {
        "title": "GNDEC Academic Departments & Leadership",
        "link": MAIN_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Academic Leadership & Heads of Departments (HODs)
- **Principal**: Dr. Sehijpal Singh (Ph.D. IIT Roorkee, Professor of Mechanical Engineering). Desk: https://www.gndec.ac.in/?q=node/5, Phone: 0161-5064501, Email: principal@gndec.ac.in.
- **Official Heads of Departments (HODs)**:
  * **Computer Science & Engineering (CSE)**: HOD Dr. Kiran Jyoti (Professor & Head). Email: hs_cse@gndec.ac.in / cse@gndec.ac.in. Portal: https://cse.gndec.ac.in/. Programs: B.Tech CSE, B.Tech CSE (AI & ML), B.Tech CSE (IoT & Cyber Security), M.Tech CSE, Ph.D.
  * **Information Technology (IT)**: HOD Dr. K.S. Mann (Dr. Kulvinder Singh Mann, Professor & Head). Email: it@gndec.ac.in / ksmaan@gndec.ac.in. Portal: https://it.gndec.ac.in/. Programs: B.Tech IT, BCA, MCA, Ph.D.
  * **Electronics & Communication Engineering (ECE)**: HOD Dr. Munish Rattan (Professor & Head). Email: ece@gndec.ac.in. Portal: https://ece.gndec.ac.in/. Programs: B.Tech ECE, M.Tech ECE, Ph.D.
  * **Electrical Engineering (EE)**: HOD Dr. K.D. Singh (Dr. Kanwardeep Singh, Professor & Head). Email: ee@gndec.ac.in / kdsingh@gndec.ac.in. Portal: https://ee.gndec.ac.in/. Programs: B.Tech EE, M.Tech Power Engg, Ph.D.
  * **Civil Engineering (CE)**: HOD Dr. Jagbir Singh (Professor & Head). Email: ce@gndec.ac.in. Portal: https://ce.gndec.ac.in/. Programs: B.Tech CE, M.Tech Structural/Geotech/Env, Ph.D.
  * **Mechanical & Production Engineering (ME)**: HOD Dr. Harmeet Singh (Professor & Head). Email: me@gndec.ac.in / harmeetsingh@gndec.ac.in. Portal: https://me.gndec.ac.in/. Programs: B.Tech ME, B.Tech Production Engg, M.Tech Production/Industrial, Ph.D.
  * **Applied Sciences (APPSC)**: HOD Dr. Harpreet Kaur Grewal (Professor & Head). Location: First Floor, Admin Block. Phone: 0161-5064531. Email: applied@gndec.ac.in / hkgrewal@gndec.ac.in. Portal: https://appsc.gndec.ac.in/. Covers 1st year B.Tech, Physics, Chemistry, Mathematics, Humanities.
  * **Business Administration (MBA)**: HOD Dr. Parampal Singh (Professor & Head). Email: mba@gndec.ac.in. Portal: https://mba.gndec.ac.in/. Programs: MBA, BBA.
  * **Computer Applications & Computer Centre (MCA/BCA)**: HOD Dr. Jasbir Singh Saini (Professor & Head). Email: mca@gndec.ac.in / cc@gndec.ac.in. Portal: https://mca.gndec.ac.in/. Programs: MCA, BCA.
  * **School of Architecture**: HOD Ar. Akanksha Sharma (Professor & Head). Email: hod_arch@gndec.ac.in. Phone: 0161-5064801 (Ext: 4801). Portal: https://gndec.ac.in/architecture/. Program: B.Arch.
"""
    },

    "placements": {
        "title": "Training & Placement Cell (T&P)",
        "link": TNP_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Training & Placement (T&P)
- **T&P Cell**: Dedicated campus placement division coordinating summer training, internships, soft skill workshops, and campus recruitment drives.
- **Top Recruiters**: TCS, Infosys, Cognizant, Wipro, Capgemini, Accenture, Samsung, Godrej, Vardhman, Mahindra & Mahindra, Honda, Jindal Steel, Torrent Power, BYJU'S, and leading MNCs.
- **Placement Highlights**:
  * Strong placement record across CSE, IT, ECE, and core engineering streams.
  * Highest packages reaching up to ₹15 - ₹20+ LPA, with average packages around ₹4.5 - ₹6 LPA.
- **Student Registration**:
  * Final year and pre-final year students register on the official T&P Portal (https://www.tnpgndec.com/) to participate in recruitment drives.
"""
    },

    "facilities": {
        "title": "GNDEC Campus Facilities & Student Amenities",
        "link": MAIN_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Campus Life & Infrastructure
- **Campus Setting**: Spread across 86+ acres of lush green campus on Gill Road, Ludhiana, Punjab.
- **Central Library**:
  * Over 90,000 printed volumes, IEEE, Springer, ASCE, ASME digital subscriptions, OPAC computer catalog, book bank for SC/ST and economically weaker students, air-conditioned reading halls open late hours.
- **Sports & Athletics**:
  * International standard 400-meter cinder athletic track, full-size football field, cricket pitch, lawn tennis courts, basketball courts with floodlights, volleyball courts, indoor badminton stadium, table tennis, modern gymnasium, and Olympic-size swimming pool.
- **Cultural & Events**:
  * Open Air Theatre (OAT): Large open-air arena for mega cultural fests ('Genonext', 'Anand Utsav'), guest lectures, alumni meets, and theatrical performances.
  * Student Auditoriums and seminar halls with modern acoustic sound systems.
- **Cafeterias & Refreshments**:
  * Main College Canteen providing fresh, hygienic hot meals and snacks.
  * Student Food Court featuring the **Lipton Kiosk**, **Blue Berry Cafe** (shakes, juices, coolers), and **Coca-Cola Happiness Station** (central open-air student hangout).
- **Health & Emergency Care**:
  * On-campus Health Centre / Dispensary offering primary medical examination, first aid, resident lady doctor, essential medicines, and 24/7 dedicated ambulance service.
- **Banking & Post Office**:
  * Full-fledged Punjab & Sind Bank branch with 24-hour ATM and dedicated Post Office situated inside the campus.
"""
    },

    "library": {
        "title": "GNDEC Central Library",
        "link": MAIN_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Central Library
- **Overview & Infrastructure**: The Central Library is a modern knowledge hub spread across multiple floors with air-conditioned reading halls open till late hours.
- **Collection**: Over 90,000 printed volumes, extensive collections of standard engineering textbooks, reference books, print journals, and research dissertations.
- **Digital Library & E-Resources**: Subscriptions to IEEE, Springer, ASCE, ASME, ScienceDirect, and DELNET online databases accessible from campus LAN and Wi-Fi.
- **OPAC (Online Public Access Catalog)**: Dedicated computer catalog terminals for students to search books by title, author, or subject.
- **Book Bank Scheme**: Complete semester textbook sets provided for SC/ST and economically weaker students for the duration of the entire semester.
- **Library Timings**: General working hours are 8:00 AM to 8:00 PM on weekdays, with extended reading hall timings during Mid Semester and End Semester examinations.
- **Borrowing & Membership**: Automated circulation via student RFID/Smart Cards.
"""
    },

    "examinations": {
        "title": "GNDEC Autonomous Examination Branch",
        "link": EXAM_SITE,
        "content": """
### Guru Nanak Dev Engineering College - Examinations & Evaluation
- **Examination System**: Being an autonomous institution, GNDEC designs its curriculum and conducts independent Mid Semester Tests (MSTs) and End Semester Examinations (ESE).
- **Evaluation Breakdown**:
  * Internal Assessment (MST 1, MST 2, assignments, quizzes, attendance): Typically 40% or 50%.
  * External End Semester Examination: Typically 50% or 60%.
- **Grading System**:
  * Uses 10-point Credit-Based Letter Grading System (O, A+, A, B+, B, C, P, F) calculating Semester Grade Point Average (SGPA) and Cumulative Grade Point Average (CGPA).
- **Re-evaluation & Makeup Exams**:
  * Students can apply for re-evaluation of answer scripts through the Exam Portal within the notified window after result declaration.
  * Backlog and reappear exams are conducted during the regular semester examination sessions.
- **Official Examination Portal**: https://exam.gndec.ac.in/
"""
    }
}

# ==============================================================================
# INTENT & TOPIC CLASSIFICATION FOR KNOWLEDGE RETRIEVAL
# ==============================================================================

TOPIC_PATTERNS = [
    ("hostel", [
        r"\bhostel\b", r"\bhostels\b", r"\bmess\b", r"\bwarden\b", r"\bcaretaker\b",
        r"\bboys hostel\b", r"\bgirls hostel\b", r"\broom\b", r"\bsharing\b",
        r"\bhostel fee\b", r"\bhostel charges\b", r"\bnight attendance\b",
        r"\bcurfew\b", r"\bgeyser\b", r"\bwashing machine\b", r"\bboarder\b",
        r"\bboarding\b", r"\baccommodation\b", r"\bstay\b",
        r"ਹੋਸਟਲ", r"ਹੌਸਟਲ", r"ਹੋਸਟਲਾਂ", r"ਗਰਲਜ਼", r"ਗਰਲਸ", r"ਬੁਆਏਜ਼", r"ਬੁਆਇਜ਼", r"ਕੁੜੀਆਂ", r"ਮੁੰਡਿਆਂ",
        r"ਮੈਸ", r"ਮੈੱਸ", r"ਮੇਸ", r"ਮੇੱਸ", r"ਵਾਰਡਨ",
        r"हॉस्टल", r"होस्टल", r"छात्रावास", r"गर्ल्स", r"बॉयज", r"बॉयज़", r"मेस", r"वार्डन"
    ]),
    ("attendance", [
        r"\battendance\b", r"\babsent\b", r"\bpresent\b", r"\b75\s*%\b", r"\b75\s*percent\b",
        r"\bshortage\b", r"\bdetain\b", r"\bdetained\b", r"\bdetention\b",
        r"\bcondonation\b", r"\bmedical leave\b", r"\bleave\b",
        r"\battendance kitni\b", r"\battendance chahidi\b",
        r"ਹਾਜ਼ਰੀ", r"ਹਾਜਰੀ", r"ਸ਼ਾਰਟੇਜ", r"ਡੀਟੇਨ", r"ਡੀਟੈਂਸ਼ਨ", r"ਗੈਰ-ਹਾਜ਼ਰ",
        r"हाजिरी", r"उपस्थिति", r"शॉर्टेज", r"डिटेन"
    ]),
    ("fees", [
        r"\bfee\b", r"\bfees\b", r"\bfee structure\b", r"\bsemester fee\b",
        r"\btuition\b", r"\bscholarship\b", r"\bpms\b", r"\btfw\b",
        r"\bsecurity deposit\b", r"\bpayment\b", r"\binstallments\b",
        r"\bkitne paise\b", r"\bkinni fee\b",
        r"ਫੀਸ", r"ਫੀਸਾਂ", r"ਕਾਲਜ ਫੀਸ", r"ਸਮੈਸਟਰ ਫੀਸ", r"ਵਜ਼ੀਫ਼ਾ", r"ਵਜੀਫਾ", r"ਸਕਾਲਰਸ਼ਿਪ",
        r"फीस", r"शुल्क", r"छात्रवृत्ति", r"स्कॉलरशिप"
    ]),
    ("admission", [
        r"\badmission\b", r"\badmissions\b", r"\beligibility\b", r"\bapply\b",
        r"\bcounseling\b", r"\bcounselling\b", r"\bjee\b", r"\bleet\b",
        r"\blateral entry\b", r"\bsre\b", r"\bsikh religion\b", r"\bmanagement quota\b",
        r"\bdocuments required\b", r"\bchecklist\b", r"\bcut off\b", r"\bcutoff\b",
        r"ਦਾਖਲਾ", r"ਦਾਖਲੇ", r"ਦਾਖ਼ਲਾ", r"ਦਾਖ਼ਲੇ", r"ਐਡਮਿਸ਼ਨ", r"ਐਡਮਿਸ਼ਨਾਂ", r"ਯੋਗਤਾ", r"ਕੌਂਸਲਿੰਗ",
        r"दाखिला", r"दाखिले", "प्रवेश", "एडमिशन", "पात्रता", "योग्यता", "काउंसलिंग"
    ]),
    ("timetable", [
        r"\btimetable\b", r"\btime table\b", r"\bschedule\b", r"\broutine\b",
        r"\bclass timing\b", r"\bteacher timetable\b", r"\bfaculty timetable\b",
        r"\bd1\b", r"\bd2\b", r"\bd3\b", r"\bd4\b",
        r"ਟਾਈਮ\s*ਟੇਬਲ", r"ਟਾਈਮਟੇਬਲ", r"ਸਮਾਂ\s*ਸਾਰਣੀ",
        r"टाइम\s*टेबल", r"टाइमटेबल", r"समयसारिणी", r"समय\s*सारिणी"
    ]),
    ("departments", [
        r"\bdepartment\b", r"\bdepartments\b", r"\bbranch\b", r"\bbranches\b",
        r"\bcse\b", r"\bece\b", r"\bee\b", r"\bit\b", r"\bcivil\b", r"\bmechanical\b",
        r"\bappsc\b", r"\bmba\b", r"\bmca\b", r"\bhod\b", r"\bprincipal\b", r"\bfaculty\b", r"\bprof\b",
        r"\bprofessor\b", r"\bteacher\b", r"\bteachers\b",
        r"ਪ੍ਰਿੰਸੀਪਲ", r"ਵਿਭਾਗ", r"ਵਿਭਾਗ ਮੁਖੀ", r"ਐਚਓਡੀ", r"ਪ੍ਰੋਫੈਸਰ", r"ਅਧਿਆਪਕ",
        r"प्रिंसिपल", r"विभाग", r"विभागाध्यक्ष", r"एचओडी", r"प्राचार्य"
    ]),
    ("placements", [
        r"\bplacement\b", r"\bplacements\b", r"\btnp\b", r"\bt&p\b", r"\bpackage\b",
        r"\brecruiter\b", r"\brecruiters\b", r"\binternship\b", r"\bjob\b", r"\bcompanies\b",
        r"\btraining\b", r"ਪਲੇਸਮੈਂਟ", r"ਪਲੇਸਮੈਂਟਾਂ", r"ਪਲੇਸਮੈਂਟ ਸੈੱਲ", r"ਨੌਕਰੀ", r"ਪੈਕੇਜ",
        r"ਟ੍ਰੇਨਿੰਗ", r"ਸਿਖਲਾਈ", r"ਇੰਟਰਨਸ਼ਿਪ",
        r"प्लेसमेंट", r"ट्रेनिंग", r"नौकरी", r"पैकेज", r"इंटरनशिप"
    ]),
    ("examinations", [
        r"\bexam\b", r"\bexams\b", r"\bexamination\b", r"\bdatesheet\b", r"\bdate sheet\b",
        r"\bmst\b", r"\bmse\b", r"\bese\b", r"\badmit card\b", r"\broll no slip\b", r"\bresult\b",
        r"\bresults\b", r"\bsgpa\b", r"\bcgpa\b", r"\bre-evaluation\b", r"\bbacklog\b", r"\bsyllabus\b",
        r"ਇਮਤਿਹਾਨ", r"ਪਰੀਖਿਆ", r"ਪ੍ਰੀਖਿਆ", r"ਡੇਟ ਸ਼ੀਟ", r"ਡੇਟਸ਼ੀਟ", r"ਨਤੀਜਾ", r"ਨਤੀਜੇ", r"ਸਿਲੇਬਸ",
        r"ਰੀਵੈਲੂਏਸ਼ਨ", r"ਬੈਕਲਾਗ", r"ਰੀਅਪੀਅਰ",
        r"परीक्षा", r"परीक्षाएं", r"इम्तिहान", r"डेट शीट", r"डेटशीट", r"परिणाम", r"रिजल्ट", r"सिलेबस"
    ]),
    ("library", [
        r"\blibrary\b", r"\bbooks\b", r"\bopac\b", r"\bdigital library\b", r"\bbook bank\b",
        r"ਲਾਇਬ੍ਰੇਰੀ", r"ਲਾਇਬਰੇਰੀ", r"ਪੁਸਤਕਾਲਾ", r"ਕਿਤਾਬਾਂ", r"ਕਿਤਾਬ",
        r"लाइब्रेरी", r"पुस्तकालय", r"किताबें", r"किताब"
    ]),
    ("facilities", [
        r"\bsports\b", r"\bgym\b", r"\bcanteen\b",
        r"\bcafeteria\b", r"\blipton\b", r"\bblueberry\b", r"\boat\b", r"\bground\b",
        r"\bswimming pool\b", r"\bdispensary\b", r"\bhospital\b", r"\bclinic\b",
        r"\bmedical\b", r"\bdoctor\b", r"\bambulance\b", r"\batm\b", r"\bbank\b",
        r"ਕੰਟੀਨ", r"ਕੈਂਟੀਨ", r"ਸਪੋਰਟਸ", r"ਖੇਡਾਂ", r"ਜਿੰਮ", r"ਡਿਸਪੈਂਸਰੀ", r"ਹਸਪਤਾਲ", r"ਓਏਟੀ",
        r"कैंटीन", r"स्पोर्ट्स", r"खेल", r"जिम", r"डिस्पेंसरी", r"अस्पताल"
    ]),
]


def classify_knowledge_topics(query: str, history: list = None, parsed: dict = None) -> list[str]:
    """
    Identifies relevant topic keys in GNDEC knowledge base.
    Uses normalized multilingual text, direct pattern matching, parsed intent, and conversation history.
    """
    raw_lower = (query or "").lower().strip()
    norm_q = normalize_multilingual_text(query or "").lower().strip()
    matched_topics = []

    # Check parsed intent if available
    parsed_intent = (parsed or {}).get("intent")
    INTENT_MAP = {
        "hostel": "hostel",
        "attendance": "attendance",
        "fees": "fees",
        "admission": "admission",
        "timetable": "timetable",
        "department": "departments",
        "placements": "placements",
        "exams": "examinations",
        "results": "examinations",
        "syllabus": "examinations",
        "library": "library",
        "facilities": "facilities",
    }
    if parsed_intent and parsed_intent in INTENT_MAP:
        mapped = INTENT_MAP[parsed_intent]
        if mapped not in matched_topics:
            matched_topics.append(mapped)

    # 1. Match direct patterns in query (raw and normalized)
    for topic, patterns in TOPIC_PATTERNS:
        for p in patterns:
            if re.search(p, raw_lower) or re.search(p, norm_q):
                if topic not in matched_topics:
                    matched_topics.append(topic)
                break

    # 2. Contextual follow-up resolution:
    is_short_followup = len(raw_lower.split()) <= 6 or any(
        phrase in raw_lower for phrase in [
            "which one", "which ones", "what about", "is there", "are there",
            "fees kitni", "fee kitni", "warden kaun", "kaunse", "kehde", "batao",
            "ਕਿਹੜਾ", "ਕਿਹੜੀ", "ਕਿਹੜੇ"
        ]
    )

    if (not matched_topics or is_short_followup) and history:
        for turn in reversed(history[-4:]):
            prev_raw = (turn.get("text") or turn.get("content") or "").lower()
            prev_norm = normalize_multilingual_text(prev_raw).lower()
            for topic, patterns in TOPIC_PATTERNS:
                for p in patterns:
                    if re.search(p, prev_raw) or re.search(p, prev_norm):
                        if topic not in matched_topics:
                            matched_topics.append(topic)
                        break
            if matched_topics:
                break

    return matched_topics or ["departments"]


def retrieve_gndec_context(query: str, history: list = None, parsed: dict = None) -> tuple[str, str, dict]:
    """
    Retrieves rich, verified, structured GNDEC context for a student query.
    Returns (context_text, primary_link, meta_dict).
    """
    topics = classify_knowledge_topics(query, history=history, parsed=parsed)
    department = (parsed or {}).get("department")
    teacher_name = (parsed or {}).get("teacher_name")
    group = (parsed or {}).get("group")
    section = (parsed or {}).get("section")

    context_blocks = []
    primary_link = MAIN_SITE
    primary_title = "Official GNDEC Resource"
    primary_kind = "url"
    primary_label = "Open Official Resource"

    # Assemble structured knowledge
    for topic in topics:
        bundle = GNDEC_KNOWLEDGE.get(topic)
        if bundle:
            context_blocks.append(bundle["content"].strip())
            if primary_link == MAIN_SITE:
                primary_link = bundle.get("link", MAIN_SITE)
                primary_title = bundle.get("title", "Official GNDEC Resource")
                if bundle.get("pdf_link"):
                    primary_link = bundle["pdf_link"]
                    primary_kind = "pdf"
                    primary_label = "Open Official PDF"

    # Add specific department details if query references a department
    if department and department in DEPARTMENTS:
        dept_info = DEPARTMENTS[department]
        dept_text = f"""
### GNDEC Department of {dept_info.get('name', department)}
- Department Code: {department}
- Official Website: {dept_info.get('website', MAIN_SITE)}
- Timetable Page: {dept_info.get('timetable', MAIN_SITE)}
"""
        context_blocks.append(dept_text.strip())
        if "timetable" in topics or "departments" in topics:
            primary_link = dept_info.get("timetable") or dept_info.get("website") or primary_link
            primary_title = f"{department} Official Resource"

    # Add class group context if available
    if group or section:
        target = f"{group or ''} {department or ''} {section or ''}".strip()
        context_blocks.append(f"Target Class Schedule requested: {target}. Official timetable links provide the exact weekly class distribution and room numbers.")

    # Combine blocks
    combined_context = "\n\n".join(context_blocks).strip()

    meta = {
        "title": primary_title,
        "link": primary_link,
        "kind": primary_kind,
        "open_label": primary_label,
        "auto_open": False
    }

    return combined_context, primary_link, meta
