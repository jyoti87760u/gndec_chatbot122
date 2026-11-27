"""
Script to generate ultra-clean, precise, report-ready UML diagrams:
1. system_state_diagram.png
2. system_communication_diagram.png
3. system_deployment_diagram.png

Designed specifically for academic project reports:
- Pure white background (#FFFFFF)
- High contrast, legible typography (report-ready)
- Clean, uncluttered layout showing ONLY core states/messages/components
- 300 DPI publication quality
"""

import os
import shutil
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

OUT_DIR = os.path.join(os.path.dirname(__file__), "static", "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

ARTIFACT_DIR = r"C:\Users\hp\.gemini\antigravity\brain\90f41ce7-a53f-452a-a156-4f1426c29cd8"

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10


# ==============================================================================
# 1. CLEAN REPORT STATE DIAGRAM (BOTH OBJECTIVES)
# ==============================================================================
def draw_clean_state_diagram():
    fig, ax = plt.subplots(figsize=(16, 11), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis('off')

    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Main Header Banner
    header = FancyBboxPatch((0.5, 10.15), 15.0, 0.65, boxstyle="round,pad=0.08",
                            facecolor='#0F172A', edgecolor='none')
    ax.add_patch(header)
    ax.text(8.0, 10.5, "SYSTEM STATE MACHINE DIAGRAM",
            ha='center', va='center', color='#FFFFFF', fontsize=13, fontweight='bold')
    ax.text(8.0, 10.27, "GNDEC AI Helpdesk & Student Portal (Both Objectives)",
            ha='center', va='center', color='#CBD5E1', fontsize=8.5)

    # --------------------------------------------------------------------------
    # TOP SECTION: OBJECTIVE 1 - VOICE ASSISTANT
    # --------------------------------------------------------------------------
    panel1 = FancyBboxPatch((0.5, 5.5), 15.0, 4.4, boxstyle="round,pad=0.12",
                            facecolor='#F8FAFC', edgecolor='#0284C7', linewidth=1.8)
    ax.add_patch(panel1)
    ax.text(0.8, 9.55, "OBJECTIVE 1: VOICE-ENABLED AI HELPDESK ASSISTANT",
            fontsize=10.5, fontweight='bold', color='#0284C7')

    # Start Circle
    start1 = Circle((1.2, 7.5), 0.2, facecolor='#0F172A', edgecolor='#334155', linewidth=1.5)
    ax.add_patch(start1)

    # Core States
    # (name, subtitle, x, y, w, h)
    v_states = [
        ("IDLE / READY", "Awaiting Voice / Mic Input", 2.1, 6.8, 2.3, 1.4, '#E0F2FE', '#0284C7'),
        ("RECORDING", "Capturing Microphone Audio", 5.0, 8.0, 2.3, 1.3, '#FEF3C7', '#D97706'),
        ("TRANSCRIBING", "Speech-to-Text (STT)", 8.0, 8.0, 2.3, 1.3, '#FEF9C3', '#CA8A04'),
        ("NLU & RETRIEVAL", "Intent & RAG Context", 11.0, 8.0, 2.3, 1.3, '#EDE9FE', '#7C3AED'),
        ("STREAMING", "Gemini AI & TTS Playback", 11.0, 6.0, 2.3, 1.3, '#FCE7F3', '#DB2777'),
    ]

    for title, sub, x, y, w, h, bg, border in v_states:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1",
                             facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.4, title, ha='center', va='center', fontsize=9, fontweight='bold', color='#0F172A')
        ax.plot([x + 0.1, x + w - 0.1], [y + h - 0.65, y + h - 0.65], color=border, linewidth=0.8, linestyle='--')
        ax.text(x + w/2, y + 0.35, sub, ha='center', va='center', fontsize=7.5, color='#334155')

    # End Circle
    end1_out = Circle((1.2, 6.0), 0.22, facecolor='none', edgecolor='#0F172A', linewidth=1.5)
    end1_in = Circle((1.2, 6.0), 0.13, facecolor='#0F172A', edgecolor='none')
    ax.add_patch(end1_out)
    ax.add_patch(end1_in)

    # Transitions
    transitions_v = [
        ((1.4, 7.5), (2.1, 7.5), "Init"),
        ((3.25, 8.2), (5.0, 8.6), "Click Mic"),
        ((7.3, 8.6), (8.0, 8.6), "Silence Detected"),
        ((10.3, 8.6), (11.0, 8.6), "Text Ready"),
        ((12.15, 8.0), (12.15, 7.3), "Context Found"),
        ((11.0, 6.6), (4.4, 7.1), "Playback Complete"),
        ((2.8, 6.8), (1.42, 6.1), "Close"),
    ]

    for p1, p2, label in transitions_v:
        arr = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=12, color='#0284C7', linewidth=1.5)
        ax.add_patch(arr)
        mx = (p1[0] + p2[0]) / 2
        my = (p1[1] + p2[1]) / 2 + 0.18
        ax.text(mx, my, label, ha='center', va='center', fontsize=7.2, fontweight='bold', color='#0369A1',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFFFF', edgecolor='#BAE6FD', alpha=0.9))

    # Cancel loop: RECORDING -> IDLE
    arr_cancel = FancyArrowPatch((5.5, 8.0), (4.2, 7.7), arrowstyle='-|>', mutation_scale=11,
                                 color='#DC2626', linewidth=1.2, linestyle=':')
    ax.add_patch(arr_cancel)
    ax.text(5.0, 7.6, "Cancel", fontsize=6.8, color='#DC2626', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.1', facecolor='#FFFFFF', edgecolor='#FCA5A5'))

    # --------------------------------------------------------------------------
    # BOTTOM SECTION: OBJECTIVE 2 - LOST & FOUND
    # --------------------------------------------------------------------------
    panel2 = FancyBboxPatch((0.5, 0.6), 15.0, 4.6, boxstyle="round,pad=0.12",
                            facecolor='#F8FAFC', edgecolor='#16A34A', linewidth=1.8)
    ax.add_patch(panel2)
    ax.text(0.8, 4.85, "OBJECTIVE 2: STUDENT PORTAL LOST & FOUND MANAGEMENT",
            fontsize=10.5, fontweight='bold', color='#16A34A')

    # Start Circle
    start2 = Circle((1.2, 3.4), 0.2, facecolor='#0F172A', edgecolor='#334155', linewidth=1.5)
    ax.add_patch(start2)

    # Core States
    lf_states = [
        ("REPORTED", "Item Stored in DB", 2.1, 2.7, 2.3, 1.4, '#E0F2FE', '#0284C7'),
        ("MATCHING", "Similarity Score >= 65%", 5.0, 2.7, 2.3, 1.4, '#FEF3C7', '#D97706'),
        ("NOTIFIED", "In-Portal & Email Alerts", 8.0, 2.7, 2.3, 1.4, '#EDE9FE', '#7C3AED'),
        ("VERIFIED", "Admin Match Approval", 11.0, 2.7, 2.3, 1.4, '#DCFCE7', '#16A34A'),
        ("COLLECTION READY", "Desk Assigned for Pickup", 11.0, 0.9, 2.3, 1.3, '#FCE7F3', '#DB2777'),
        ("RESOLVED", "Claimed with Student ID", 6.5, 0.9, 2.3, 1.3, '#D1FAE5', '#059669'),
    ]

    for title, sub, x, y, w, h, bg, border in lf_states:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1",
                             facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.4, title, ha='center', va='center', fontsize=8.8, fontweight='bold', color='#0F172A')
        ax.plot([x + 0.1, x + w - 0.1], [y + h - 0.65, y + h - 0.65], color=border, linewidth=0.8, linestyle='--')
        ax.text(x + w/2, y + 0.35, sub, ha='center', va='center', fontsize=7.5, color='#334155')

    # End Circle
    end2_out = Circle((2.1, 1.55), 0.22, facecolor='none', edgecolor='#0F172A', linewidth=1.5)
    end2_in = Circle((2.1, 1.55), 0.13, facecolor='#0F172A', edgecolor='none')
    ax.add_patch(end2_out)
    ax.add_patch(end2_in)
    ax.text(2.1, 1.1, "Archived", ha='center', va='top', fontsize=7.5, color='#475569')

    # Transitions
    transitions_lf = [
        ((1.4, 3.4), (2.1, 3.4), "Submit"),
        ((4.4, 3.4), (5.0, 3.4), "Run Matcher"),
        ((7.3, 3.4), (8.0, 3.4), "Score >= 65%"),
        ((10.3, 3.4), (11.0, 3.4), "Admin Review"),
        ((12.15, 2.7), (12.15, 2.2), "Assign Desk"),
        ((11.0, 1.55), (8.8, 1.55), "Handover at Desk"),
        ((6.5, 1.55), (2.32, 1.55), "Close & Archive"),
    ]

    for p1, p2, label in transitions_lf:
        arr = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=12, color='#16A34A', linewidth=1.5)
        ax.add_patch(arr)
        mx = (p1[0] + p2[0]) / 2
        my = (p1[1] + p2[1]) / 2 + 0.18
        ax.text(mx, my, label, ha='center', va='center', fontsize=7.2, fontweight='bold', color='#15803D',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFFFF', edgecolor='#BBF7D0', alpha=0.9))

    # Cross-System Link
    bridge = FancyArrowPatch((3.25, 6.8), (3.25, 4.1), arrowstyle='-|>', mutation_scale=12,
                             color='#7C3AED', linewidth=1.6, linestyle=':')
    ax.add_patch(bridge)
    ax.text(3.3, 5.2, "Student navigates to Lost & Found", fontsize=7.0, fontweight='bold', color='#6D28D9',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFFFF', edgecolor='#DDD6FE'))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "system_state_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close(fig)
    print(f"Generated clean: {out_path}")
    return out_path


# ==============================================================================
# 2. CLEAN REPORT COMMUNICATION DIAGRAM (BOTH OBJECTIVES)
# ==============================================================================
def draw_clean_communication_diagram():
    fig, ax = plt.subplots(figsize=(16, 11), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis('off')

    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Header
    header = FancyBboxPatch((0.5, 10.15), 15.0, 0.65, boxstyle="round,pad=0.08",
                            facecolor='#0F172A', edgecolor='none')
    ax.add_patch(header)
    ax.text(8.0, 10.5, "SYSTEM COMMUNICATION DIAGRAM",
            ha='center', va='center', color='#FFFFFF', fontsize=13, fontweight='bold')
    ax.text(8.0, 10.27, "Numbered Interaction Sequence for Voice Assistant [1.x] and Lost & Found [2.x]",
            ha='center', va='center', color='#CBD5E1', fontsize=8.5)

    # Core Objects
    objects = {
        'student': (":StudentUser", "<<actor>>", 1.0, 6.8, 2.2, 1.2, '#F1F5F9', '#475569'),
        'ui': (":Frontend_UI", "<<boundary>>\nWeb Audio & Portal", 4.2, 6.8, 2.5, 1.3, '#E0F2FE', '#0284C7'),
        'backend': (":FlaskServer", "<<control>>\nRouter & Controller", 8.2, 6.8, 2.5, 1.3, '#FEF3C7', '#D97706'),
        'nlu': (":NLU_Parser", "<<entity>>\nIntent & Entity Router", 8.2, 9.2, 2.5, 1.1, '#EDE9FE', '#7C3AED'),
        'rag': (":RAG_Resolver", "<<entity>>\nKB & Timetable Engine", 12.3, 9.2, 2.6, 1.1, '#DCFCE7', '#16A34A'),
        'gemini': (":Gemini_LLM", "<<external service>>\nGoogle GenAI", 12.3, 6.8, 2.6, 1.2, '#FEE2E2', '#DC2626'),
        'matcher': (":MatchingEngine", "<<entity>>\nSimilarity Scorer", 8.2, 4.3, 2.5, 1.1, '#FEF3C7', '#D97706'),
        'db': (":JSON_Database", "<<database>>\nReports & Users Store", 12.3, 4.3, 2.6, 1.2, '#F1F5F9', '#64748B'),
        'admin': (":DepartmentAdmin", "<<actor>>", 8.2, 1.8, 2.5, 1.2, '#FEE2E2', '#DC2626'),
        'notif': (":NotificationService", "<<service>>\nIn-Portal & Email", 12.3, 1.8, 2.6, 1.2, '#FCE7F3', '#DB2777'),
    }

    for key, (title, st, x, y, w, h, bg, border) in objects.items():
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                             facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.32, title, ha='center', va='center', fontsize=8.8, fontweight='bold', color='#0F172A')
        ax.text(x + w/2, y + 0.32, st, ha='center', va='center', fontsize=7.2, color='#475569', linespacing=1.1)

    # --------------------------------------------------------------------------
    # LINKS & MESSAGES
    # --------------------------------------------------------------------------
    # Link: Student <-> UI
    ax.plot([3.2, 4.2], [7.4, 7.4], color='#334155', linewidth=1.8)
    ax.text(3.7, 7.6, "1.1: speakQuery() ▶\n2.1: submitReport() ▶", ha='center', fontsize=7.0, fontweight='bold', color='#0284C7')

    # Link: UI <-> Backend
    ax.plot([6.7, 8.2], [7.4, 7.4], color='#334155', linewidth=1.8)
    ax.text(7.45, 7.6, "1.2: postAudioStream() ▶\n2.2: postReportData() ▶\n◀ 1.6: streamSSEAudio()",
            ha='center', fontsize=7.0, fontweight='bold', color='#D97706')

    # Link: Backend <-> NLU
    ax.plot([9.45, 9.45], [8.1, 9.2], color='#334155', linewidth=1.8)
    ax.text(9.55, 8.65, "1.3: parseQuery() ▲", ha='left', fontsize=7.0, fontweight='bold', color='#7C3AED')

    # Link: NLU <-> RAG
    ax.plot([10.7, 12.3], [9.7, 9.7], color='#334155', linewidth=1.8)
    ax.text(11.5, 9.9, "1.4: resolveContext() ▶", ha='center', fontsize=7.0, fontweight='bold', color='#16A34A')

    # Link: Backend <-> Gemini
    ax.plot([10.7, 12.3], [7.4, 7.4], color='#334155', linewidth=1.8)
    ax.text(11.5, 7.6, "1.5: promptLLM() ▶", ha='center', fontsize=7.0, fontweight='bold', color='#DC2626')

    # Link: Backend <-> Matcher
    ax.plot([9.45, 9.45], [6.8, 5.4], color='#334155', linewidth=1.8)
    ax.text(9.55, 6.1, "2.3: triggerMatch() ▼", ha='left', fontsize=7.0, fontweight='bold', color='#D97706')

    # Link: Matcher <-> DB
    ax.plot([10.7, 12.3], [4.9, 4.9], color='#334155', linewidth=1.8)
    ax.text(11.5, 5.1, "2.4: queryReports() ▶", ha='center', fontsize=7.0, fontweight='bold', color='#475569')

    # Link: Matcher <-> Notif
    ax.plot([10.7, 12.5], [4.4, 2.7], color='#334155', linewidth=1.8)
    ax.text(11.2, 3.5, "2.5: matchAlert() ▶", ha='center', fontsize=7.0, fontweight='bold', color='#DB2777')

    # Link: Admin <-> Backend
    ax.plot([8.7, 8.7], [3.0, 6.8], color='#DC2626', linewidth=1.8, linestyle='--')
    ax.text(8.6, 3.6, "2.6: verifyMatch() ▲\n2.7: setReadyDesk() ▲", ha='right', fontsize=7.0, fontweight='bold', color='#DC2626')

    # Clean Legend
    leg = FancyBboxPatch((0.5, 0.8), 6.0, 1.4, boxstyle="round,pad=0.1",
                         facecolor='#F8FAFC', edgecolor='#94A3B8', linestyle=':')
    ax.add_patch(leg)
    ax.text(3.5, 1.9, "Report Message Key", ha='center', fontsize=8.0, fontweight='bold', color='#0F172A')
    ax.text(3.5, 1.3, "• Blue Sequence [1.x]: Objective 1 Voice Assistant Interaction\n• Orange/Green Sequence [2.x]: Objective 2 Lost & Found Pipeline\n• Red Sequence: Administrative Match Verification & Desk Assignment",
            ha='center', fontsize=6.8, color='#334155')

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "system_communication_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close(fig)
    print(f"Generated clean: {out_path}")
    return out_path


# ==============================================================================
# 3. CLEAN REPORT DEPLOYMENT DIAGRAM (BOTH OBJECTIVES)
# ==============================================================================
def draw_clean_deployment_diagram():
    fig, ax = plt.subplots(figsize=(16, 11), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis('off')

    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')

    # Header
    header = FancyBboxPatch((0.5, 10.15), 15.0, 0.65, boxstyle="round,pad=0.08",
                            facecolor='#0F172A', edgecolor='none')
    ax.add_patch(header)
    ax.text(8.0, 10.5, "SYSTEM DEPLOYMENT DIAGRAM",
            ha='center', va='center', color='#FFFFFF', fontsize=13, fontweight='bold')
    ax.text(8.0, 10.27, "3-Tier Node Topology & Component Distribution for Both Objectives",
            ha='center', va='center', color='#CBD5E1', fontsize=8.5)

    # --------------------------------------------------------------------------
    # TIER 1: CLIENT TIER
    # --------------------------------------------------------------------------
    t1 = FancyBboxPatch((0.6, 1.0), 4.3, 8.8, boxstyle="round,pad=0.15",
                        facecolor='#F8FAFC', edgecolor='#0284C7', linewidth=2.0)
    ax.add_patch(t1)
    ax.text(2.75, 9.4, "<<device>>\nClient Presentation Tier", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0369A1')
    ax.text(2.75, 8.8, "[Student & Staff Devices]", ha='center', va='center', fontsize=7.8, color='#0284C7')

    t1_comps = [
        ("<<device>> Student Browser", "Chrome / Edge / Firefox (Mobile/PC)", 0.9, 7.2, 3.7, 1.2, '#E0F2FE'),
        ("<<artifact>> Voice Assistant UI", "script.js (Audio Stream) + three.js (3D Orb)", 1.1, 5.7, 3.3, 1.2, '#BAE6FD'),
        ("<<artifact>> Student Portal SPA", "student_portal.html + style.css", 1.1, 4.3, 3.3, 1.1, '#BAE6FD'),
        ("<<device>> Admin Workstation", "Campus Security Desk Terminal", 0.9, 2.7, 3.7, 1.2, '#E0F2FE'),
        ("<<artifact>> Admin Console", "admin_panel.html (Match Verifier)", 1.1, 1.4, 3.3, 1.0, '#BAE6FD'),
    ]
    for title, desc, x, y, w, h, bg in t1_comps:
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.06", facecolor=bg, edgecolor='#0284C7', linewidth=1.2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#0C4A6E')
        ax.text(x + w/2, y + 0.3, desc, ha='center', va='center', fontsize=7.0, color='#0369A1')

    # --------------------------------------------------------------------------
    # TIER 2: APPLICATION SERVER TIER
    # --------------------------------------------------------------------------
    t2 = FancyBboxPatch((5.8, 1.0), 4.7, 8.8, boxstyle="round,pad=0.15",
                        facecolor='#FFFBEB', edgecolor='#D97706', linewidth=2.0)
    ax.add_patch(t2)
    ax.text(8.15, 9.4, "<<device>>\nGNDEC Application Server", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#B45309')
    ax.text(8.15, 8.8, "[Python WSGI / Flask Host]", ha='center', va='center', fontsize=7.8, color='#D97706')

    t2_comps = [
        ("<<runtime>> Python 3.14 Runtime", "Flask Web Framework Controller", 6.1, 7.3, 4.1, 1.1, '#FEF3C7'),
        ("<<component>> Voice Assistant Engine", "• response_engine.py (Gemini & Fallback)\n• resolver.py (RAG Context Retriever)\n• speech_engine.py (Streaming Audio)", 6.1, 5.0, 4.1, 2.0, '#FDE68A'),
        ("<<component>> Lost & Found Engine", "• lost_found_engine.py (Similarity Matcher)\n• auth_engine.py (Scrypt Password Hashing)\n• app.py REST Endpoints", 6.1, 2.7, 4.1, 2.0, '#FDE68A'),
        ("<<service>> Real-Time Dispatcher", "SSE Text/Audio Stream & In-Portal Alerts", 6.1, 1.3, 4.1, 1.1, '#FEF3C7'),
    ]
    for title, desc, x, y, w, h, bg in t2_comps:
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.06", facecolor=bg, edgecolor='#D97706', linewidth=1.2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.32, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#78350F')
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center', fontsize=7.0, color='#B45309', linespacing=1.15)

    # --------------------------------------------------------------------------
    # TIER 3: STORAGE & CLOUD SERVICES TIER
    # --------------------------------------------------------------------------
    t3 = FancyBboxPatch((11.4, 1.0), 4.0, 8.8, boxstyle="round,pad=0.15",
                        facecolor='#FDF2F8', edgecolor='#DB2777', linewidth=2.0)
    ax.add_patch(t3)
    ax.text(13.4, 9.4, "<<infrastructure>>\nStorage & Cloud Services", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#9D174D')
    ax.text(13.4, 8.8, "[Database Tier & External APIs]", ha='center', va='center', fontsize=7.8, color='#DB2777')

    t3_comps = [
        ("<<database>> JSON Document Store", "• lost_found_reports.json\n• users.json (Hashed)\n• student_notifications.json", 11.7, 6.7, 3.4, 1.7, '#FCE7F3'),
        ("<<cloud>> Google GenAI Platform", "Gemini 2.5 Flash API\n(HTTPS TLS 1.3 REST)", 11.7, 4.8, 3.4, 1.6, '#FCE7F3'),
        ("<<cloud>> Edge Neural TTS", "Cloud Multilingual Speech Service", 11.7, 3.1, 3.4, 1.4, '#FCE7F3'),
        ("<<gateway>> Campus SMTP Server", "Port 587 TLS Mail Delivery", 11.7, 1.4, 3.4, 1.4, '#FCE7F3'),
    ]
    for title, desc, x, y, w, h, bg in t3_comps:
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.06", facecolor=bg, edgecolor='#DB2777', linewidth=1.2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.32, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#831843')
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center', fontsize=7.0, color='#9D174D', linespacing=1.15)

    # Connections
    ax.plot([4.9, 5.8], [5.5, 5.5], color='#1E293B', linewidth=2.0)
    ax.text(5.35, 5.8, "HTTPS / TLS\n(REST & SSE)", ha='center', va='bottom', fontsize=6.8, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFFFF', edgecolor='#94A3B8'))

    ax.plot([10.5, 11.4], [5.5, 5.5], color='#1E293B', linewidth=2.0)
    ax.text(10.95, 5.8, "Encrypted APIs\n& SMTP TLS", ha='center', va='bottom', fontsize=6.8, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFFFF', edgecolor='#94A3B8'))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "system_deployment_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor='#FFFFFF')
    plt.close(fig)
    print(f"Generated clean: {out_path}")
    return out_path


def main():
    print("Generating Clean Report-Ready Diagrams...")
    paths = [
        draw_clean_state_diagram(),
        draw_clean_communication_diagram(),
        draw_clean_deployment_diagram(),
    ]

    print("Copying to artifact directory...")
    for p in paths:
        dest = os.path.join(ARTIFACT_DIR, os.path.basename(p))
        shutil.copy2(p, dest)
        print(f"Copied: {dest}")

    print("Regenerating HTML viewer...")
    import create_viewer
    # create_viewer will run if imported or we can execute it

if __name__ == "__main__":
    main()
