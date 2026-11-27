import base64
import os

artifact_dir = r"C:\Users\hp\.gemini\antigravity\brain\90f41ce7-a53f-452a-a156-4f1426c29cd8"

def get_b64(filename):
    path = os.path.join(artifact_dir, filename)
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

b64_state = get_b64('system_state_diagram.png')
b64_comm = get_b64('system_communication_diagram.png')
b64_deploy = get_b64('system_deployment_diagram.png')

html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    .tab-active {{
      border-color: #0284c7;
      color: #0284c7;
      font-weight: 700;
    }}
  </style>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-4 font-sans">
  <div class="bg-[var(--card)] text-[var(--foreground)] border border-[var(--border)] rounded-2xl p-6 shadow-md max-w-5xl mx-auto">
    
    <div class="flex flex-wrap items-center justify-between gap-4 border-b border-[var(--border)] pb-4">
      <div>
        <h2 class="text-xl font-bold text-[var(--foreground)] flex items-center gap-2">
          <span class="p-1.5 bg-blue-100 text-blue-700 rounded-lg text-sm">UML 2.5</span>
          System Architecture Diagrams (Both Objectives in Each Diagram)
        </h2>
        <p class="text-sm text-[var(--muted-foreground)] mt-1">
          3 consolidated diagrams covering <b>Objective 1: Voice Assistant</b> and <b>Objective 2: Lost & Found Management</b>.
        </p>
      </div>
      <div class="flex items-center gap-2">
        <span class="px-2.5 py-1 text-xs rounded-full bg-blue-50 text-blue-700 border border-blue-200 font-medium">Objective 1: Voice Assistant</span>
        <span class="px-2.5 py-1 text-xs rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-medium">Objective 2: Lost & Found</span>
      </div>
    </div>

    <!-- Navigation Tabs -->
    <div class="flex border-b border-[var(--border)] mt-4 space-x-6">
      <button onclick="switchTab('state')" id="tab-btn-state" class="py-3 px-2 border-b-2 border-transparent text-sm font-semibold text-[var(--foreground)] hover:text-blue-600 transition-all tab-active">
        1. State Diagram
      </button>
      <button onclick="switchTab('comm')" id="tab-btn-comm" class="py-3 px-2 border-b-2 border-transparent text-sm font-medium text-[var(--muted-foreground)] hover:text-blue-600 transition-all">
        2. Communication Diagram
      </button>
      <button onclick="switchTab('deploy')" id="tab-btn-deploy" class="py-3 px-2 border-b-2 border-transparent text-sm font-medium text-[var(--muted-foreground)] hover:text-blue-600 transition-all">
        3. Deployment Diagram
      </button>
    </div>

    <!-- Tab 1: State Diagram -->
    <div id="tab-state" class="mt-4">
      <div class="flex justify-between items-center mb-3">
        <div>
          <h3 class="font-bold text-base text-[var(--foreground)]">1. Integrated System State Diagram</h3>
          <p class="text-xs text-[var(--muted-foreground)]">Top section: Voice Assistant audio pipeline | Bottom section: Lost & Found report lifecycle.</p>
        </div>
        <a href="data:image/png;base64,{b64_state}" download="system_state_diagram.png" class="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg shadow-sm transition-all flex items-center gap-1.5">
          ⬇ Download State Diagram (PNG)
        </a>
      </div>
      <div class="border border-[var(--border)] rounded-xl overflow-hidden bg-slate-50 p-2 shadow-inner text-center">
        <img src="data:image/png;base64,{b64_state}" alt="Integrated System State Diagram" class="w-full h-auto rounded-lg shadow-sm cursor-pointer" onclick="window.open(this.src)" />
      </div>
    </div>

    <!-- Tab 2: Communication Diagram -->
    <div id="tab-comm" class="mt-4 hidden">
      <div class="flex justify-between items-center mb-3">
        <div>
          <h3 class="font-bold text-base text-[var(--foreground)]">2. Integrated System Communication Diagram</h3>
          <p class="text-xs text-[var(--muted-foreground)]">Object collaboration topology: Blue numbers [1.1-1.13] for Voice Assistant, Green numbers [2.1-2.12] for Lost & Found.</p>
        </div>
        <a href="data:image/png;base64,{b64_comm}" download="system_communication_diagram.png" class="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg shadow-sm transition-all flex items-center gap-1.5">
          ⬇ Download Communication Diagram (PNG)
        </a>
      </div>
      <div class="border border-[var(--border)] rounded-xl overflow-hidden bg-slate-50 p-2 shadow-inner text-center">
        <img src="data:image/png;base64,{b64_comm}" alt="Integrated System Communication Diagram" class="w-full h-auto rounded-lg shadow-sm cursor-pointer" onclick="window.open(this.src)" />
      </div>
    </div>

    <!-- Tab 3: Deployment Diagram -->
    <div id="tab-deploy" class="mt-4 hidden">
      <div class="flex justify-between items-center mb-3">
        <div>
          <h3 class="font-bold text-base text-[var(--foreground)]">3. Integrated System Deployment Diagram</h3>
          <p class="text-xs text-[var(--muted-foreground)]">Three-tier hardware/node topology hosting both the Voice Assistant and Lost & Found services.</p>
        </div>
        <a href="data:image/png;base64,{b64_deploy}" download="system_deployment_diagram.png" class="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg shadow-sm transition-all flex items-center gap-1.5">
          ⬇ Download Deployment Diagram (PNG)
        </a>
      </div>
      <div class="border border-[var(--border)] rounded-xl overflow-hidden bg-slate-50 p-2 shadow-inner text-center">
        <img src="data:image/png;base64,{b64_deploy}" alt="Integrated System Deployment Diagram" class="w-full h-auto rounded-lg shadow-sm cursor-pointer" onclick="window.open(this.src)" />
      </div>
    </div>

  </div>

  <script>
    function switchTab(name) {{
      ['state', 'comm', 'deploy'].forEach(t => {{
        const el = document.getElementById('tab-' + t);
        const btn = document.getElementById('tab-btn-' + t);
        if (t === name) {{
          el.classList.remove('hidden');
          btn.classList.add('tab-active');
          btn.classList.remove('text-[var(--muted-foreground)]');
          btn.classList.add('text-[var(--foreground)]');
        }} else {{
          el.classList.add('hidden');
          btn.classList.remove('tab-active');
          btn.classList.add('text-[var(--muted-foreground)]');
          btn.classList.remove('text-[var(--foreground)]');
        }}
      }});
    }}
  </script>
</body>
</html>"""

out_file = os.path.join(artifact_dir, "diagram_viewer.html")
with open(out_file, "w", encoding="utf-8") as f:
    f.write(html_content)

print("Created diagram_viewer.html, size:", len(html_content), "bytes")
