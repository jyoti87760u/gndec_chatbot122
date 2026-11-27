"""
Script to generate publication-quality UML diagrams for:
1. Voice Assistant (State, Communication, Deployment)
2. Lost & Found Management (State, Communication, Deployment)
Saves high-res PNGs to static/diagrams/ and artifacts directory.
"""

import os
import shutil
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

# Setup output directories
OUT_DIR = os.path.join(os.path.dirname(__file__), "static", "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)

ARTIFACT_DIR = r"C:\Users\hp\.gemini\antigravity\brain\90f41ce7-a53f-452a-a156-4f1426c29cd8"

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10


# ==============================================================================
# 1. VOICE ASSISTANT - STATE DIAGRAM
# ==============================================================================
def draw_voice_assistant_state_diagram():
    fig, ax = plt.subplots(figsize=(15, 9), dpi=300)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9)
    ax.axis('off')

    # Background canvas
    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    # Title Banner
    title_box = FancyBboxPatch((0.5, 8.1), 14, 0.7, boxstyle="round,pad=0.1",
                               facecolor='#1E293B', edgecolor='none')
    ax.add_patch(title_box)
    ax.text(7.5, 8.45, "STATE DIAGRAM: VOICE-ENABLED AI HELPDESK ASSISTANT",
            ha='center', va='center', color='white', fontsize=13, fontweight='bold')

    # Initial State (Solid Circle)
    init_circle = Circle((1.2, 5.0), 0.22, facecolor='#0F172A', edgecolor='#334155', linewidth=2)
    ax.add_patch(init_circle)
    ax.text(1.2, 4.5, "Start", ha='center', va='top', fontsize=9, fontweight='bold', color='#334155')

    # Define States: (name, subtext, x, y, width, height, color)
    states = [
        ("IDLE / READY", "Awaiting Voice Activation\nor Mic Input Button Click", 2.2, 4.3, 2.4, 1.4, '#E0F2FE', '#0284C7'),
        ("LISTENING & CAPTURING", "Web Audio API Streaming\nBuffer Audio Chunks", 5.5, 6.3, 2.6, 1.4, '#FEF3C7', '#D97706'),
        ("TRANSCRIBING (STT)", "Speech-to-Text Processing\nConvert Waveform to Text", 9.2, 6.3, 2.6, 1.4, '#FEF9C3', '#CA8A04'),
        ("PARSING & CLASSIFYING", "NLU Intent Recognition\nEntity Extraction (Dept/Sec)", 11.8, 3.6, 2.6, 1.4, '#EDE9FE', '#7C3AED'),
        ("RESOLVING KNOWLEDGE", "RAG Pipeline Retrieval\nOfficial KB / Timetable Engine", 8.4, 1.4, 2.6, 1.4, '#DCFCE7', '#16A34A'),
        ("STREAMING & PLAYBACK", "Gemini AI Chunk Generation\nEdge-TTS Audio Stream + 3D Orb", 4.0, 1.4, 2.8, 1.4, '#FCE7F3', '#DB2777'),
    ]

    for title, desc, x, y, w, h, bg, border in states:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.15",
                             facecolor=bg, edgecolor=border, linewidth=2)
        ax.add_patch(box)
        # Header inside box
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center',
                fontsize=9.5, fontweight='bold', color='#0F172A')
        # Divider line
        ax.plot([x + 0.15, x + w - 0.15], [y + h - 0.6, y + h - 0.6], color=border, linewidth=1, linestyle='--')
        # Description inside box
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center',
                fontsize=8, color='#334155', linespacing=1.2)

    # Final State
    final_outer = Circle((1.2, 2.1), 0.26, facecolor='none', edgecolor='#0F172A', linewidth=2)
    final_inner = Circle((1.2, 2.1), 0.16, facecolor='#0F172A', edgecolor='none')
    ax.add_patch(final_outer)
    ax.add_patch(final_inner)
    ax.text(1.2, 1.6, "End Session", ha='center', va='top', fontsize=9, fontweight='bold', color='#334155')

    # Transitions with annotations
    transitions = [
        # Start -> Idle
        ((1.42, 5.0), (2.2, 5.0), "System Init"),
        # Idle -> Listening
        ((4.0, 5.7), (5.5, 6.7), "User Clicks Mic /\nVoice Detected"),
        # Listening -> Transcribing
        ((8.1, 7.0), (9.2, 7.0), "Silence Threshold /\nStop Recording"),
        # Transcribing -> Parsing
        ((10.5, 6.3), (12.2, 5.0), "Audio Transcript\nAvailable"),
        # Parsing -> Resolving
        ((12.2, 3.6), (10.5, 2.5), "Intent & Entities\nIdentified"),
        # Resolving -> Streaming
        ((8.4, 2.1), (6.8, 2.1), "Official Context\nFound"),
        # Streaming -> Idle
        ((4.0, 2.8), (3.4, 4.3), "Speech Playback Finished /\nAnswer Rendered"),
    ]

    for p1, p2, label in transitions:
        arrow = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=16,
                                color='#2563EB', linewidth=1.8, connectionstyle="arc3,rad=-0.12")
        ax.add_patch(arrow)
        mid_x = (p1[0] + p2[0]) / 2 + 0.1
        mid_y = (p1[1] + p2[1]) / 2 + 0.25
        ax.text(mid_x, mid_y, label, ha='center', va='center',
                fontsize=7.8, fontweight='semibold', color='#1D4ED8',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#EFF6FF', edgecolor='#93C5FD', alpha=0.9))

    # Error recovery loop: Listening -> Idle on Error/Cancel
    cancel_arrow = FancyArrowPatch((5.5, 6.3), (4.6, 5.2), arrowstyle='-|>', mutation_scale=14,
                                   color='#DC2626', linewidth=1.5, linestyle=':', connectionstyle="arc3,rad=0.2")
    ax.add_patch(cancel_arrow)
    ax.text(4.4, 5.9, "Mic Error / Abort", ha='center', va='center', fontsize=7.2, color='#DC2626',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FEF2F2', edgecolor='#FCA5A5', alpha=0.9))

    # Idle -> Final state
    end_arrow = FancyArrowPatch((2.7, 4.3), (1.45, 2.3), arrowstyle='-|>', mutation_scale=16,
                                color='#64748B', linewidth=1.5, linestyle='--')
    ax.add_patch(end_arrow)
    ax.text(1.7, 3.3, "Close Tab /\nSign Out", ha='center', va='center', fontsize=7.5, color='#475569')

    # Legend / UML Note
    note_box = FancyBboxPatch((10.8, 0.4), 3.8, 1.2, boxstyle="round,pad=0.1",
                              facecolor='#F1F5F9', edgecolor='#94A3B8', linestyle=':')
    ax.add_patch(note_box)
    ax.text(12.7, 1.3, "UML 2.5 State Machine Notation", ha='center', va='center', fontsize=8, fontweight='bold', color='#1E293B')
    ax.text(12.7, 0.8, "• Solid Circle = Initial Pseudo-State\n• Bullseye = Final State\n• Blue Vectors = Event [Trigger] / Action",
            ha='center', va='center', fontsize=7.2, color='#475569')

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "voice_assistant_state_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# 2. VOICE ASSISTANT - COMMUNICATION DIAGRAM
# ==============================================================================
def draw_voice_assistant_communication_diagram():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    title_box = FancyBboxPatch((0.5, 9.1), 15, 0.7, boxstyle="round,pad=0.1",
                               facecolor='#1E293B', edgecolor='none')
    ax.add_patch(title_box)
    ax.text(8.0, 9.45, "COMMUNICATION DIAGRAM: VOICE-ENABLED AI HELPDESK ASSISTANT",
            ha='center', va='center', color='white', fontsize=13, fontweight='bold')

    # Define Objects/Roles (UML Collaboration nodes)
    # name, stereotype, x, y, width, height, bg, border
    nodes = {
        'user': (":StudentUser", "<<actor>>", 1.0, 4.5, 2.2, 1.2, '#E2E8F0', '#475569'),
        'ui': (":FrontendUI", "<<boundary>>\nWeb Audio & 3D Orb", 4.2, 4.5, 2.5, 1.3, '#E0F2FE', '#0284C7'),
        'server': (":FlaskController", "<<control>>\n/chat/stream, /api/tts", 8.0, 4.5, 2.6, 1.3, '#FEF3C7', '#D97706'),
        'parser': (":QueryParser", "<<entity>>\nNLU & Entity Extractor", 8.0, 7.5, 2.6, 1.2, '#EDE9FE', '#7C3AED'),
        'resolver': (":OfficialResolver", "<<entity>>\nRAG Knowledge & Timetable", 12.5, 7.5, 2.8, 1.3, '#DCFCE7', '#16A34A'),
        'gemini': (":GeminiEngine", "<<external service>>\nGoogle GenAI LLM", 12.5, 4.5, 2.7, 1.3, '#FEE2E2', '#DC2626'),
        'tts': (":SpeechSynthesizer", "<<service>>\nEdge-TTS Audio Streamer", 8.0, 1.5, 2.6, 1.3, '#FCE7F3', '#DB2777'),
    }

    # Draw Nodes
    for key, (title, st, x, y, w, h, bg, border) in nodes.items():
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", facecolor=bg, edgecolor=border, linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=9.5, fontweight='bold', color='#0F172A')
        ax.text(x + w/2, y + 0.35, st, ha='center', va='center', fontsize=7.5, color='#475569', linespacing=1.1)

    # Communication Links with Numbered Messages
    # Link 1: User <-> UI
    ax.plot([3.2, 4.2], [5.1, 5.1], color='#334155', linewidth=2)
    ax.annotate("1: speakQuery() ▶\n◀ 14: renderVoiceWaveform()", xy=(3.7, 5.4), ha='center', fontsize=7.5,
                fontweight='semibold', color='#0369A1')

    # Link 2: UI <-> Server
    ax.plot([6.7, 8.0], [5.1, 5.1], color='#334155', linewidth=2)
    ax.annotate("2: postStreamQuery(audio/text) ▶\n◀ 12: streamSSEChunks(token, audio)", xy=(7.35, 5.45), ha='center', fontsize=7.5,
                fontweight='semibold', color='#B45309')

    # Link 3: Server <-> Parser
    ax.plot([9.3, 9.3], [5.8, 7.5], color='#334155', linewidth=2)
    ax.annotate("3: parseUserQuery(text) ▲\n▼ 4: returnParsedTokens(dept, intent)", xy=(10.5, 6.6), ha='left', fontsize=7.5,
                fontweight='semibold', color='#6D28D9')

    # Link 4: Server <-> Resolver
    ax.plot([10.6, 12.5], [5.5, 7.6], color='#334155', linewidth=2)
    ax.annotate("5: resolveOfficialData(parsed) ▶\n◀ 6: returnVerifiedContext(HOD, PDF, TT)", xy=(11.9, 6.3), ha='center', fontsize=7.5,
                fontweight='semibold', color='#15803D')

    # Link 5: Server <-> Gemini
    ax.plot([10.6, 12.5], [5.1, 5.1], color='#334155', linewidth=2)
    ax.annotate("7: promptGeminiStream(context, q) ▶\n◀ 8: yieldTextTokens()", xy=(11.55, 4.4), ha='center', fontsize=7.5,
                fontweight='semibold', color='#B91C1C')

    # Link 6: Server <-> TTS
    ax.plot([9.3, 9.3], [4.5, 2.8], color='#334155', linewidth=2)
    ax.annotate("9: synthesizeSentenceAudio(sentence) ▼\n▲ 10: returnAudioBufferChunk(mp3)", xy=(10.7, 3.6), ha='left', fontsize=7.5,
                fontweight='semibold', color='#BE185D')

    # Link 7: UI Loop (Self-call for audio streaming playback)
    orb_arrow = FancyArrowPatch((5.4, 4.5), (5.4, 3.7), arrowstyle='-|>', mutation_scale=12,
                                color='#0284C7', linewidth=1.5, connectionstyle="arc3,rad=-0.5")
    ax.add_patch(orb_arrow)
    ax.text(5.5, 3.3, "13: animate3DOrbSync(audioLevel)", ha='center', fontsize=7.5, fontweight='semibold', color='#0284C7')

    # Note / Legend
    legend_box = FancyBboxPatch((0.5, 0.4), 6.5, 1.4, boxstyle="round,pad=0.1",
                                facecolor='#F1F5F9', edgecolor='#94A3B8', linestyle=':')
    ax.add_patch(legend_box)
    ax.text(3.75, 1.5, "UML Communication Diagram Conventions", ha='center', fontsize=8.5, fontweight='bold', color='#1E293B')
    ax.text(3.75, 0.95, "• Solid Lines represent Communication Links between structural objects\n• Numbered prefixes (1:, 2:) specify sequence order\n• Arrowheads (▶, ◀, ▲, ▼) show direction of invocation/return data",
            ha='center', fontsize=7.2, color='#475569')

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "voice_assistant_communication_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# 3. VOICE ASSISTANT - DEPLOYMENT DIAGRAM
# ==============================================================================
def draw_voice_assistant_deployment_diagram():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    title_box = FancyBboxPatch((0.5, 9.1), 15, 0.7, boxstyle="round,pad=0.1",
                               facecolor='#1E293B', edgecolor='none')
    ax.add_patch(title_box)
    ax.text(8.0, 9.45, "DEPLOYMENT DIAGRAM: VOICE-ENABLED AI HELPDESK ASSISTANT",
            ha='center', va='center', color='white', fontsize=13, fontweight='bold')

    # Three Tier Device Nodes (3D Box effect)
    # Tier 1: Client Node
    node1 = FancyBboxPatch((0.8, 1.5), 4.2, 7.0, boxstyle="round,pad=0.15", facecolor='#F0F9FF', edgecolor='#0284C7', linewidth=2.5)
    ax.add_patch(node1)
    ax.text(2.9, 8.1, "<<device>>\nStudent Client Terminal", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#0369A1')
    ax.text(2.9, 7.5, "[Mobile / Laptop / Desktop]", ha='center', va='center', fontsize=8, color='#0284C7')

    # Artifacts inside Client Node
    client_artifacts = [
        ("<<execution environment>>\nModern Web Browser", "(Chrome, Edge, Firefox)", 1.2, 5.8, 3.4, 1.3, '#E0F2FE'),
        ("<<artifact>> script.js", "Audio Capture & SSE Stream Handler", 1.2, 4.4, 3.4, 1.1, '#BAE6FD'),
        ("<<artifact>> three.min.js", "Three.js 3D Interactive AI Orb Canvas", 1.2, 3.0, 3.4, 1.1, '#BAE6FD'),
        ("<<device>> Microphone & Audio", "Web Audio API / MediaRecorder API", 1.2, 1.8, 3.4, 0.9, '#BAE6FD'),
    ]
    for title, desc, x, y, w, h, bg in client_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#0284C7', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#0C4A6E')
        ax.text(x + w/2, y + 0.28, desc, ha='center', va='center', fontsize=7.2, color='#0369A1')

    # Tier 2: Server Node
    node2 = FancyBboxPatch((5.8, 1.0), 4.8, 7.5, boxstyle="round,pad=0.15", facecolor='#FFFBEB', edgecolor='#D97706', linewidth=2.5)
    ax.add_patch(node2)
    ax.text(8.2, 8.15, "<<device>>\nGNDEC Application Server", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#B45309')
    ax.text(8.2, 7.7, "Linux / Windows WSGI Server", ha='center', va='center', fontsize=8, color='#D97706')

    server_artifacts = [
        ("<<execution environment>> Python 3.14 Runtime", "Flask Web Framework + WSGI Server", 6.2, 6.2, 4.0, 1.2, '#FEF3C7'),
        ("<<artifact>> app.py", "REST API & SSE Chunk Streaming Endpoints", 6.2, 5.0, 4.0, 1.0, '#FDE68A'),
        ("<<artifact>> response_engine.py", "RAG Prompt Assembler & Streaming Engine", 6.2, 3.8, 4.0, 1.0, '#FDE68A'),
        ("<<artifact>> resolver.py & parser.py", "NLU Entity Classifier & Department Router", 6.2, 2.6, 4.0, 1.0, '#FDE68A'),
        ("<<database>> Local Cache Store", "gndec_indexed_documents.json, timetable_cache/", 6.2, 1.3, 4.0, 1.0, '#FDE68A'),
    ]
    for title, desc, x, y, w, h, bg in server_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#D97706', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.3, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#78350F')
        ax.text(x + w/2, y + 0.25, desc, ha='center', va='center', fontsize=7.2, color='#B45309')

    # Tier 3: External Cloud / Campus Services
    node3 = FancyBboxPatch((11.4, 1.5), 3.8, 7.0, boxstyle="round,pad=0.15", facecolor='#FDF2F8', edgecolor='#DB2777', linewidth=2.5)
    ax.add_patch(node3)
    ax.text(13.3, 8.1, "<<cloud infrastructure>>\nExternal Services", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#9D174D')
    ax.text(13.3, 7.5, "[Public & Campus APIs]", ha='center', va='center', fontsize=8, color='#DB2777')

    cloud_artifacts = [
        ("<<subsystem>> Google GenAI Platform", "Gemini 2.5 Flash LLM API\n(HTTPS REST / SSE Stream)", 11.8, 5.5, 3.0, 1.5, '#FCE7F3'),
        ("<<subsystem>> GNDEC Official Portals", "gndec.ac.in, cse.gndec.ac.in\n(Live Scraper & PDF OCR)", 11.8, 3.6, 3.0, 1.5, '#FCE7F3'),
        ("<<subsystem>> Edge TTS Service", "Microsoft Edge Cloud Neural Speech\n(Multilingual Audio Stream)", 11.8, 1.8, 3.0, 1.5, '#FCE7F3'),
    ]
    for title, desc, x, y, w, h, bg in cloud_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#DB2777', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#831843')
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center', fontsize=7.2, color='#9D174D')

    # Connection Protocols
    # Client <-> Server
    ax.plot([5.0, 5.8], [5.0, 5.0], color='#1E293B', linewidth=2.5)
    ax.text(5.4, 5.4, "HTTPS / TLS 1.3\nServer-Sent Events (SSE)", ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#F1F5F9', edgecolor='#94A3B8'))

    # Server <-> Cloud
    ax.plot([10.6, 11.4], [5.0, 5.0], color='#1E293B', linewidth=2.5)
    ax.text(11.0, 5.4, "Secure REST / gRPC\nEncrypted API Keys", ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#F1F5F9', edgecolor='#94A3B8'))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "voice_assistant_deployment_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# 4. LOST & FOUND - STATE DIAGRAM
# ==============================================================================
def draw_lost_found_state_diagram():
    fig, ax = plt.subplots(figsize=(15, 9), dpi=300)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    title_box = FancyBboxPatch((0.5, 8.1), 14, 0.7, boxstyle="round,pad=0.1",
                               facecolor='#1E293B', edgecolor='none')
    ax.add_patch(title_box)
    ax.text(7.5, 8.45, "STATE DIAGRAM: STUDENT PORTAL LOST & FOUND MANAGEMENT",
            ha='center', va='center', color='white', fontsize=13, fontweight='bold')

    # Initial State
    init_circle = Circle((1.2, 6.2), 0.22, facecolor='#0F172A', edgecolor='#334155', linewidth=2)
    ax.add_patch(init_circle)
    ax.text(1.2, 5.7, "Item Event", ha='center', va='top', fontsize=9, fontweight='bold', color='#334155')

    # States
    states = [
        ("REPORTED", "Student submits Lost/Found\nStored with initial status", 2.2, 5.5, 2.5, 1.4, '#E0F2FE', '#0284C7'),
        ("MATCHING", "Automated Engine scans\nSimilarity score >= 65%", 5.8, 5.5, 2.6, 1.4, '#FEF3C7', '#D97706'),
        ("NOTIFIED", "In-Portal & Email alerts\nsent to both students", 9.5, 5.5, 2.5, 1.4, '#EDE9FE', '#7C3AED'),
        ("MATCH_VERIFIED", "Admin reviews side-by-side\nApproves legitimate claim", 9.5, 2.2, 2.5, 1.4, '#DCFCE7', '#16A34A'),
        ("READY_FOR_COLLECTION", "Collection desk assigned\nSecurity instructions issued", 5.8, 2.2, 2.7, 1.4, '#FCE7F3', '#DB2777'),
        ("RESOLVED / HANDED OVER", "Physical handover done\nStatus closed & recorded", 2.2, 2.2, 2.5, 1.4, '#D1FAE5', '#059669'),
    ]

    for title, desc, x, y, w, h, bg, border in states:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.15",
                             facecolor=bg, edgecolor=border, linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=9, fontweight='bold', color='#0F172A')
        ax.plot([x + 0.15, x + w - 0.15], [y + h - 0.6, y + h - 0.6], color=border, linewidth=1, linestyle='--')
        ax.text(x + w/2, y + 0.35, desc, ha='center', va='center', fontsize=7.8, color='#334155', linespacing=1.2)

    # Final State
    final_outer = Circle((1.2, 2.9), 0.26, facecolor='none', edgecolor='#0F172A', linewidth=2)
    final_inner = Circle((1.2, 2.9), 0.16, facecolor='#0F172A', edgecolor='none')
    ax.add_patch(final_outer)
    ax.add_patch(final_inner)
    ax.text(1.2, 2.4, "Archived\nRecord", ha='center', va='top', fontsize=8.5, fontweight='bold', color='#334155')

    # Transitions
    transitions = [
        ((1.42, 6.2), (2.2, 6.2), "Submit Report"),
        ((4.7, 6.2), (5.8, 6.2), "Scan Matching\nCandidates"),
        ((8.4, 6.2), (9.5, 6.2), "Match Threshold\nExceeded"),
        ((10.7, 5.5), (10.7, 3.6), "Admin Reviews &\nConfirms Match"),
        ((9.5, 2.9), (8.5, 2.9), "Assign Desk\n& Instructions"),
        ((5.8, 2.9), (4.7, 2.9), "Student Claims\nwith College ID"),
        ((2.2, 2.9), (1.46, 2.9), "Close &\nArchive"),
    ]

    for p1, p2, label in transitions:
        arrow = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=16,
                                color='#2563EB', linewidth=1.8)
        ax.add_patch(arrow)
        mid_x = (p1[0] + p2[0]) / 2
        mid_y = (p1[1] + p2[1]) / 2 + 0.28
        ax.text(mid_x, mid_y, label, ha='center', va='center',
                fontsize=7.8, fontweight='semibold', color='#1D4ED8',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#EFF6FF', edgecolor='#93C5FD', alpha=0.9))

    # Reject / Unmatched transition loop
    reject_arrow = FancyArrowPatch((9.5, 3.4), (4.5, 5.5), arrowstyle='-|>', mutation_scale=14,
                                   color='#DC2626', linewidth=1.5, linestyle=':', connectionstyle="arc3,rad=-0.15")
    ax.add_patch(reject_arrow)
    ax.text(7.0, 4.3, "Admin Rejects Mismatch /\nRevert to Unmatched", ha='center', va='center', fontsize=7.5, color='#DC2626',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FEF2F2', edgecolor='#FCA5A5', alpha=0.9))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "lost_found_state_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# 5. LOST & FOUND - COMMUNICATION DIAGRAM
# ==============================================================================
def draw_lost_found_communication_diagram():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    title_box = FancyBboxPatch((0.5, 9.1), 15, 0.7, boxstyle="round,pad=0.1",
                               facecolor='#1E293B', edgecolor='none')
    ax.add_patch(title_box)
    ax.text(8.0, 9.45, "COMMUNICATION DIAGRAM: STUDENT PORTAL LOST & FOUND MANAGEMENT",
            ha='center', va='center', color='white', fontsize=13, fontweight='bold')

    nodes = {
        'reporter': (":StudentReporter", "<<actor>>\nLost Item Reporter", 1.0, 6.8, 2.5, 1.3, '#E2E8F0', '#475569'),
        'finder': (":StudentFinder", "<<actor>>\nFound Item Reporter", 1.0, 2.2, 2.5, 1.3, '#E2E8F0', '#475569'),
        'portal_ui': (":StudentPortalUI", "<<boundary>>\nDashboard & Forms", 4.6, 4.5, 2.6, 1.4, '#E0F2FE', '#0284C7'),
        'auth': (":AuthEngine", "<<control>>\nScrypt Hashing & JWT", 4.6, 7.8, 2.6, 1.2, '#EDE9FE', '#7C3AED'),
        'controller': (":LostFoundController", "<<control>>\nFlask REST Endpoints", 8.4, 4.5, 2.8, 1.4, '#FEF3C7', '#D97706'),
        'matcher': (":MatchingEngine", "<<entity>>\nSimilarity Jaccard / Cosine", 12.4, 7.0, 2.8, 1.3, '#DCFCE7', '#16A34A'),
        'notif': (":NotificationService", "<<service>>\nIn-Portal & SMTP Outbox", 12.4, 4.5, 2.8, 1.3, '#FCE7F3', '#DB2777'),
        'admin': (":AdminDashboard", "<<boundary>>\nSide-by-Side Verification", 8.4, 1.5, 2.8, 1.3, '#FEE2E2', '#DC2626'),
        'db': (":JSONReportStore", "<<database>>\nlost_found_reports.json", 12.4, 1.5, 2.8, 1.3, '#F1F5F9', '#64748B'),
    }

    for key, (title, st, x, y, w, h, bg, border) in nodes.items():
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", facecolor=bg, edgecolor=border, linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=9.2, fontweight='bold', color='#0F172A')
        ax.text(x + w/2, y + 0.35, st, ha='center', va='center', fontsize=7.5, color='#475569', linespacing=1.1)

    # Links and Numbers
    # 1. Reporter -> UI
    ax.plot([3.5, 4.6], [7.2, 5.5], color='#334155', linewidth=2)
    ax.annotate("1: submitLostReport(data) ▶", xy=(4.0, 6.7), ha='center', fontsize=7.5, fontweight='bold', color='#0284C7')

    # 2. Finder -> UI
    ax.plot([3.5, 4.6], [2.8, 4.8], color='#334155', linewidth=2)
    ax.annotate("4: submitFoundReport(data) ▶", xy=(4.0, 3.4), ha='center', fontsize=7.5, fontweight='bold', color='#0284C7')

    # 3. UI -> Auth
    ax.plot([5.9, 5.9], [5.9, 7.8], color='#334155', linewidth=2)
    ax.annotate("2: validateSession(token) ▲\n◀ 3: sessionAuthorized", xy=(7.2, 6.8), ha='center', fontsize=7.5, fontweight='bold', color='#7C3AED')

    # 4. UI -> Controller
    ax.plot([7.2, 8.4], [5.2, 5.2], color='#334155', linewidth=2)
    ax.annotate("5: postReport(item) ▶\n◀ 14: reportCreated(201)", xy=(7.8, 5.5), ha='center', fontsize=7.5, fontweight='bold', color='#D97706')

    # 5. Controller -> DB
    ax.plot([10.5, 12.4], [4.5, 2.5], color='#334155', linewidth=2)
    ax.annotate("6: insertReport(record) ▶\n◀ 7: saveSuccess()", xy=(11.0, 3.2), ha='center', fontsize=7.5, fontweight='bold', color='#475569')

    # 6. Controller -> Matcher
    ax.plot([10.8, 12.4], [5.6, 7.2], color='#334155', linewidth=2)
    ax.annotate("8: runAutomatedMatch(newReport) ▶\n◀ 9: matchFound(similarity >= 65%)", xy=(11.2, 6.6), ha='center', fontsize=7.5, fontweight='bold', color='#16A34A')

    # 7. Matcher -> Notif
    ax.plot([13.8, 13.8], [7.0, 5.8], color='#334155', linewidth=2)
    ax.annotate("10: dispatchMatchNotification() ▼", xy=(15.2, 6.4), ha='center', fontsize=7.5, fontweight='bold', color='#DB2777')

    # 8. Admin -> Controller
    ax.plot([9.8, 9.8], [2.8, 4.5], color='#334155', linewidth=2)
    ax.annotate("11: verifyMatch(reportA, reportB) ▲\n12: setReadyForCollection(desk, instructions) ▲", xy=(10.9, 3.65), ha='left', fontsize=7.5, fontweight='bold', color='#DC2626')

    # 9. Controller -> Notif
    ax.plot([11.2, 12.4], [5.2, 5.2], color='#334155', linewidth=2)
    ax.annotate("13: triggerStudentCollectionAlert() ▶", xy=(11.8, 5.5), ha='center', fontsize=7.5, fontweight='bold', color='#DB2777')

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "lost_found_communication_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


# ==============================================================================
# 6. LOST & FOUND - DEPLOYMENT DIAGRAM
# ==============================================================================
def draw_lost_found_deployment_diagram():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis('off')

    fig.patch.set_facecolor('#F8FAFC')
    ax.set_facecolor('#F8FAFC')

    title_box = FancyBboxPatch((0.5, 9.1), 15, 0.7, boxstyle="round,pad=0.1",
                               facecolor='#1E293B', edgecolor='none')
    ax.add_patch(title_box)
    ax.text(8.0, 9.45, "DEPLOYMENT DIAGRAM: STUDENT PORTAL LOST & FOUND MANAGEMENT",
            ha='center', va='center', color='white', fontsize=13, fontweight='bold')

    # Tier 1: Client Devices
    node1 = FancyBboxPatch((0.8, 1.2), 4.2, 7.5, boxstyle="round,pad=0.15", facecolor='#F0FDF4', edgecolor='#16A34A', linewidth=2.5)
    ax.add_patch(node1)
    ax.text(2.9, 8.2, "<<device>>\nClient User Terminals", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#15803D')
    ax.text(2.9, 7.7, "[Students & Department Admin]", ha='center', va='center', fontsize=8, color='#16A34A')

    client_artifacts = [
        ("<<device>> Student Mobile / Laptop", "Web Browser SPA Client Interface", 1.2, 5.9, 3.4, 1.3, '#DCFCE7'),
        ("<<artifact>> student_portal.html", "Sign In / Up, Lost & Found Forms, Alerts", 1.2, 4.4, 3.4, 1.2, '#BBF7D0'),
        ("<<device>> Admin Desk Workstation", "Department Security / Admin Web Console", 1.2, 2.8, 3.4, 1.3, '#DCFCE7'),
        ("<<artifact>> admin_panel.html", "Side-by-Side Match Approver & Desk Router", 1.2, 1.5, 3.4, 1.1, '#BBF7D0'),
    ]
    for title, desc, x, y, w, h, bg in client_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#16A34A', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#14532D')
        ax.text(x + w/2, y + 0.3, desc, ha='center', va='center', fontsize=7.2, color='#15803D')

    # Tier 2: Server Node
    node2 = FancyBboxPatch((5.8, 1.0), 4.8, 7.7, boxstyle="round,pad=0.15", facecolor='#EFF6FF', edgecolor='#2563EB', linewidth=2.5)
    ax.add_patch(node2)
    ax.text(8.2, 8.2, "<<device>>\nGNDEC Core Application Server", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#1D4ED8')
    ax.text(8.2, 7.7, "Secure Flask Production Host", ha='center', va='center', fontsize=8, color='#2563EB')

    server_artifacts = [
        ("<<execution environment>> Python WSGI Runtime", "Flask Web Framework + Thread Pool", 6.2, 6.2, 4.0, 1.2, '#DBEAFE'),
        ("<<artifact>> auth_engine.py", "Scrypt Password Hashing & Role Control", 6.2, 4.9, 4.0, 1.1, '#BFDBFE'),
        ("<<artifact>> lost_found_engine.py", "Automated Matching & Similarity Scorer", 6.2, 3.6, 4.0, 1.1, '#BFDBFE'),
        ("<<artifact>> app.py (REST API)", "Endpoints: /api/student/lost-found, /notifications", 6.2, 2.3, 4.0, 1.1, '#BFDBFE'),
        ("<<service>> Notification Dispatcher", "In-Portal Push Queue & SMTP Mailer", 6.2, 1.2, 4.0, 0.9, '#BFDBFE'),
    ]
    for title, desc, x, y, w, h, bg in server_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#2563EB', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.3, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#1E3A8A')
        ax.text(x + w/2, y + 0.28, desc, ha='center', va='center', fontsize=7.2, color='#1D4ED8')

    # Tier 3: Storage & Gateway Tier
    node3 = FancyBboxPatch((11.4, 1.2), 3.8, 7.5, boxstyle="round,pad=0.15", facecolor='#FDF4FF', edgecolor='#C026D3', linewidth=2.5)
    ax.add_patch(node3)
    ax.text(13.3, 8.2, "<<storage & gateway>>\nDatabase & Mail Services", ha='center', va='center', fontsize=10.5, fontweight='bold', color='#86198F')
    ax.text(13.3, 7.7, "[Encrypted Disk & Mail Host]", ha='center', va='center', fontsize=8, color='#C026D3')

    storage_artifacts = [
        ("<<database>> lost_found_reports.json", "Atomic JSON Report Store\n(Indexed by ID & Category)", 11.8, 5.8, 3.0, 1.4, '#F5D0FE'),
        ("<<database>> users.json", "User Credentials & College Emails\n(Hashed Scrypt Secrets)", 11.8, 4.2, 3.0, 1.4, '#F5D0FE'),
        ("<<database>> student_notifications.json", "In-Portal User Alert Inbox\n(Read/Unread Status Tracking)", 11.8, 2.6, 3.0, 1.4, '#F5D0FE'),
        ("<<subsystem>> Campus SMTP Gateway", "TLS Authenticated Outbox\n(College Mail: @gndec.ac.in)", 11.8, 1.3, 3.0, 1.1, '#F5D0FE'),
    ]
    for title, desc, x, y, w, h, bg in storage_artifacts:
        abox = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.08", facecolor=bg, edgecolor='#C026D3', linewidth=1.2)
        ax.add_patch(abox)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color='#701A75')
        ax.text(x + w/2, y + 0.3, desc, ha='center', va='center', fontsize=7.2, color='#86198F')

    # Links
    ax.plot([5.0, 5.8], [5.0, 5.0], color='#1E293B', linewidth=2.5)
    ax.text(5.4, 5.4, "HTTPS / REST API\nBearer / Session Auth", ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#F1F5F9', edgecolor='#94A3B8'))

    ax.plot([10.6, 11.4], [5.0, 5.0], color='#1E293B', linewidth=2.5)
    ax.text(11.0, 5.4, "Atomic Disk I/O &\nSMTP TLS (Port 587)", ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#0F172A',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#F1F5F9', edgecolor='#94A3B8'))

    plt.tight_layout()
    out_path = os.path.join(OUT_DIR, "lost_found_deployment_diagram.png")
    fig.savefig(out_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Generated: {out_path}")
    return out_path


def main():
    print("Generating UML Diagrams...")
    paths = [
        draw_voice_assistant_state_diagram(),
        draw_voice_assistant_communication_diagram(),
        draw_voice_assistant_deployment_diagram(),
        draw_lost_found_state_diagram(),
        draw_lost_found_communication_diagram(),
        draw_lost_found_deployment_diagram(),
    ]

    print("Copying images to Artifact Directory...")
    for p in paths:
        dest = os.path.join(ARTIFACT_DIR, os.path.basename(p))
        shutil.copy2(p, dest)
        print(f"Copied to artifact: {dest}")

    print("All 6 diagrams generated successfully!")

if __name__ == "__main__":
    main()
