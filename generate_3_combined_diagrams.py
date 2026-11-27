"""
Script to generate 3 combined publication-quality UML diagrams:
1. system_state_diagram.png (Voice Assistant & Lost & Found)
2. system_communication_diagram.png (Voice Assistant & Lost & Found)
3. system_deployment_diagram.png (Voice Assistant & Lost & Found)

Saves directly to static/diagrams/ and artifact directory.
"""

import os
import shutil
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

OUT_DIR = os.path.join(os.path.dirname(__file__), "static", "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

ARTIFACT_DIR = r"C:\Users\hp\.gemini\antigravity\brain\90f41ce7-a53f-452a-a156-4f1426c29cd8"

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 9.5


# ==============================================================================
# DIAGRAM 1: COMBINED STATE DIAGRAM (BOTH OBJECTIVES)
# ==============================================================================
def draw_combined_state_diagram():
    fig, ax = plt.subplots(figsize=(18, 12), dpi=300)
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 12)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    # Main Header
    main_banner = FancyBboxPatch((0.5, 11.1), 17.0, 0.7, boxstyle="round,pad=0.1",
                                 facecolor='#0F172A', edgecolor='none')
    ax.add_patch(main_banner)
    ax.text(9.0, 11.45, "INTEGRATED SYSTEM STATE DIAGRAM",
            ha='center', va='center', color='white', fontsize=14, fontweight='bold')
    ax.text(9.0, 11.22, "Objective 1: Voice-Enabled AI Helpdesk Assistant  |  Objective 2: Student Portal Lost & Found Management",
            ha='center', va='center', color='#94A3B8', fontsize=8.5)

    # -------------------------------------------------------------------------
    # SECTION 1: VOICE ASSISTANT STATE MACHINE (TOP HALF)
    # -------------------------------------------------------------------------
    sec1_frame = FancyBboxPatch((0.5, 6.0), 17.0, 4.9, boxstyle="round,pad=0.15",
                                facecolor='#F0F9FF', edgecolor='#0284C7', linewidth=2.0)
    ax.add_patch(sec1_frame)
    ax.text(0.9, 10.55, "OBJECTIVE 1: VOICE-ENABLED AI HELPDESK ASSISTANT STATE MACHINE",
            fontsize=10.5, fontweight='bold', color='#0369A1')

    # Voice Start
    v_start = Circle((1.4, 8.4), 0.22, facecolor='#0F172A', edgecolor='#334155', linewidth=2)
    ax.add_patch(v_start)
    ax.text(1.4, 7.95, "Start", ha='center', va='top', fontsize=8.5, fontweight='bold', color='#334155')

    # Voice States
    v_states = [
        ("IDLE / READY", "Awaiting Voice Activation\nor Mic Button Click", 2.3, 7.7, 2.3, 1.4, '#E0F2FE', '#0284C7'),
        ("LISTENING & CAPTURING", "Web Audio API Streaming\nBuffer Microphone Audio", 5.3, 9.1, 2.5, 1.4, '#FEF3C7', '#D97706'),
        ("TRANSCRIBING (STT)", "Speech-to-Text Pipeline\nConvert Audio to Text", 8.6, 9.1, 2.5, 1.4, '#FEF9C3', '#CA8A04'),
        ("PARSING & CLASSIFYING", "NLU Intent Recognition\nEntity Matching (Dept/Sec)", 11.9, 9.1, 2.6, 1.4, '#EDE9FE', '#7C3AED'),
        ("RAG KNOWLEDGE RESOLUTION", "Official Context Retrieval\nLeadership / Scraped Portals", 14.7, 7.3, 2.5, 1.4, '#DCFCE7', '#16A34A'),
        ("STREAMING & PLAYBACK", "Gemini Token Streaming +\nEdge-TTS Audio & 3D Orb", 9.8, 6.4, 2.8, 1.4, '#FCE7F3', '#DB2777'),
    ]

    for title, desc, x, y, w, h, bg, border in v_states:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.12",
                             facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.32, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#0F172A')
        ax.plot([x + 0.12, x + w - 0.12], [y + h - 0.52, y + h - 0.52], color=border, linewidth=0.8, linestyle='--')
        ax.text(x + w/2, y + 0.32, desc, ha='center', va='center', fontsize=7.2, color='#334155', linespacing=1.15)

    # Voice End
    v_end_outer = Circle((1.4, 6.7), 0.24, facecolor='none', edgecolor='#0F172A', linewidth=2)
    v_end_inner = Circle((1.4, 6.7), 0.14, facecolor='#0F172A', edgecolor='none')
    ax.add_patch(v_end_outer)
    ax.add_patch(v_end_inner)
    ax.text(1.4, 6.3, "End Session", ha='center', va='top', fontsize=8.0, fontweight='bold', color='#334155')

    # Voice Transitions
    v_trans = [
        ((1.62, 8.4), (2.3, 8.4), "System Init"),
        ((3.7, 9.1), (5.3, 9.8), "Click Mic /\nVoice Detected"),
        ((7.8, 9.8), (8.6, 9.8), "Speech Silence\nDetected"),
        ((11.1, 9.8), (11.9, 9.8), "Text Transcript\nReady"),
        ((13.5, 9.1), (15.0, 8.7), "Entities\nResolved"),
        ((15.0, 7.3), (12.6, 7.0), "Institutional\nContext Found"),
        ((9.8, 7.1), (4.6, 8.0), "Audio Playback Completed /\nResponse Displayed"),
        ((2.8, 7.7), (1.64, 6.85), "Close / Logout"),
    ]
    for p1, p2, label in v_trans:
        arrow = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=14, color='#0284C7', linewidth=1.5)
        ax.add_patch(arrow)
        mx = (p1[0] + p2[0]) / 2
        my = (p1[1] + p2[1]) / 2 + 0.18
        ax.text(mx, my, label, ha='center', va='center', fontsize=6.8, fontweight='bold', color='#0369A1',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#EFF6FF', edgecolor='#93C5FD', alpha=0.9))

    # Cross-System Bridge: Student navigates to Lost & Found
    bridge_arrow = FancyArrowPatch((4.0, 7.7), (4.0, 5.7), arrowstyle='-|>', mutation_scale=14,
                                  color='#7C3AED', linewidth=2, linestyle=':')
    ax.add_patch(bridge_arrow)
    ax.text(4.0, 5.85, "Cross-Navigation: Student Opens Lost & Found Portal",
            ha='center', va='center', fontsize=7.5, fontweight='bold', color='#6D28D9',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#F5F3FF', edgecolor='#C4B5FD', alpha=0.95))

    # -------------------------------------------------------------------------
    # SECTION 2: LOST & FOUND STATE MACHINE (BOTTOM HALF)
    # -------------------------------------------------------------------------
    sec2_frame = FancyBboxPatch((0.5, 0.6), 17.0, 5.1, boxstyle="round,pad=0.15",
                                facecolor='#F0FDF4', edgecolor='#16A34A', linewidth=2.0)
    ax.add_patch(sec2_frame)
    ax.text(0.9, 5.35, "OBJECTIVE 2: STUDENT PORTAL LOST & FOUND MANAGEMENT STATE MACHINE",
            fontsize=10.5, fontweight='bold', color='#15803D')

    # LF Start
    lf_start = Circle((1.4, 3.8), 0.22, facecolor='#0F172A', edgecolor='#334155', linewidth=2)
    ax.add_patch(lf_start)
    ax.text(1.4, 3.35, "Item Event", ha='center', va='top', fontsize=8.5, fontweight='bold', color='#334155')

    # LF States
    lf_states = [
        ("REPORTED", "Student submits Lost/Found\nReport stored (status='Reported')", 2.3, 3.1, 2.5, 1.4, '#E0F2FE', '#0284C7'),
        ("MATCHING", "Automated similarity engine\nScans title, category, location", 5.7, 3.1, 2.5, 1.4, '#FEF3C7', '#D97706'),
        ("NOTIFIED", "In-Portal and email alerts\nsent to both students", 9.1, 3.1, 2.5, 1.4, '#EDE9FE', '#7C3AED'),
        ("MATCH_VERIFIED", "Admin reviews evidence\nApproves legitimate match", 12.5, 3.1, 2.5, 1.4, '#DCFCE7', '#16A34A'),
        ("READY_FOR_COLLECTION", "Collection desk assigned\nSecurity instructions issued", 12.5, 1.0, 2.6, 1.4, '#FCE7F3', '#DB2777'),
        ("RESOLVED / COLLECTED", "Handover completed at desk\nAudit record finalized", 7.0, 1.0, 2.6, 1.4, '#D1FAE5', '#059669'),
    ]

    for title, desc, x, y, w, h, bg, border in lf_states:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.12",
                             facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.32, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#0F172A')
        ax.plot([x + 0.12, x + w - 0.12], [y + h - 0.52, y + h - 0.52], color=border, linewidth=0.8, linestyle='--')
        ax.text(x + w/2, y + 0.32, desc, ha='center', va='center', fontsize=7.2, color='#334155', linespacing=1.15)

    # LF End
    lf_end_outer = Circle((2.4, 1.7), 0.24, facecolor='none', edgecolor='#0F172A', linewidth=2)
    lf_end_inner = Circle((2.4, 1.7), 0.14, facecolor='#0F172A', edgecolor='none')
    ax.add_patch(lf_end_outer)
    ax.add_patch(lf_end_inner)
    ax.text(2.4, 1.25, "Archived\nRecord", ha='center', va='top', fontsize=8.0, fontweight='bold', color='#334155')

    # LF Transitions
    lf_trans = [
        ((1.62, 3.8), (2.3, 3.8), "Submit Report"),
        ((4.8, 3.8), (5.7, 3.8), "Trigger Automated\nMatching"),
        ((8.2, 3.8), (9.1, 3.8), "Similarity Score\n>= 65%"),
        ((11.6, 3.8), (12.5, 3.8), "Admin Confirms\nMatch in Panel"),
        ((13.7, 3.1), (13.7, 2.4), "Assign Counter\n& Instructions"),
        ((12.5, 1.7), (9.6, 1.7), "Student Presents ID\n& Claims Item"),
        ((7.0, 1.7), (2.64, 1.7), "30-Day Retention\nArchive"),
    ]
    for p1, p2, label in lf_trans:
        arrow = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=14, color='#16A34A', linewidth=1.5)
        ax.add_patch(arrow)
        mx = (p1[0] + p2[0]) / 2
        my = (p1[1] + p2[1]) / 2 + 0.2
        ax.text(mx, my, label, ha='center', va='center', fontsize=6.8, fontweight='bold', color='#15803D',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#F0FDF4', edgecolor='#86EFAC', alpha=0.9))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "system_state_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# DIAGRAM 2: COMBINED COMMUNICATION DIAGRAM (BOTH OBJECTIVES)
# ==============================================================================
def draw_combined_communication_diagram():
    fig, ax = plt.subplots(figsize=(19, 12), dpi=300)
    ax.set_xlim(0, 19)
    ax.set_ylim(0, 12)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    # Title
    main_banner = FancyBboxPatch((0.5, 11.1), 18.0, 0.7, boxstyle="round,pad=0.1",
                                 facecolor='#0F172A', edgecolor='none')
    ax.add_patch(main_banner)
    ax.text(9.5, 11.45, "INTEGRATED SYSTEM COMMUNICATION DIAGRAM",
            ha='center', va='center', color='white', fontsize=14, fontweight='bold')
    ax.text(9.5, 11.22, "Showing Runtime Object Collaboration & Numbered Message Exchange for Voice Assistant [1.x] and Lost & Found [2.x]",
            ha='center', va='center', color='#94A3B8', fontsize=8.5)

    # Nodes (Unified Collaboration Topology)
    nodes = {
        # Actors
        'student': (":StudentUser", "<<actor>>\nVoice & Lost Item", 1.0, 7.8, 2.4, 1.3, '#E2E8F0', '#475569'),
        'finder': (":StudentFinder", "<<actor>>\nFound Item Finder", 1.0, 2.5, 2.4, 1.3, '#E2E8F0', '#475569'),
        'admin': (":DepartmentAdmin", "<<actor>>\nSecurity / Desk Officer", 9.5, 0.5, 2.6, 1.3, '#FEE2E2', '#DC2626'),

        # Boundaries
        'voice_ui': (":VoiceAssistantUI", "<<boundary>>\nWeb Audio & 3D Orb", 4.4, 8.8, 2.6, 1.3, '#E0F2FE', '#0284C7'),
        'portal_ui': (":StudentPortalUI", "<<boundary>>\nDashboard, Forms, Alerts", 4.4, 5.0, 2.6, 1.3, '#DCFCE7', '#16A34A'),

        # Controllers
        'flask': (":FlaskServerRouter", "<<control>>\nREST & SSE Endpoints", 9.5, 6.8, 2.7, 1.4, '#FEF3C7', '#D97706'),
        'auth': (":AuthEngine", "<<control>>\nScrypt Hashing & Role Control", 9.5, 9.3, 2.7, 1.2, '#EDE9FE', '#7C3AED'),

        # AI & Domain Entities
        'parser': (":QueryParser", "<<entity>>\nNLU & Entity Classifier", 14.5, 9.8, 2.7, 1.2, '#EDE9FE', '#7C3AED'),
        'resolver': (":OfficialResolver", "<<entity>>\nRAG Knowledge & Timetable", 15.0, 7.8, 2.8, 1.3, '#DCFCE7', '#16A34A'),
        'gemini': (":GeminiEngine", "<<external service>>\nGoogle GenAI LLM", 15.0, 5.8, 2.8, 1.2, '#FEE2E2', '#DC2626'),
        'tts': (":SpeechSynthesizer", "<<service>>\nEdge-TTS Audio Streamer", 15.0, 3.8, 2.8, 1.2, '#FCE7F3', '#DB2777'),
        'matcher': (":MatchingEngine", "<<entity>>\nSimilarity Jaccard / Cosine", 5.0, 1.8, 2.7, 1.3, '#FEF3C7', '#D97706'),

        # Storage & Notification
        'notif': (":NotificationService", "<<service>>\nIn-Portal & SMTP Outbox", 14.5, 1.8, 2.8, 1.3, '#FCE7F3', '#DB2777'),
        'db': (":StorageDatabases", "<<database>>\nJSON Stores & Cache", 9.5, 3.8, 2.7, 1.3, '#F1F5F9', '#64748B'),
    }

    for key, (title, st, x, y, w, h, bg, border) in nodes.items():
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", facecolor=bg, edgecolor=border, linewidth=2.0)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.32, title, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#0F172A')
        ax.text(x + w/2, y + 0.32, st, ha='center', va='center', fontsize=7.2, color='#475569', linespacing=1.1)

    # -------------------------------------------------------------------------
    # COMMUNICATION LINKS & NUMBERED MESSAGES
    # -------------------------------------------------------------------------
    # 1. Voice Flow (Prefix [1.x] in Blue)
    # Student <-> Voice UI
    ax.plot([3.4, 4.4], [8.8, 9.3], color='#0284C7', linewidth=2)
    ax.annotate("1.1: speakQuery() ▶\n◀ 1.13: render3DOrbAndPlayAudio()", xy=(3.8, 9.4), ha='center', fontsize=6.8,
                fontweight='bold', color='#0369A1')

    # Voice UI <-> Flask
    ax.plot([7.0, 9.5], [9.3, 7.8], color='#0284C7', linewidth=2)
    ax.annotate("1.2: postStreamQuery(audio) ▶\n◀ 1.11: streamSSEChunks(token, audio)", xy=(8.1, 8.9), ha='center', fontsize=6.8,
                fontweight='bold', color='#0369A1')

    # Flask <-> Parser
    ax.plot([12.2, 14.5], [7.8, 10.0], color='#0284C7', linewidth=2)
    ax.annotate("1.3: parseQuery() ▶\n◀ 1.4: parsedTokens(dept, intent)", xy=(13.6, 9.3), ha='center', fontsize=6.8,
                fontweight='bold', color='#0369A1')

    # Flask <-> Resolver
    ax.plot([12.2, 15.0], [7.5, 8.2], color='#0284C7', linewidth=2)
    ax.annotate("1.5: resolveOfficialData() ▶\n◀ 1.6: verifiedContext(HOD/TT)", xy=(13.8, 7.5), ha='center', fontsize=6.8,
                fontweight='bold', color='#0369A1')

    # Flask <-> Gemini
    ax.plot([12.2, 15.0], [7.1, 6.4], color='#0284C7', linewidth=2)
    ax.annotate("1.7: promptGeminiStream() ▶\n◀ 1.8: yieldTextTokens()", xy=(13.8, 6.55), ha='center', fontsize=6.8,
                fontweight='bold', color='#0369A1')

    # Flask <-> TTS
    ax.plot([12.2, 15.0], [6.8, 4.5], color='#0284C7', linewidth=2)
    ax.annotate("1.9: synthesizeSentence() ▶\n◀ 1.10: returnAudioBuffer()", xy=(13.4, 5.3), ha='center', fontsize=6.8,
                fontweight='bold', color='#0369A1')

    # 2. Lost & Found Flow (Prefix [2.x] in Green)
    # Student / Finder <-> Portal UI
    ax.plot([3.4, 4.4], [8.0, 5.8], color='#16A34A', linewidth=2)
    ax.annotate("2.1: submitLostReport(data) ▶", xy=(3.3, 7.0), ha='center', fontsize=6.8, fontweight='bold', color='#15803D')

    ax.plot([3.4, 4.4], [3.2, 5.2], color='#16A34A', linewidth=2)
    ax.annotate("2.3: submitFoundReport(data) ▶", xy=(3.3, 4.2), ha='center', fontsize=6.8, fontweight='bold', color='#15803D')

    # Portal UI <-> Auth
    ax.plot([6.5, 9.5], [6.0, 9.5], color='#16A34A', linewidth=1.8, linestyle='--')
    ax.annotate("2.2: validateSession(token) ▶", xy=(7.5, 8.0), ha='center', fontsize=6.8, fontweight='bold', color='#6D28D9')

    # Portal UI <-> Flask
    ax.plot([7.0, 9.5], [5.6, 6.9], color='#16A34A', linewidth=2)
    ax.annotate("2.4: postReport() ▶\n◀ 2.12: reportCreated(201)", xy=(8.0, 6.0), ha='center', fontsize=6.8, fontweight='bold', color='#15803D')

    # Flask <-> DB
    ax.plot([10.8, 10.8], [6.8, 5.1], color='#16A34A', linewidth=2)
    ax.annotate("2.5: insertReport() ▼\n▲ 2.6: recordSaved", xy=(11.9, 5.9), ha='left', fontsize=6.8, fontweight='bold', color='#15803D')

    # Flask <-> Matcher
    ax.plot([9.5, 7.7], [6.8, 2.8], color='#16A34A', linewidth=2)
    ax.annotate("2.7: runMatchingAlgorithm() ▼\n▲ 2.8: matchCandidateFound(score >= 65%)", xy=(7.5, 4.3), ha='center', fontsize=6.8, fontweight='bold', color='#15803D')

    # Matcher <-> Notif
    ax.plot([7.7, 14.5], [2.2, 2.2], color='#16A34A', linewidth=2)
    ax.annotate("2.9: dispatchMatchAlerts(studentA, studentB) ▶", xy=(11.0, 2.45), ha='center', fontsize=6.8, fontweight='bold', color='#15803D')

    # Admin <-> Flask
    ax.plot([10.8, 10.8], [1.8, 6.8], color='#DC2626', linewidth=2)
    ax.annotate("2.10: verifyMatchAndApprove() ▲\n2.11: setReadyForCollection(desk, instructions) ▲", xy=(10.9, 3.0), ha='left', fontsize=6.8, fontweight='bold', color='#DC2626')

    # Note / Legend
    leg = FancyBboxPatch((0.5, 0.4), 6.5, 1.4, boxstyle="round,pad=0.1",
                         facecolor='#F1F5F9', edgecolor='#94A3B8', linestyle=':')
    ax.add_patch(leg)
    ax.text(3.75, 1.5, "Message Trace Key & Standards", ha='center', fontsize=8.0, fontweight='bold', color='#0F172A')
    ax.text(3.75, 0.95, "• Blue Callouts [1.1 - 1.13]: Objective 1 Voice-Enabled AI Helpdesk Flow\n• Green Callouts [2.1 - 2.12]: Objective 2 Lost & Found Lifecycle Flow\n• Red Callouts: Department Admin Approval & Collection Routing Flow",
            ha='center', fontsize=6.8, color='#334155')

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "system_communication_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# DIAGRAM 3: COMBINED DEPLOYMENT DIAGRAM (BOTH OBJECTIVES)
# ==============================================================================
def draw_combined_deployment_diagram():
    fig, ax = plt.subplots(figsize=(19, 12), dpi=300)
    ax.set_xlim(0, 19)
    ax.set_ylim(0, 12)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    main_banner = FancyBboxPatch((0.5, 11.1), 18.0, 0.7, boxstyle="round,pad=0.1",
                                 facecolor='#0F172A', edgecolor='none')
    ax.add_patch(main_banner)
    ax.text(9.5, 11.45, "INTEGRATED SYSTEM DEPLOYMENT DIAGRAM",
            ha='center', va='center', color='white', fontsize=14, fontweight='bold')
    ax.text(9.5, 11.22, "Three-Tier Physical Architecture, Network Topologies, and Node Configurations for Both Objectives",
            ha='center', va='center', color='#94A3B8', fontsize=8.5)

    # -------------------------------------------------------------------------
    # TIER 1: CLIENT TERMINALS
    # -------------------------------------------------------------------------
    tier1 = FancyBboxPatch((0.6, 0.8), 4.8, 9.8, boxstyle="round,pad=0.15",
                           facecolor='#F0F9FF', edgecolor='#0284C7', linewidth=2.5)
    ax.add_patch(tier1)
    ax.text(3.0, 10.2, "<<device>>\nClient User Terminals", ha='center', va='center', fontsize=11, fontweight='bold', color='#0369A1')
    ax.text(3.0, 9.6, "[Students & Department Security / Admin]", ha='center', va='center', fontsize=7.8, color='#0284C7')

    t1_artifacts = [
        ("<<device>> Student Mobile / Laptop", "Web Browser Execution Environment", 0.9, 7.8, 4.2, 1.4, '#E0F2FE'),
        ("<<artifact>> Voice Assistant Client", "script.js (Audio Capture & SSE Stream)\nthree.min.js (Dynamic 3D AI Orb)", 1.1, 6.2, 3.8, 1.4, '#BAE6FD'),
        ("<<artifact>> Student Portal SPA", "student_portal.html, style.css\n(Lost & Found Forms & In-Portal Alerts)", 1.1, 4.6, 3.8, 1.4, '#BAE6FD'),
        ("<<device>> Admin Desk Workstation", "Campus Security / Department PC Console\nadmin_panel.html (Match Verifier)", 0.9, 1.4, 4.2, 2.8, '#E0F2FE'),
    ]
    for title, desc, x, y, w, h, bg in t1_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#0284C7', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#0C4A6E')
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center', fontsize=7.2, color='#0369A1', linespacing=1.2)

    # -------------------------------------------------------------------------
    # TIER 2: APPLICATION SERVER
    # -------------------------------------------------------------------------
    tier2 = FancyBboxPatch((6.0, 0.8), 6.5, 9.8, boxstyle="round,pad=0.15",
                           facecolor='#FFFBEB', edgecolor='#D97706', linewidth=2.5)
    ax.add_patch(tier2)
    ax.text(9.25, 10.2, "<<device>>\nGNDEC Core Application Server", ha='center', va='center', fontsize=11, fontweight='bold', color='#B45309')
    ax.text(9.25, 9.6, "[Linux / Windows Host + WSGI Runtime]", ha='center', va='center', fontsize=7.8, color='#D97706')

    t2_artifacts = [
        ("<<execution environment>> Python 3.14 Runtime", "Flask Web Framework + Thread Pool Controller", 6.3, 8.0, 5.9, 1.3, '#FEF3C7'),
        ("<<subsystem>> Objective 1: Voice Assistant Engine", "• response_engine.py (Gemini & Fallback Manager)\n• resolver.py (RAG Context Retriever)\n• parser.py (NLU Intent & Entity Classifier)\n• speech_engine.py (Streaming Audio Buffer)", 6.5, 5.3, 5.5, 2.4, '#FDE68A'),
        ("<<subsystem>> Objective 2: Lost & Found Engine", "• lost_found_engine.py (Automated Similarity Scorer)\n• auth_engine.py (Scrypt Password Hashing & OTP)\n• app.py REST Endpoints (/api/student/lost-found)", 6.5, 2.7, 5.5, 2.3, '#FDE68A'),
        ("<<service>> Real-Time Dispatcher", "SSE Text & Audio Streamer + In-Portal Notifications", 6.5, 1.2, 5.5, 1.2, '#FDE68A'),
    ]
    for title, desc, x, y, w, h, bg in t2_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#D97706', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#78350F')
        ax.text(x + w/2, y + 0.38, desc, ha='center', va='center', fontsize=7.2, color='#B45309', linespacing=1.2)

    # -------------------------------------------------------------------------
    # TIER 3: STORAGE & EXTERNAL CLOUD SERVICES
    # -------------------------------------------------------------------------
    tier3 = FancyBboxPatch((13.2, 0.8), 5.2, 9.8, boxstyle="round,pad=0.15",
                           facecolor='#FDF2F8', edgecolor='#DB2777', linewidth=2.5)
    ax.add_patch(tier3)
    ax.text(15.8, 10.2, "<<infrastructure>>\nStorage & Cloud Services", ha='center', va='center', fontsize=11, fontweight='bold', color='#9D174D')
    ax.text(15.8, 9.6, "[Local Database Tier & External APIs]", ha='center', va='center', fontsize=7.8, color='#DB2777')

    t3_artifacts = [
        ("<<database>> Atomic Document Stores", "• lost_found_reports.json (Reports Store)\n• users.json (Hashed Student Credentials)\n• student_notifications.json (Alerts Inbox)\n• otp_store.json & otp_outbox.json", 13.5, 6.2, 4.6, 2.9, '#FCE7F3'),
        ("<<cloud>> Google GenAI Platform", "Gemini 2.5 Flash API (HTTPS REST / SSE Stream)", 13.5, 4.5, 4.6, 1.4, '#FCE7F3'),
        ("<<cloud>> Edge Neural TTS Service", "Microsoft Edge Cloud Neural Multilingual TTS", 13.5, 2.9, 4.6, 1.3, '#FCE7F3'),
        ("<<service>> Campus Infrastructure", "• Official Portals: gndec.ac.in, cse.gndec.ac.in\n• Campus SMTP Gateway: Port 587 TLS Mailer", 13.5, 1.2, 4.6, 1.4, '#FCE7F3'),
    ]
    for title, desc, x, y, w, h, bg in t3_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#DB2777', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#831843')
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center', fontsize=7.2, color='#9D174D', linespacing=1.2)

    # Network Connections
    ax.plot([5.4, 6.0], [5.8, 5.8], color='#1E293B', linewidth=2.5)
    ax.text(5.7, 6.2, "HTTPS / TLS 1.3\nSSE & REST", ha='center', va='bottom', fontsize=7.0, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#F1F5F9', edgecolor='#94A3B8'))

    ax.plot([12.5, 13.2], [5.8, 5.8], color='#1E293B', linewidth=2.5)
    ax.text(12.85, 6.2, "Secure API Keys\n& SMTP TLS", ha='center', va='bottom', fontsize=7.0, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#F1F5F9', edgecolor='#94A3B8'))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "system_deployment_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


def main():
    print("Generating 3 Combined Diagrams...")
    paths = [
        draw_combined_state_diagram(),
        draw_combined_communication_diagram(),
        draw_combined_deployment_diagram(),
    ]

    print("Copying 3 combined images to Artifact Directory...")
    for p in paths:
        dest = os.path.join(ARTIFACT_DIR, os.path.basename(p))
        shutil.copy2(p, dest)
        print(f"Copied to artifact: {dest}")

    print("All 3 combined diagrams generated successfully!")

if __name__ == "__main__":
    main()
