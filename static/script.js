const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const languageSelect = document.getElementById("languageSelect");
const voiceBtn = document.getElementById("voiceBtn");
const voiceStatus = document.getElementById("voiceStatus");
const requestForm = document.getElementById("requestForm");
const requestStudentName = document.getElementById("requestStudentName");
const requestRollNo = document.getElementById("requestRollNo");
const requestType = document.getElementById("requestType");
const requestPriority = document.getElementById("requestPriority");
const requestReason = document.getElementById("requestReason");
const requestOutput = document.getElementById("requestOutput");
const requestHistory = document.getElementById("requestHistory");
const requestToggle = document.getElementById("requestToggle");
const requestCard = document.getElementById("requestCard");
const requestClose = document.getElementById("requestClose");
const docRequestSection = document.getElementById("docRequestSection");
const accountButton = document.getElementById("accountButton");
const authModal = document.getElementById("authModal");
const authClose = document.getElementById("authClose");
const authChooser = document.getElementById("authChooser");
const studentAuthForm = document.getElementById("studentAuthForm");
const adminAuthForm = document.getElementById("adminAuthForm");
const studentNameWrap = document.getElementById("studentNameWrap");
const studentFullName = document.getElementById("studentFullName");
const studentEmail = document.getElementById("studentEmail");
const studentPassword = document.getElementById("studentPassword");
const studentOtp = document.getElementById("studentOtp");
const otpSection = document.getElementById("otpSection");
const studentOtpButton = document.getElementById("studentOtpButton");
const studentSubmitButton = document.getElementById("studentSubmitButton") || studentOtpButton;
const studentOtpToggleBtn = document.getElementById("studentOtpToggleBtn");
const studentOtpAutoFillBtn = document.getElementById("studentOtpAutoFillBtn");
const studentResendOtpBtn = document.getElementById("studentResendOtpBtn");
const studentFormTitle = document.getElementById("studentFormTitle");
const studentAuthMessage = document.getElementById("studentAuthMessage");
const adminEmail = document.getElementById("adminEmail");
const adminPassword = document.getElementById("adminPassword");
const adminAuthMessage = document.getElementById("adminAuthMessage");
const studentPortalNav = document.getElementById("studentPortalNav");
const studentPortalName = document.getElementById("studentPortalName");
const studentPortalEmail = document.getElementById("studentPortalEmail");
const studentSignOutBtn = document.getElementById("studentSignOutBtn");
const studentLfNotifCount = document.getElementById("studentLfNotifCount");
const lostFoundSection = document.getElementById("lostFoundSection");
const lfAlert = document.getElementById("lfAlert");
const formReportLost = document.getElementById("formReportLost");
const formReportFound = document.getElementById("formReportFound");
const myReportsList = document.getElementById("myReportsList");
const myNotifsList = document.getElementById("myNotifsList");
const myReportsCountBadge = document.getElementById("myReportsCountBadge");
const myNotifCountBadge = document.getElementById("myNotifCountBadge");
const lfBellBadge = document.getElementById("lfBellBadge");
const lfNotifBellBtn = document.getElementById("lfNotifBellBtn");
const lfRefreshReportsBtn = document.getElementById("lfRefreshReportsBtn");
const lfRefreshNotifsBtn = document.getElementById("lfRefreshNotifsBtn");
const sidebarLostFoundBtn = document.getElementById("sidebarLostFoundBtn");
const topLostFoundBtn = document.getElementById("topLostFoundBtn");
const lfBackToChatBtn = document.getElementById("lfBackToChatBtn");
const lostImage = document.getElementById("lostImage");
const lostImagePreview = document.getElementById("lostImagePreview");
const foundImage = document.getElementById("foundImage");
const foundImagePreview = document.getElementById("foundImagePreview");
let studentUseOtpMode = true;
const studentAccessNote = document.getElementById("studentAccessNote");
const studentSignInButton = document.getElementById("studentSignInButton");
const moduleLanding = document.getElementById("moduleLanding");
const appShell = document.getElementById("appShell");
const requestSidebar = document.getElementById("requestSidebar");
const workspace = document.getElementById("workspace");
const autoSpeakToggle = document.getElementById("autoSpeakToggle");
const autoSpeakText = document.getElementById("autoSpeakText");
const topVoicePlayer = document.getElementById("topVoicePlayer");
const topVoiceStatus = document.getElementById("topVoiceStatus");
const topPauseResumeBtn = document.getElementById("topPauseResumeBtn");
const topStopBtn = document.getElementById("topStopBtn");
const stopSpeechBtn = document.getElementById("stopSpeechBtn") || topStopBtn;
const voiceBtnText = document.getElementById("voiceBtnText");
const autoOpenedLinks = new Set();
let chatConversationHistory = [];
let activeUser = { role: "guest", name: "Guest" };
let studentMode = "signin";
let otpWasSent = false;
let speechRecognition = null;
let isListening = false;
let cancelVoiceInput = false;
let autoSpeakEnabled = false;
let lastQueryWasVoice = false;
let currentAbortController = null;
const STATUS_CLASS = {
    "Submitted": "status-submitted",
    "Under Review": "status-review",
    "Approved": "status-approved",
    "Need Admin Action": "status-action",
};

function escapeHtml(text) {
    return String(text || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

function renderInlineMarkdown(text) {
    return escapeHtml(text)
        .replace(/\[([^\]]+)\]\((https?:\/\/[^\)]+)\)/g, (match, title, url) => {
            let targetUrl = url;
            const isGenericHome = /^(https?:\/\/(?:www\.)?gndec\.ac\.in\/?)$/i.test(targetUrl);
            const activeLink = window.activeResourceMeta?.link;
            if (isGenericHome && activeLink && !/^(https?:\/\/(?:www\.)?gndec\.ac\.in\/?)$/i.test(activeLink)) {
                targetUrl = activeLink;
            }
            return `<a href="${targetUrl}" target="_blank" rel="noopener noreferrer" class="chat-inline-link">${title} ↗</a>`;
        })
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.+?)\*/g, "<em>$1</em>")
        .replace(/`([^`]+)`/g, "<code>$1</code>");
}

function formatMessage(text) {
    if (!text) return "";

    const normalized = String(text).replace(/\r/g, "").trim();
    const lines = normalized.split("\n");
    const html = [];
    let listItems = [];
    let tableRows = [];

    function flushList() {
        if (!listItems.length) return;
        html.push(`<ul>${listItems.join("")}</ul>`);
        listItems = [];
    }

    function flushTable() {
        if (!tableRows.length) return;
        if (tableRows.length === 1) {
            html.push(`<p>${tableRows[0]}</p>`);
            tableRows = [];
            return;
        }

        let tableHtml = "<table>";
        let hasHeader = false;
        let inTbody = false;

        for (let i = 0; i < tableRows.length; i++) {
            const rawRow = tableRows[i].trim();
            // Check if delimiter row like |---|---|
            if (/^\|?(\s*:?-+:?\s*\|?)+$/.test(rawRow)) {
                hasHeader = true;
                continue;
            }

            const cells = rawRow
                .replace(/^\|/, "")
                .replace(/\|$/, "")
                .split("|")
                .map(c => c.trim());

            if (!cells.length) continue;

            if (i === 0 || (!hasHeader && !inTbody)) {
                tableHtml += "<thead><tr>";
                for (const cell of cells) {
                    tableHtml += `<th>${renderInlineMarkdown(cell)}</th>`;
                }
                tableHtml += "</tr></thead><tbody>";
                inTbody = true;
            } else {
                if (!inTbody) {
                    tableHtml += "<tbody>";
                    inTbody = true;
                }
                tableHtml += "<tr>";
                for (const cell of cells) {
                    tableHtml += `<td>${renderInlineMarkdown(cell)}</td>`;
                }
                tableHtml += "</tr>";
            }
        }

        if (inTbody) tableHtml += "</tbody>";
        tableHtml += "</table>";
        html.push(tableHtml);
        tableRows = [];
    }

    for (const rawLine of lines) {
        const line = rawLine.trim();

        // Check if line is part of a markdown table
        if (line.startsWith("|") && line.endsWith("|")) {
            flushList();
            tableRows.push(line);
            continue;
        } else {
            flushTable();
        }

        if (!line) {
            flushList();
            continue;
        }

        if (line.startsWith("#### ")) {
            flushList();
            html.push(`<h4>${renderInlineMarkdown(line.slice(5))}</h4>`);
            continue;
        }

        if (line.startsWith("### ")) {
            flushList();
            html.push(`<h3>${renderInlineMarkdown(line.slice(4))}</h3>`);
            continue;
        }

        if (line.startsWith("## ")) {
            flushList();
            html.push(`<h2>${renderInlineMarkdown(line.slice(3))}</h2>`);
            continue;
        }

        if (line.startsWith("# ")) {
            flushList();
            html.push(`<h2>${renderInlineMarkdown(line.slice(2))}</h2>`);
            continue;
        }

        if (line.startsWith("- ") || line.startsWith("* ") || line.startsWith("\u2022 ")) {
            listItems.push(`<li>${renderInlineMarkdown(line.replace(/^[-*\u2022]\s+/, ""))}</li>`);
            continue;
        }

        flushList();
        html.push(`<p>${renderInlineMarkdown(line)}</p>`);
    }

    flushList();
    flushTable();
    return html.join("");
}

function speechLocale(language = "auto") {
    const locales = {
        en: "en-IN",
        hi: "hi-IN",
        pa: "pa-IN",
        hinglish: "hi-IN",
        pinglish: "pa-IN"
    };
    // If language is explicitly chosen, use it.
    // If auto, prefer pa-IN in GNDEC context to avoid English forced phonetic corruption
    return locales[language] || "pa-IN";
}

function inferSpeechLocale(text, fallback = "auto") {
    const value = String(text || "");
    if (/[\u0A00-\u0A7F]/.test(value)) return "pa-IN";
    if (/[\u0900-\u0963\u0970-\u097F]/.test(value)) return "hi-IN";
    if (fallback === "pa" || fallback === "pinglish") return "pa-IN";
    if (fallback === "hi" || fallback === "hinglish") return "hi-IN";
    if (fallback === "en") return "en-IN";
    return speechLocale(languageSelect?.value || "auto");
}

function cleanTextForSpeech(text) {
    return String(text || "")
        .replace(/https?:\/\/\S+/g, "")
        .replace(/\[([^\]]+)\]\([^\)]+\)/g, "$1")
        .replace(/<[^>]+>/g, " ")
        .replace(/#{1,6}\s*/g, "")
        .replace(/[\*#_`~]/g, "")
        .replace(/\|[\s\-:]+\|/g, " ")
        .replace(/\|/g, ", ")
        .replace(/^[ \t]*[\u2022\-\*\+]\s*/gm, "")
        .replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]|[\u2600-\u27BF]/g, "")
        .replace(/\bGNDEC\b/g, "G.N.D.E.C.")
        .replace(/\bGNE\b/g, "G.N.E.")
        .replace(/\bCSE\b/g, "C.S.E.")
        .replace(/\bECE\b/g, "E.C.E.")
        .replace(/\bEE\b/g, "E.E.")
        .replace(/\bIT\b/g, "I.T.")
        .replace(/\bME\b/g, "Mechanical Engineering")
        .replace(/\bCE\b/g, "Civil Engineering")
        .replace(/\bHOD\b/g, "H.O.D.")
        .replace(/\bMST\b/g, "M.S.T.")
        .replace(/\bMSE\b/g, "M.S.E.")
        .replace(/\bESE\b/g, "End Semester Exam")
        .replace(/\bTPO\b/g, "Training and Placement")
        .replace(/[₹]\s*([0-9,]+)/g, "Rupees $1")
        .replace(/\bRs\.?\s*([0-9,]+)/g, "Rupees $1")
        .replace(/(\d+)\s*%/g, "$1 percent")
        .replace(/\s+/g, " ")
        .trim();
}

class AudioStreamQueue {
    constructor() {
        this.queue = [];
        this.currentIndex = -1;
        this.currentAudio = null;
        this.state = "idle"; // "idle" | "speaking" | "paused" | "stopped"
        this.isStreamActive = false;
        this.currentLang = "en";
        this.activeToolbar = null;
        this.abortController = null;
        this.isSpeechSynthesis = false;
        this.currentUtterance = null;
        this.fullSpokenText = "";
    }

    startNewSession(toolbar, lang = "auto", abortController = null) {
        this.stop();
        this.queue = [];
        this.currentIndex = -1;
        this.currentAudio = null;
        this.state = "idle";
        this.isStreamActive = true;
        this.currentLang = lang || "auto";
        this.activeToolbar = toolbar;
        this.abortController = abortController;
        this.fullSpokenText = "";
        this.isSpeechSynthesis = false;
        this.currentUtterance = null;
    }

    enqueueChunk(sentence, lang, index) {
        if (!sentence || this.state === "stopped") return;

        const clean = cleanTextForSpeech(sentence);
        if (!clean) return;

        const locale = inferSpeechLocale(clean, lang || this.currentLang);
        const shortLang = locale.split("-")[0];
        const ttsUrl = `/api/tts?text=${encodeURIComponent(clean)}&lang=${encodeURIComponent(shortLang)}`;

        const audio = new Audio();
        audio.preload = "auto";
        audio.src = ttsUrl;

        const item = {
            sentence: clean,
            lang: shortLang,
            locale: locale,
            index: index !== undefined ? index : this.queue.length,
            audio: audio,
        };

        this.queue.push(item);
        this.fullSpokenText += (this.fullSpokenText ? " " : "") + clean;

        if (this.state === "idle") {
            this.state = "speaking";
            this.updateUI();
            this.playNext();
        } else if (this.state === "speaking" && !this.currentAudio && !this.isSpeechSynthesis) {
            this.playNext();
        }
    }

    playNext() {
        if (this.state === "paused" || this.state === "stopped") {
            return;
        }

        if (this.currentIndex + 1 < this.queue.length) {
            this.currentIndex += 1;
            const item = this.queue[this.currentIndex];
            this.currentAudio = item.audio;
            this.state = "speaking";
            this.updateUI();

            const onEnded = () => {
                this.currentAudio = null;
                this.playNext();
            };

            const onError = (err) => {
                console.warn(`Server audio error on chunk ${item.index}, fallback to browser speech synthesis:`, err);
                this.currentAudio = null;
                this.speakBrowserChunk(item.sentence, item.locale, onEnded);
            };

            this.currentAudio.onended = onEnded;
            this.currentAudio.onerror = onError;

            const playPromise = this.currentAudio.play();
            if (playPromise !== undefined) {
                playPromise.catch((err) => {
                    if (this.state === "paused" || this.state === "stopped") {
                        return;
                    }
                    console.warn("Audio playback exception:", err);
                    onError(err);
                });
            }
        } else {
            this.currentAudio = null;
            if (!this.isStreamActive) {
                this.state = "idle";
                this.updateUI();
            }
        }
    }

    speakBrowserChunk(cleanText, locale, callback) {
        if (!("speechSynthesis" in window)) {
            if (callback) callback();
            return;
        }

        try {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(cleanText);
            utterance.lang = locale;
            utterance.rate = 0.95;

            const voices = window.speechSynthesis.getVoices();
            let selectedVoice = null;
            const targetLocale = (locale || "en-IN").toLowerCase().replace("_", "-");

            if (targetLocale.startsWith("pa")) {
                selectedVoice = voices.find(v => (v.lang && v.lang.toLowerCase().startsWith("pa")) || /punjabi|ਪੰਜਾਬੀ/i.test(v.name));
            } else if (targetLocale.startsWith("hi")) {
                selectedVoice = voices.find(v => (v.lang && v.lang.toLowerCase().startsWith("hi")) || /hindi|हिन्दी|kalpana|hemant/i.test(v.name));
            } else {
                selectedVoice = voices.find(v => (v.lang && v.lang.toLowerCase() === "en-in") || /india|indian|ravi|heera|neerja/i.test(v.name));
                if (!selectedVoice) {
                    selectedVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith("en"));
                }
            }

            if (!selectedVoice && voices.length > 0) {
                selectedVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith(targetLocale.slice(0, 2))) || voices[0];
            }

            if (selectedVoice) utterance.voice = selectedVoice;
            utterance.rate = 0.98;

            this.isSpeechSynthesis = true;
            this.currentUtterance = utterance;

            utterance.onend = () => {
                this.isSpeechSynthesis = false;
                this.currentUtterance = null;
                if (callback) callback();
            };
            utterance.onerror = () => {
                this.isSpeechSynthesis = false;
                this.currentUtterance = null;
                if (callback) callback();
            };

            window.speechSynthesis.speak(utterance);
        } catch (e) {
            this.isSpeechSynthesis = false;
            this.currentUtterance = null;
            if (callback) callback();
        }
    }

    pause() {
        if (this.state !== "speaking") return;
        this.state = "paused";

        if (this.currentAudio && !this.currentAudio.paused) {
            try {
                this.currentAudio.pause();
            } catch (e) {
                console.warn("Error pausing audio:", e);
            }
        }

        if (this.isSpeechSynthesis && "speechSynthesis" in window) {
            try {
                window.speechSynthesis.pause();
            } catch (e) {}
        }

        this.updateUI();
    }

    resume() {
        if (this.state !== "paused") return;
        this.state = "speaking";

        if (this.currentAudio) {
            try {
                const playPromise = this.currentAudio.play();
                if (playPromise !== undefined) {
                    playPromise.catch((err) => {
                        console.warn("Resume play error:", err);
                        this.playNext();
                    });
                }
            } catch (e) {
                console.warn("Resume exception:", e);
                this.playNext();
            }
        } else if (this.isSpeechSynthesis && "speechSynthesis" in window) {
            try {
                window.speechSynthesis.resume();
            } catch (e) {
                this.playNext();
            }
        } else {
            this.playNext();
        }

        this.updateUI();
    }

    stop() {
        this.state = "stopped";

        if (this.currentAudio) {
            try {
                this.currentAudio.pause();
                this.currentAudio.currentTime = 0;
            } catch (e) {}
            this.currentAudio = null;
        }

        if ("speechSynthesis" in window) {
            try {
                window.speechSynthesis.cancel();
            } catch (e) {}
        }
        this.isSpeechSynthesis = false;
        this.currentUtterance = null;

        this.queue = [];
        this.currentIndex = -1;

        if (this.abortController) {
            try {
                this.abortController.abort();
            } catch (e) {}
            this.abortController = null;
        }
        this.isStreamActive = false;

        this.updateUI();
    }

    onStreamDone(fullText) {
        this.isStreamActive = false;
        if (fullText) this.fullSpokenText = fullText;
        if (!this.currentAudio && !this.isSpeechSynthesis && (this.currentIndex >= this.queue.length - 1 || this.queue.length === 0)) {
            this.state = "idle";
            this.updateUI();
        }
    }

    getLangLabel() {
        const shortLang = (this.currentLang || "auto").split("-")[0];
        if (shortLang === "pa") return "ਪੰਜਾਬੀ";
        if (shortLang === "hi") return "हिंदी";
        if (shortLang === "en") return "English";
        return "";
    }

    updateUI() {
        updateVoiceAssistantUI(this.state, this.getLangLabel(), this.activeToolbar);
        if (window.set3DActivity) {
            window.set3DActivity(this.state === "speaking" ? "speaking" : "idle");
        }
    }
}

const voiceQueue = new AudioStreamQueue();

function updateVoiceAssistantUI(state, langName, activeToolbar) {
    // 1. Keep top voice player hidden so header stays minimal and uncluttered
    if (topVoicePlayer) {
        topVoicePlayer.hidden = true;
    }

    // 2. Clear bottom voice status indicator when not listening via mic
    if (voiceStatus && (voiceStatus.textContent.includes("Speaking") || voiceStatus.textContent.includes("Paused"))) {
        voiceStatus.textContent = "";
    }

    // 3. Update per-message speaker icon toolbar
    document.querySelectorAll(".message-voice-toolbar").forEach((tb) => {
        const wave = tb.querySelector(".voice-soundwave");
        const statusSpan = tb.querySelector(".voice-player-status");
        const prBtn = tb.querySelector(".pause-btn, .resume-btn");
        const stBtn = tb.querySelector(".stop-btn");
        const repBtn = tb.querySelector(".replay-btn");

        if (tb === activeToolbar && (state === "speaking" || state === "paused")) {
            tb.dataset.wasPlayed = "true";
            if (wave) {
                wave.style.display = state === "speaking" ? "inline-flex" : "none";
                wave.classList.toggle("paused", state === "paused");
            }
            if (statusSpan) {
                statusSpan.style.display = "none";
            }
            if (prBtn) {
                prBtn.style.display = "inline-flex";
                const isPaused = state === "paused";
                prBtn.className = `voice-bubble-btn ${isPaused ? "resume-btn" : "pause-btn"}`;
                prBtn.innerHTML = isPaused
                    ? '<span class="btn-icon">▶</span> <span class="btn-label">Resume</span>'
                    : '<span class="btn-icon">⏸</span> <span class="btn-label">Pause</span>';
                prBtn.title = isPaused ? "Resume playback" : "Pause playback";
            }
            if (stBtn) stBtn.style.display = "inline-flex";
            if (repBtn) repBtn.style.display = "none";
        } else {
            if (wave) wave.style.display = "none";
            if (statusSpan) statusSpan.style.display = "none";
            if (prBtn) prBtn.style.display = "none";
            if (stBtn) stBtn.style.display = "none";
            if (repBtn) {
                repBtn.style.display = "inline-flex";
                repBtn.innerHTML = '<span class="btn-icon">🔊</span>';
            }
        }
    });
}

function createMessageVoiceToolbar(parentWrap, getTextFn, getLangFn) {
    const toolbar = document.createElement("div");
    toolbar.className = "message-voice-toolbar";

    const soundwave = document.createElement("div");
    soundwave.className = "voice-soundwave";
    soundwave.innerHTML = "<span></span><span></span><span></span>";
    soundwave.style.display = "none";

    const statusSpan = document.createElement("span");
    statusSpan.className = "voice-player-status";
    statusSpan.style.display = "none";
    statusSpan.textContent = "";

    const pauseResumeBtn = document.createElement("button");
    pauseResumeBtn.type = "button";
    pauseResumeBtn.className = "voice-bubble-btn pause-btn";
    pauseResumeBtn.innerHTML = '<span class="btn-icon">⏸</span> <span class="btn-label">Pause</span>';
    pauseResumeBtn.title = "Pause playback";
    pauseResumeBtn.style.display = "none";

    const stopBtn = document.createElement("button");
    stopBtn.type = "button";
    stopBtn.className = "voice-bubble-btn stop-btn";
    stopBtn.innerHTML = '<span class="btn-icon">■</span> <span class="btn-label">Stop</span>';
    stopBtn.title = "Stop playback";
    stopBtn.style.display = "none";

    const replayBtn = document.createElement("button");
    replayBtn.type = "button";
    replayBtn.className = "voice-bubble-btn replay-btn";
    replayBtn.innerHTML = '<span class="btn-icon">🔊</span>';
    replayBtn.title = "Speak this response";

    toolbar.appendChild(soundwave);
    toolbar.appendChild(statusSpan);
    toolbar.appendChild(pauseResumeBtn);
    toolbar.appendChild(stopBtn);
    toolbar.appendChild(replayBtn);
    parentWrap.appendChild(toolbar);

    pauseResumeBtn.addEventListener("click", () => {
        if (voiceQueue.state === "speaking") {
            voiceQueue.pause();
        } else if (voiceQueue.state === "paused") {
            voiceQueue.resume();
        }
    });

    stopBtn.addEventListener("click", () => {
        voiceQueue.stop();
    });

    replayBtn.addEventListener("click", () => {
        const text = (getTextFn ? getTextFn() : "").trim();
        const lang = (getLangFn ? getLangFn() : languageSelect?.value) || "auto";
        if (text) {
            replayMessage(text, lang, toolbar);
        }
    });

    return toolbar;
}

function stopAllSpeech() {
    voiceQueue.stop();
    if (stopSpeechBtn) {
        stopSpeechBtn.hidden = true;
    }
    if (voiceStatus && (voiceStatus.textContent.includes("Speaking") || voiceStatus.textContent.includes("Paused"))) {
        voiceStatus.textContent = "";
    }
}

function replayMessage(text, lang, toolbar) {
    if (!text) return;
    voiceQueue.stop();
    voiceQueue.startNewSession(toolbar, lang);

    const clean = cleanTextForSpeech(text);
    if (!clean) return;

    const rawSentences = clean.match(/[^.!?।\n]+[.!?।\n]+/g) || [clean];
    const sentences = rawSentences.map(s => s.trim()).filter(Boolean);
    if (!sentences.length) sentences.push(clean);

    for (let i = 0; i < sentences.length; i++) {
        voiceQueue.enqueueChunk(sentences[i], lang, i);
    }
    voiceQueue.onStreamDone(clean);
}

function speakReply(text, lang = "auto", targetButton = null) {
    if (!text) return;
    const toolbar = targetButton?.closest(".message-voice-toolbar") || null;
    replayMessage(text, lang, toolbar);
}

function updateAutoSpeakUI() {
    if (!autoSpeakToggle) return;
    autoSpeakToggle.classList.toggle("active", autoSpeakEnabled);
    const iconEl = autoSpeakToggle.querySelector(".voice-toggle-icon");
    if (iconEl) {
        iconEl.textContent = autoSpeakEnabled ? "🔊" : "🔇";
    }
    if (autoSpeakText) {
        autoSpeakText.textContent = autoSpeakEnabled ? "Voice: On" : "Voice: Off";
    }
    autoSpeakToggle.title = autoSpeakEnabled
        ? "Spoken replies enabled. Click to turn off."
        : "Spoken replies off. Click to enable.";
}

function setVoiceState(listening, message = "") {
    isListening = listening;
    if (voiceBtn) {
        voiceBtn.classList.toggle("voice-button-active", listening);
        voiceBtn.setAttribute("aria-label", listening ? "Stop voice input" : "Start voice input");
        voiceBtn.title = listening ? "Stop listening" : "Speak your question in English, Hindi, or Punjabi";
    }
    if (voiceBtnText) {
        voiceBtnText.textContent = listening ? "Listening…" : "Voice";
    }
    if (voiceStatus) voiceStatus.textContent = message;
    if (window.set3DActivity) {
        window.set3DActivity(listening ? "listening" : "idle");
    }
}

let activeMediaRecorder = null;
let activeAudioChunks = [];
let activeMediaStream = null;
let maxRecordTimer = null;

async function toggleVoiceInput() {
    // If currently recording via MediaRecorder, stop and transcribe
    if (activeMediaRecorder && activeMediaRecorder.state === "recording") {
        setVoiceState(false, "Processing voice…");
        activeMediaRecorder.stop();
        return;
    }

    // If currently listening via SpeechRecognition fallback
    if (isListening && speechRecognition) {
        cancelVoiceInput = true;
        speechRecognition.stop();
        return;
    }

    stopAllSpeech();
    cancelVoiceInput = false;

    const currentLang = languageSelect?.value || "auto";
    const langLabels = {
        "auto": "Auto",
        "pa": "ਪੰਜਾਬੀ (Punjabi)",
        "pinglish": "Pinglish",
        "hi": "हिंदी (Hindi)",
        "hinglish": "Hinglish",
        "en": "English"
    };
    const activeLabel = langLabels[currentLang] || currentLang;

    // 1. Try High-Definition Multimodal Voice Recording (MediaRecorder + Backend Gemini AI)
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            activeMediaStream = stream;
            activeAudioChunks = [];

            // Detect supported MIME type
            let mimeType = "audio/webm";
            if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) {
                mimeType = "audio/webm;codecs=opus";
            } else if (MediaRecorder.isTypeSupported("audio/mp4")) {
                mimeType = "audio/mp4";
            } else if (MediaRecorder.isTypeSupported("audio/ogg")) {
                mimeType = "audio/ogg";
            }

            const recorder = new MediaRecorder(stream, { mimeType });
            activeMediaRecorder = recorder;

            recorder.ondataavailable = (e) => {
                if (e.data && e.data.size > 0) {
                    activeAudioChunks.push(e.data);
                }
            };

            recorder.onstart = () => {
                setVoiceState(true, `🎙 Listening in ${activeLabel}… Speak now (click mic when done)`);
                if (window.attachLiveAudioAnalyser && activeMediaStream) {
                    window.attachLiveAudioAnalyser(activeMediaStream);
                }
                if (maxRecordTimer) clearTimeout(maxRecordTimer);
                maxRecordTimer = setTimeout(() => {
                    if (recorder.state === "recording") {
                        recorder.stop();
                    }
                }, 14000);
            };

            recorder.onstop = async () => {
                if (window.detachLiveAudioAnalyser) {
                    window.detachLiveAudioAnalyser();
                }
                if (maxRecordTimer) clearTimeout(maxRecordTimer);
                if (activeMediaStream) {
                    activeMediaStream.getTracks().forEach((track) => track.stop());
                    activeMediaStream = null;
                }
                activeMediaRecorder = null;

                if (cancelVoiceInput || activeAudioChunks.length === 0) {
                    setVoiceState(false, "");
                    return;
                }

                setVoiceState(false, `⏳ Transcribing ${activeLabel} speech…`);
                const audioBlob = new Blob(activeAudioChunks, { type: mimeType });
                activeAudioChunks = [];

                if (audioBlob.size < 500) {
                    setVoiceState(false, "No speech detected. Please click the mic and try again.");
                    return;
                }

                try {
                    const formData = new FormData();
                    formData.append("audio", audioBlob, "speech.webm");
                    formData.append("lang", currentLang);

                    const resp = await fetch("/api/speech/transcribe", {
                        method: "POST",
                        body: formData
                    });
                    const result = await resp.json();

                    if (result && result.success && result.transcript) {
                        const transcript = result.transcript.trim();
                        if (userInput) {
                            userInput.value = transcript;
                        }
                        setVoiceState(false, `✓ Captured: "${transcript}"`);
                        lastQueryWasVoice = true;
                        // Give student a brief moment to see their recognized words in the input box
                        setTimeout(() => {
                            if (userInput && userInput.value.trim() === transcript) {
                                sendMessage();
                            }
                        }, 900);
                    } else {
                        setVoiceState(false, "No speech recognized. Please speak clearly and try again.");
                    }
                } catch (err) {
                    console.error("Transcribe error:", err);
                    setVoiceState(false, "Voice recognition error. Please try again.");
                }
            };

            recorder.start(250);
            return;
        } catch (mediaErr) {
            console.warn("getUserMedia failed or not permitted, falling back to Web Speech API:", mediaErr);
        }
    }

    // 2. Fallback to Web Speech API SpeechRecognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        setVoiceState(false, "Voice input requires microphone access. Please allow mic permissions.");
        return;
    }

    const recognition = new SpeechRecognition();
    speechRecognition = recognition;
    const selectedLocale = speechLocale(currentLang);
    recognition.lang = selectedLocale;
    recognition.interimResults = true;
    recognition.continuous = false;
    let finalTranscript = "";

    recognition.onstart = () => {
        setVoiceState(true, `🎙 Listening in ${activeLabel}… Speak now`);
    };

    recognition.onresult = (event) => {
        let interimTranscript = "";
        for (let index = event.resultIndex; index < event.results.length; index += 1) {
            const transcript = event.results[index][0].transcript;
            if (event.results[index].isFinal) finalTranscript += transcript;
            else interimTranscript += transcript;
        }
        const currentDisplay = (finalTranscript || interimTranscript).trim();
        if (voiceStatus) voiceStatus.textContent = currentDisplay ? `🎙 "${currentDisplay}"` : `🎙 Listening in ${activeLabel}…`;
        if (userInput && currentDisplay) {
            userInput.value = currentDisplay;
        }
    };

    recognition.onerror = (event) => {
        const messages = {
            "not-allowed": "Microphone permission was not allowed. Please allow mic access in your browser settings.",
            "no-speech": "No voice detected. Please click the mic and try speaking again.",
            "network": "Voice recognition needs an active internet connection.",
        };
        setVoiceState(false, messages[event.error] || "Voice input could not start.");
    };

    recognition.onend = () => {
        const transcript = finalTranscript.trim();
        const shouldSend = transcript && !cancelVoiceInput;
        setVoiceState(false, shouldSend ? "✓ Voice captured. Sending…" : "");
        if (shouldSend) {
            userInput.value = transcript;
            lastQueryWasVoice = true;
            setTimeout(() => {
                sendMessage();
            }, 600);
        }
        speechRecognition = null;
    };

    try {
        recognition.start();
    } catch (error) {
        setVoiceState(false, "Voice input is already starting. Please try again.");
    }
}

function tryAutoOpen(meta) {
    if (!meta || !meta.auto_open || !meta.link || autoOpenedLinks.has(meta.link)) {
        return;
    }

    autoOpenedLinks.add(meta.link);
    const opened = window.open(meta.link, "_blank", "noopener,noreferrer");

    if (!opened) {
        console.warn("Popup blocked for auto-open link:", meta.link);
    }
}

function buildResourceCard(meta) {
    if (!meta || !meta.link) return "";

    const label = escapeHtml(
        meta.open_label || (meta.kind === "pdf" ? "Open PDF" : "Open Official Resource")
    );
    const title = meta.title ? `<h4>${escapeHtml(meta.title)}</h4>` : "";

    return `
        <div class="request-meta-card">
            ${title}
            <a href="${escapeHtml(meta.link)}" target="_blank" rel="noopener noreferrer">${label}</a>
        </div>
    `;
}

function renderRequestOutput(message, meta = null, loading = false) {
    if (!requestOutput) return;

    if (loading) {
        requestOutput.innerHTML = `
            <div class="request-response request-loading">
                <h3>Request Assistant</h3>
                <p>Preparing your request support...</p>
            </div>
        `;
        return;
    }

    requestOutput.innerHTML = `
        <div class="request-response">
            <h3>Request Assistant</h3>
            ${formatMessage(message)}
            ${buildResourceCard(meta)}
        </div>
    `;

    tryAutoOpen(meta);
}

function renderRequestHistoryItem(request) {
    if (!requestHistory || !request) return;

    const existing = requestHistory.querySelector(`[data-request-id="${request.request_id}"]`);
    if (existing) {
        existing.remove();
    }

    const item = document.createElement("div");
    item.className = "request-history-item";
    item.dataset.requestId = request.request_id || "";
    const statusClass = STATUS_CLASS[request.status] || "status-submitted";
    const statusLabel = request.status === "Submitted" ? "Pending" : (request.status || "Pending");
    const nextLabel = request.status === "Approved" ? "Approved" : (request.status === "Submitted" ? "Move to Review" : "Mark Approved");
    const datePart = (request.created_at || "").split(" ")[0] || "Today";

    item.innerHTML = `
        <div>
            <strong>${escapeHtml(request.request_type || "Request")}</strong>
            <div style="font-size:0.74rem; color:var(--text-muted); margin-top:2px;">
                ID: ${escapeHtml(request.request_id || "-")} &bull; ${escapeHtml(request.priority || "Normal")}
            </div>
        </div>
        <div style="color:var(--text-muted);">${escapeHtml(datePart)}</div>
        <div><span class="request-status-pill ${statusClass}">${escapeHtml(statusLabel)}</span></div>
        <div>
            <button type="button" class="lf-btn lf-btn-secondary request-status-btn" style="padding:4px 10px; font-size:0.76rem;" data-request-status="${escapeHtml(request.request_id || "")}" ${request.status === "Approved" ? "disabled" : ""}>
                ${escapeHtml(nextLabel)}
            </button>
        </div>
    `;

    requestHistory.prepend(item);
}

function renderRequestHistory(items) {
    if (!requestHistory) return;

    requestHistory.innerHTML = "";
    if (!items || !items.length) {
        requestHistory.innerHTML = `
            <div class="request-history-empty">
                No document requests submitted yet.
            </div>
        `;
        return;
    }

    items.forEach((item) => renderRequestHistoryItem(item));
}

function setRequestPanel(open) {
    if (open) {
        switchStudentPortalTab("requests");
    } else {
        switchStudentPortalTab("chat");
    }
}

function updateModuleUI(user = { role: "guest", name: "Guest" }) {
    activeUser = user || { role: "guest", name: "Guest" };
    const isStudent = activeUser.role === "student";

    if (accountButton) {
        accountButton.textContent = isStudent ? "Portal Home" : "← All Modules";
    }

    const headerRoleBadge = document.getElementById("headerRoleBadge");
    if (headerRoleBadge) {
        headerRoleBadge.textContent = isStudent ? `Student • ${activeUser.name || "Verified"}` : "Guest Access";
        headerRoleBadge.classList.toggle("role-student", isStudent);
    }

    const mobileMenuBtn = document.getElementById("mobileMenuBtn");
    if (mobileMenuBtn) {
        mobileMenuBtn.hidden = !isStudent;
    }

    const profileCardName = document.getElementById("profileCardName");
    const profileCardEmail = document.getElementById("profileCardEmail");
    if (profileCardName) profileCardName.textContent = activeUser.name || "GNDEC Student";
    if (profileCardEmail) profileCardEmail.textContent = activeUser.email || "student@gndec.ac.in";

    if (studentAccessNote) studentAccessNote.hidden = isStudent;
    if (topLostFoundBtn) topLostFoundBtn.hidden = !isStudent;
    if (topDocRequestBtn) topDocRequestBtn.hidden = !isStudent;

    // Student Portal Navigation Sidebar
    if (studentPortalNav) {
        studentPortalNav.hidden = !isStudent;
        if (isStudent) {
            if (studentPortalName) studentPortalName.textContent = activeUser.name || "GNDEC Student";
            if (studentPortalEmail) studentPortalEmail.textContent = activeUser.email || "";
            switchStudentPortalTab("chat");
            loadMyReports();
            loadStudentNotifications();
        }
    }

    const studentProfileSection = document.getElementById("studentProfileSection");
    const docReqSection = document.getElementById("docRequestSection");
    const academicMentorSection = document.getElementById("academicMentorSection");
    if (!isStudent) {
        if (lostFoundSection) lostFoundSection.hidden = true;
        if (studentProfileSection) studentProfileSection.hidden = true;
        if (docReqSection) docReqSection.hidden = true;
        if (academicMentorSection) academicMentorSection.hidden = true;
        if (workspace) workspace.hidden = false;
        const inputbar = document.querySelector(".inputbar");
        if (inputbar) inputbar.hidden = false;
    }

    if (isStudent) loadRequestHistory();
}

function openChatbot() {
    if (moduleLanding) moduleLanding.hidden = true;
    if (appShell) appShell.hidden = false;
    if (window.location.hash !== "#chatbot") {
        window.history.pushState({ view: "chatbot" }, "", "#chatbot");
    }
    userInput?.focus();
}

function returnToModules() {
    hideAuth();
    if (window.location.hash === "#chatbot") {
        window.history.back();
        return;
    }
    if (appShell) appShell.hidden = true;
    if (moduleLanding) moduleLanding.hidden = false;
}

function openModule(module) {
    if (module === "guest") {
        continueGuest();
    } else if (module === "student") {
        renderStudentMode("signin");
        showAuth("student");
    } else {
        showAuth("admin");
    }
}

function showAuth(view = "chooser") {
    if (!authModal) return;
    if (moduleLanding && (!appShell || appShell.hidden)) {
        moduleLanding.hidden = true;
    }
    authModal.classList.add("auth-modal-open");
    authModal.setAttribute("aria-hidden", "false");
    if (authChooser) authChooser.hidden = true;
    studentAuthForm.hidden = view !== "student";
    adminAuthForm.hidden = view !== "admin";
}

function hideAuth() {
    if (!authModal) return;
    authModal.classList.remove("auth-modal-open");
    authModal.setAttribute("aria-hidden", "true");
    if (moduleLanding && (!appShell || appShell.hidden)) {
        moduleLanding.hidden = false;
    }
}

// --- Modern Auth State & Helpers ---
const studentAuthAlert = document.getElementById("studentAuthAlert");
const studentAlertIcon = document.getElementById("studentAlertIcon");
const studentHeaderBadge = document.getElementById("studentHeaderBadge");
const studentFormSubtext = document.getElementById("studentFormSubtext");
const authSwitch = document.getElementById("authSwitch");
const signupFieldsGroup = document.getElementById("signupFieldsGroup");
const studentPhone = document.getElementById("studentPhone");
const forgotPasswordRow = document.getElementById("forgotPasswordRow");
const forgotPasswordBtn = document.getElementById("forgotPasswordBtn");
const forgotPasswordSection = document.getElementById("forgotPasswordSection");
const forgotSendOtpBtn = document.getElementById("forgotSendOtpBtn");
const resetNewPasswordSection = document.getElementById("resetNewPasswordSection");
const verifyOtpSection = document.getElementById("verifyOtpSection");
const verifyOtpBtn = document.getElementById("verifyOtpBtn");
const verifyTargetEmail = document.getElementById("verifyTargetEmail");
const resetOtpCode = document.getElementById("resetOtpCode");
const resetNewPassword = document.getElementById("resetNewPassword");
const resetConfirmPassword = document.getElementById("resetConfirmPassword");
const resetSubmitBtn = document.getElementById("resetSubmitBtn");
const resetResendBtn = document.getElementById("resetResendBtn");
const mainAuthActionGroup = document.getElementById("mainAuthActionGroup");
const studentSubmitText = document.getElementById("studentSubmitText");
const footerSigninPrompt = document.getElementById("footerSigninPrompt");
const footerSignupPrompt = document.getElementById("footerSignupPrompt");
const footerForgotPrompt = document.getElementById("footerForgotPrompt");
const adminAuthAlert = document.getElementById("adminAuthAlert");
const adminSubmitBtn = document.getElementById("adminSubmitBtn");

let currentResetEmail = "";
let currentResetToken = "";
let resetCooldownTimer = null;
let resetCooldownSeconds = 0;

function startResetCooldown(seconds = 45) {
    if (resetCooldownTimer) clearInterval(resetCooldownTimer);
    resetCooldownSeconds = seconds;
    if (resetResendBtn) {
        resetResendBtn.disabled = true;
        resetResendBtn.textContent = `Resend Code (${resetCooldownSeconds}s)`;
    }
    resetCooldownTimer = setInterval(() => {
        resetCooldownSeconds -= 1;
        if (resetCooldownSeconds <= 0) {
            clearInterval(resetCooldownTimer);
            resetCooldownTimer = null;
            if (resetResendBtn) {
                resetResendBtn.disabled = false;
                resetResendBtn.textContent = "Didn't receive code? Resend Code";
            }
        } else if (resetResendBtn) {
            resetResendBtn.textContent = `Resend Code (${resetCooldownSeconds}s)`;
        }
    }, 1000);
}

function setAuthAlert(msg, type = "error") {
    if (studentAuthMessage) studentAuthMessage.textContent = msg;
    if (studentAuthAlert) {
        studentAuthAlert.hidden = !msg;
        studentAuthAlert.className = `auth-alert ${type === "success" ? "auth-alert-success" : "auth-alert-error"}`;
    }
    if (studentAlertIcon) {
        studentAlertIcon.textContent = type === "success" ? "✓" : "⚠️";
    }
}

function setBtnLoading(button, isLoading, originalText = "") {
    if (!button) return;
    button.disabled = isLoading;
    const spinner = button.querySelector(".btn-spinner");
    const textSpan = button.querySelector(".btn-text");
    if (spinner) spinner.hidden = !isLoading;
    if (textSpan && originalText) textSpan.textContent = originalText;
}

function renderStudentMode(mode = "signin") {
    studentMode = mode;
    setAuthAlert("");

    // Reset forgot/verify/reset sections
    if (forgotPasswordSection) forgotPasswordSection.hidden = true;
    if (verifyOtpSection) verifyOtpSection.hidden = true;
    if (resetNewPasswordSection) resetNewPasswordSection.hidden = true;
    if (otpSection) otpSection.hidden = true;

    // Active button in auth switch
    document.querySelectorAll("[data-student-mode]").forEach((btn) => {
        btn.classList.toggle("auth-switch-active", btn.dataset.studentMode === mode);
    });

    if (mode === "signin") {
        if (studentHeaderBadge) studentHeaderBadge.textContent = "🎓 Student Portal";
        if (studentFormTitle) studentFormTitle.textContent = "Student Sign In";
        if (studentFormSubtext) studentFormSubtext.textContent = "Enter your registered college email and password to access the Student Portal.";
        if (authSwitch) authSwitch.hidden = false;
        if (signupFieldsGroup) signupFieldsGroup.hidden = true;
        if (studentEmailWrap) studentEmailWrap.hidden = false;
        if (studentPasswordWrap) studentPasswordWrap.hidden = false;
        if (forgotPasswordRow) forgotPasswordRow.hidden = false;
        if (mainAuthActionGroup) mainAuthActionGroup.hidden = false;
        if (studentSubmitText) studentSubmitText.textContent = "Sign In";
        if (footerSigninPrompt) footerSigninPrompt.hidden = false;
        if (footerSignupPrompt) footerSignupPrompt.hidden = true;
        if (footerForgotPrompt) footerForgotPrompt.hidden = true;
    } else if (mode === "signup") {
        if (studentHeaderBadge) studentHeaderBadge.textContent = "🎓 Student Portal";
        if (studentFormTitle) studentFormTitle.textContent = "Create Student Account";
        if (studentFormSubtext) studentFormSubtext.textContent = "Join the GNDEC Student Portal to access Lost & Found, Document Requests & AI Helpdesk.";
        if (authSwitch) authSwitch.hidden = false;
        if (signupFieldsGroup) signupFieldsGroup.hidden = false;
        if (studentEmailWrap) studentEmailWrap.hidden = false;
        if (studentPasswordWrap) studentPasswordWrap.hidden = false;
        if (forgotPasswordRow) forgotPasswordRow.hidden = true;
        if (mainAuthActionGroup) mainAuthActionGroup.hidden = false;
        if (studentSubmitText) studentSubmitText.textContent = "Create Account";
        if (footerSigninPrompt) footerSigninPrompt.hidden = true;
        if (footerSignupPrompt) footerSignupPrompt.hidden = false;
        if (footerForgotPrompt) footerForgotPrompt.hidden = true;
    } else if (mode === "forgot") {
        if (studentHeaderBadge) studentHeaderBadge.textContent = "🔑 Account Recovery";
        if (studentFormTitle) studentFormTitle.textContent = "Forgot Password";
        if (studentFormSubtext) studentFormSubtext.textContent = "Enter your registered student email. We will send a 6-digit verification code to reset your password.";
        if (authSwitch) authSwitch.hidden = true;
        if (signupFieldsGroup) signupFieldsGroup.hidden = true;
        if (studentEmailWrap) studentEmailWrap.hidden = false;
        if (studentPasswordWrap) studentPasswordWrap.hidden = true;
        if (forgotPasswordRow) forgotPasswordRow.hidden = true;
        if (forgotPasswordSection) forgotPasswordSection.hidden = false;
        if (mainAuthActionGroup) mainAuthActionGroup.hidden = true;
        if (footerSigninPrompt) footerSigninPrompt.hidden = true;
        if (footerSignupPrompt) footerSignupPrompt.hidden = true;
        if (footerForgotPrompt) footerForgotPrompt.hidden = false;
        if (studentEmail) studentEmail.focus();
    } else if (mode === "verify-otp") {
        if (studentHeaderBadge) studentHeaderBadge.textContent = "✉️ Verification Code";
        if (studentFormTitle) studentFormTitle.textContent = "Enter Verification Code";
        if (studentFormSubtext) studentFormSubtext.textContent = "A 6-digit verification code has been sent to your registered email.";
        if (authSwitch) authSwitch.hidden = true;
        if (signupFieldsGroup) signupFieldsGroup.hidden = true;
        if (studentEmailWrap) studentEmailWrap.hidden = true;
        if (studentPasswordWrap) studentPasswordWrap.hidden = true;
        if (forgotPasswordRow) forgotPasswordRow.hidden = true;
        if (verifyOtpSection) verifyOtpSection.hidden = false;
        if (mainAuthActionGroup) mainAuthActionGroup.hidden = true;
        if (footerSigninPrompt) footerSigninPrompt.hidden = true;
        if (footerSignupPrompt) footerSignupPrompt.hidden = true;
        if (footerForgotPrompt) footerForgotPrompt.hidden = false;
        if (resetOtpCode) {
            resetOtpCode.value = "";
            resetOtpCode.focus();
        }
    } else if (mode === "reset-password") {
        if (studentHeaderBadge) studentHeaderBadge.textContent = "🔒 Set New Password";
        if (studentFormTitle) studentFormTitle.textContent = "Create New Password";
        if (studentFormSubtext) studentFormSubtext.textContent = "Your code was verified successfully. Choose a strong new password for your account.";
        if (authSwitch) authSwitch.hidden = true;
        if (signupFieldsGroup) signupFieldsGroup.hidden = true;
        if (studentEmailWrap) studentEmailWrap.hidden = true;
        if (studentPasswordWrap) studentPasswordWrap.hidden = true;
        if (forgotPasswordRow) forgotPasswordRow.hidden = true;
        if (resetNewPasswordSection) resetNewPasswordSection.hidden = false;
        if (mainAuthActionGroup) mainAuthActionGroup.hidden = true;
        if (footerSigninPrompt) footerSigninPrompt.hidden = true;
        if (footerSignupPrompt) footerSignupPrompt.hidden = true;
        if (footerForgotPrompt) footerForgotPrompt.hidden = false;
        if (resetNewPassword) {
            resetNewPassword.value = "";
            resetNewPassword.focus();
        }
        if (resetConfirmPassword) {
            resetConfirmPassword.value = "";
        }
    }
}

function toggleStudentOtpMode() {
    studentUseOtpMode = true;
}

async function getSession() {
    try {
        const response = await fetch("/auth/session");
        const data = await response.json();
        updateModuleUI(data.user);
    } catch (error) {
        console.error("Session check failed:", error);
        updateModuleUI();
    }
}

async function continueGuest() {
    const response = await fetch("/auth/guest", { method: "POST" });
    const data = await response.json();
    updateModuleUI(data.user);
    hideAuth();
    openChatbot();
}

async function submitStudentAuth(event) {
    event.preventDefault();
    setAuthAlert("");

    const email = studentEmail?.value?.trim() || "";
    const password = studentPassword?.value || "";
    const fullName = studentFullName?.value?.trim() || "";
    const phone = studentPhone?.value?.trim() || "";
    const submitBtn = studentSubmitButton || studentOtpButton;

    // 1. SIGN IN FLOW
    if (studentMode === "signin") {
        if (!email) {
            setAuthAlert("Please enter your registered student email or phone.");
            studentEmail?.focus();
            return;
        }
        if (!password) {
            setAuthAlert("Please enter your password.");
            studentPassword?.focus();
            return;
        }

        setBtnLoading(submitBtn, true, "Signing In...");
        try {
            const res = await fetch("/auth/student/sign-in", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password }),
            });
            const data = await res.json();
            if (res.ok) {
                updateModuleUI(data.user);
                hideAuth();
                studentAuthForm.reset();
                renderStudentMode("signin");
                openChatbot();
            } else {
                setAuthAlert(data.message || "Invalid credentials. Please try again.");
            }
        } catch (e) {
            setAuthAlert("Could not contact the authentication service. Please check your network connection.");
        } finally {
            setBtnLoading(submitBtn, false, "Sign In");
        }
        return;
    }

    // 2. SIGN UP FLOW
    if (studentMode === "signup") {
        if (!fullName || fullName.length < 2) {
            setAuthAlert("Please enter your full name (at least 2 characters).");
            studentFullName?.focus();
            return;
        }
        if (!email || !email.includes("@") || !email.includes(".")) {
            setAuthAlert("Please enter a valid college email address.");
            studentEmail?.focus();
            return;
        }
        if (!password || password.length < 6) {
            setAuthAlert("Password must have at least 6 characters.");
            studentPassword?.focus();
            return;
        }

        setBtnLoading(submitBtn, true, "Creating Account...");
        try {
            const res = await fetch("/auth/student/sign-up", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    full_name: fullName,
                    email,
                    password,
                    phone: phone || ""
                }),
            });
            const data = await res.json();
            if (res.ok) {
                updateModuleUI(data.user);
                hideAuth();
                studentAuthForm.reset();
                renderStudentMode("signin");
                openChatbot();
            } else {
                setAuthAlert(data.message || "Registration failed. Please check your details.");
            }
        } catch (e) {
            setAuthAlert("Could not contact the authentication service. Please try again.");
        } finally {
            setBtnLoading(submitBtn, false, "Create Account");
        }
        return;
    }
}

// ========================================================
// Student Portal Tab & Lost/Found Controller
// ========================================================
function switchStudentPortalTab(tabName) {
    document.querySelectorAll(".portal-tab-btn").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.portalTab === tabName);
    });

    if (studentPortalNav) {
        studentPortalNav.classList.remove("sidebar-open");
    }

    const inputbar = document.querySelector(".inputbar");
    const studentProfileSection = document.getElementById("studentProfileSection");
    const docReqSection = document.getElementById("docRequestSection");
    const academicMentorSection = document.getElementById("academicMentorSection");

    if (tabName === "chat") {
        if (workspace) workspace.hidden = false;
        if (inputbar) inputbar.hidden = false;
        if (lostFoundSection) lostFoundSection.hidden = true;
        if (studentProfileSection) studentProfileSection.hidden = true;
        if (docReqSection) docReqSection.hidden = true;
        if (academicMentorSection) academicMentorSection.hidden = true;
    } else if (tabName === "lost-found") {
        if (workspace) workspace.hidden = true;
        if (inputbar) inputbar.hidden = true;
        if (lostFoundSection) lostFoundSection.hidden = false;
        if (studentProfileSection) studentProfileSection.hidden = true;
        if (docReqSection) docReqSection.hidden = true;
        if (academicMentorSection) academicMentorSection.hidden = true;
        loadMyReports();
        loadStudentNotifications();
    } else if (tabName === "requests") {
        if (workspace) workspace.hidden = true;
        if (inputbar) inputbar.hidden = true;
        if (lostFoundSection) lostFoundSection.hidden = true;
        if (studentProfileSection) studentProfileSection.hidden = true;
        if (docReqSection) docReqSection.hidden = false;
        if (academicMentorSection) academicMentorSection.hidden = true;
        loadRequestHistory();
    } else if (tabName === "academic-mentor") {
        if (workspace) workspace.hidden = true;
        if (inputbar) inputbar.hidden = true;
        if (lostFoundSection) lostFoundSection.hidden = true;
        if (studentProfileSection) studentProfileSection.hidden = true;
        if (docReqSection) docReqSection.hidden = true;
        if (academicMentorSection) academicMentorSection.hidden = false;
        if (typeof loadAcademicData === "function") {
            loadAcademicData();
        } else if (typeof loadAcademicProfile === "function") {
            loadAcademicProfile();
        }
    } else if (tabName === "profile") {
        if (workspace) workspace.hidden = true;
        if (inputbar) inputbar.hidden = true;
        if (lostFoundSection) lostFoundSection.hidden = true;
        if (studentProfileSection) studentProfileSection.hidden = false;
        if (docReqSection) docReqSection.hidden = true;
        if (academicMentorSection) academicMentorSection.hidden = true;
    }
}

function switchLfSubtab(subtabName) {
    document.querySelectorAll(".lf-subnav-btn").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.lfTab === subtabName);
    });

    const vLost = document.getElementById("lfViewReportLost");
    const vFound = document.getElementById("lfViewReportFound");
    const vReports = document.getElementById("lfViewMyReports");
    const vNotifs = document.getElementById("lfViewNotifications");

    if (vLost) vLost.hidden = subtabName !== "report-lost";
    if (vFound) vFound.hidden = subtabName !== "report-found";
    if (vReports) vReports.hidden = subtabName !== "my-reports";
    if (vNotifs) vNotifs.hidden = subtabName !== "notifications";

    if (subtabName === "my-reports") loadMyReports();
    if (subtabName === "notifications") loadStudentNotifications();
}

function showLfAlert(message, type = "success") {
    if (!lfAlert) return;
    lfAlert.hidden = false;
    lfAlert.className = `lf-alert ${type === "error" ? "alert-error" : (type === "info" ? "alert-info" : "")}`;
    lfAlert.innerHTML = message;
    lfAlert.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function loadMyReports() {
    if (!myReportsList) return;
    try {
        const res = await fetch("/api/student/lost-found/my-reports");
        if (res.status === 401 || res.status === 403) {
            myReportsList.innerHTML = `<div class="lf-empty-state">Please sign in as a student to view your reports.</div>`;
            return;
        }
        const data = await res.json();
        const reports = data.reports || [];

        if (myReportsCountBadge) myReportsCountBadge.textContent = reports.length;

        if (!reports.length) {
            myReportsList.innerHTML = `
                <div class="lf-empty-state">
                    You have not reported any lost or found items yet.<br/>
                    Use the tabs above to report a misplaced or discovered item on campus.
                </div>
            `;
            return;
        }

        myReportsList.innerHTML = reports.map((item) => {
            const isFound = item.type === "found";
            const statusSlug = (item.status || "Reported").replace(/[\s\/]+/g, "-");
            const isMatchPending = item.status === "Matching";
            const isVerified = item.status === "Match Verified" || item.status === "Ready for Collection";
            const isResolved = item.status === "Collected/Resolved";

            let trackingHtml = "";
            if (isMatchPending) {
                const pendingDesk = item.collection_location || "CSE Department Office";
                const deskLabel = isFound ? "Expected Custody / Drop-off Point:" : "Expected Collection Point:";
                trackingHtml = `
                    <div class="lf-tracking-box lf-tracking-matching">
                        <strong>⚡ Potential Match Found — Pending Admin Verification</strong>
                        <p>Our automated campus matching system has identified a potential match for this item. College administration is currently reviewing the details.</p>
                        <p style="margin-top:6px; font-size:0.84rem; color:var(--accent-cyan);"><strong>🏢 ${deskLabel}</strong> ${escapeHtml(pendingDesk)} (after verification)</p>
                    </div>
                `;
            } else if (isVerified) {
                const desk = item.collection_location || "CSE Department Office";
                if (isFound) {
                    const instructions = item.collection_instructions && !item.collection_instructions.toLowerCase().includes("collect it")
                        ? item.collection_instructions
                        : `Thank you for reporting this found item! The rightful owner has been identified and verified by Administration. Custody location: ${desk}.`;
                    trackingHtml = `
                        <div class="lf-tracking-box lf-tracking-verified">
                            <strong>🎉 Match Verified &amp; Owner Identified!</strong>
                            <div class="lf-tracking-instructions">
                                <p><strong>Custody / Drop-off Desk:</strong> ${escapeHtml(desk)}</p>
                                <p><strong>Status:</strong> ${escapeHtml(instructions)}</p>
                            </div>
                        </div>
                    `;
                } else {
                    const instructions = item.collection_instructions || `Please collect it from ${desk} with your original GNDEC Student ID card.`;
                    trackingHtml = `
                        <div class="lf-tracking-box lf-tracking-verified">
                            <strong>🎉 Match Verified by College Administration!</strong>
                            <div class="lf-tracking-instructions">
                                <p><strong>Collection Desk:</strong> ${escapeHtml(desk)}</p>
                                <p><strong>Instructions:</strong> ${escapeHtml(instructions)}</p>
                            </div>
                        </div>
                    `;
                }
            } else if (isResolved) {
                if (isFound) {
                    trackingHtml = `
                        <div class="lf-tracking-box lf-tracking-resolved">
                            <strong>✓ Returned to Owner / Resolved</strong>
                            <p>Thank you! This item has been successfully verified and returned to its rightful owner.</p>
                        </div>
                    `;
                } else {
                    trackingHtml = `
                        <div class="lf-tracking-box lf-tracking-resolved">
                            <strong>✓ Collected / Resolved</strong>
                            <p>This report has been marked as resolved and property handed over.</p>
                        </div>
                    `;
                }
            }

            const imgHtml = item.image_url ? `
                <div class="lf-card-thumb-wrap">
                    <a href="${escapeHtml(item.image_url)}" target="_blank" rel="noopener noreferrer">
                        <img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.title)}" class="lf-card-thumb" />
                    </a>
                </div>
            ` : "";

            const detailsHtml = item.identifying_details ? `
                <p><strong>Marks:</strong> ${escapeHtml(item.identifying_details)}</p>
            ` : "";

            return `
                <article class="lf-report-card type-${escapeHtml(item.type)}">
                    <div class="lf-card-head">
                        <div>
                            <h4>${escapeHtml(item.title)}</h4>
                            <p>Report ID: ${escapeHtml(item.report_id)} &bull; Reported: ${escapeHtml(item.created_at || "-")}</p>
                        </div>
                        <div class="lf-card-badges">
                            <span class="lf-type-pill lf-type-${escapeHtml(item.type)}">${escapeHtml(item.type)}</span>
                            <span class="lf-status-pill status-${escapeHtml(statusSlug)}">${escapeHtml(item.status)}</span>
                        </div>
                    </div>

                    <div class="lf-card-grid">
                        <p><strong>Category:</strong> ${escapeHtml(item.category)}</p>
                        <p><strong>Date ${item.type === "lost" ? "Lost" : "Found"}:</strong> ${escapeHtml(item.date_occurred)}</p>
                        <p><strong>Location:</strong> ${escapeHtml(item.location)}</p>
                        ${detailsHtml}
                    </div>

                    <div class="lf-card-desc">
                        ${escapeHtml(item.description)}
                    </div>

                    ${imgHtml}
                    ${trackingHtml}
                </article>
            `;
        }).join("");

    } catch (e) {
        console.error("loadMyReports error:", e);
        if (myReportsList) myReportsList.innerHTML = `<div class="lf-empty-state">Could not load reports right now.</div>`;
    }
}

function formatNotifTime(dateStr) {
    if (!dateStr) return "";
    try {
        const d = new Date(dateStr);
        if (isNaN(d.getTime())) return dateStr.split("T")[0] || dateStr;
        return d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }) + " &bull; " + d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    } catch (e) {
        return dateStr;
    }
}

async function loadStudentNotifications() {
    try {
        const res = await fetch("/api/student/notifications");
        if (res.status === 401 || res.status === 403) return;
        const data = await res.json();
        const notifs = data.notifications || [];
        const unread = data.unread_count || notifs.filter(n => !n.read).length;

        if (studentLfNotifCount) {
            studentLfNotifCount.textContent = unread;
            studentLfNotifCount.hidden = unread === 0;
        }
        if (lfBellBadge) {
            lfBellBadge.textContent = unread;
            lfBellBadge.hidden = unread === 0;
        }
        if (myNotifCountBadge) {
            myNotifCountBadge.textContent = unread;
        }

        if (!myNotifsList) return;

        if (!notifs.length) {
            myNotifsList.innerHTML = `<div class="lf-empty-state">No notifications yet. You will be alerted when your reports have updates or matches.</div>`;
            return;
        }

        myNotifsList.innerHTML = notifs.map((n) => {
            const timeStr = formatNotifTime(n.created_at);
            const locationDesk = n.collection_location || "CSE Department Office";
            const isFoundNotif = (n.title && n.title.toLowerCase().includes("found")) || 
                                 (n.message && n.message.toLowerCase().includes("turning in"));
            const deskLabel = isFoundNotif ? "Drop-off / Custody Desk:" : "Collection Desk:";
            return `
            <div class="lf-notif-card ${n.read ? "" : "unread"}" data-notif-id="${escapeHtml(n.notification_id)}">
                <div class="lf-notif-head">
                    <strong>${escapeHtml(n.title)}</strong>
                    <span class="lf-notif-time">${timeStr}</span>
                </div>
                <p class="lf-notif-msg">${escapeHtml(n.message)}</p>
                <div class="lf-notif-desk-pill">
                    <span class="desk-icon">🏢</span>
                    <span>${deskLabel}</span>
                    <strong>${escapeHtml(locationDesk)}</strong>
                </div>
                ${!n.read ? `
                    <div class="lf-notif-footer">
                        <button type="button" class="lf-notif-btn" data-notif-action="read" data-notif-id="${escapeHtml(n.notification_id)}">
                            ✓ Mark as Read
                        </button>
                    </div>
                ` : ""}
            </div>
            `;
        }).join("");

    } catch (e) {
        console.error("loadStudentNotifications error:", e);
    }
}

async function submitReportForm(event, type) {
    event.preventDefault();
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');

    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Submitting Report...";
    }

    try {
        const formData = new FormData(form);
        const res = await fetch("/api/student/lost-found", {
            method: "POST",
            body: formData,
        });
        const data = await res.json();

        if (res.ok) {
            let msg = `<strong>✓ Report Submitted Successfully!</strong> (ID: <code>${escapeHtml(data.report?.report_id || "")}</code>).`;
            if (data.matched) {
                msg += `<br/><strong>⚡ Potential Match Found!</strong> Our campus matching system detected a corresponding report. College administration has been alerted for verification.`;
            } else {
                msg += `<br/>We will automatically notify you if a matching opposite report is filed.`;
            }
            showLfAlert(msg, "success");
            form.reset();
            const preview = form.querySelector(".lf-image-preview");
            if (preview) {
                preview.hidden = true;
                preview.innerHTML = "";
            }
            switchLfSubtab("my-reports");
            loadMyReports();
            loadStudentNotifications();
        } else {
            showLfAlert(data.error || "Could not submit report. Please check required fields.", "error");
        }
    } catch (err) {
        console.error("Submit report error:", err);
        showLfAlert("Network error submitting report. Please try again.", "error");
    } finally {
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = type === "lost" ? "Submit Lost Item Report" : "Submit Found Item Report";
        }
    }
}

async function studentSignOut() {
    try {
        await fetch("/auth/sign-out", { method: "POST" });
    } catch (e) {
        console.error("Sign out error:", e);
    }
    updateModuleUI({ role: "guest", name: "Guest" });
    returnToModules();
}

async function submitAdminAuth(event) {
    event.preventDefault();
    if (adminAuthMessage) adminAuthMessage.textContent = "";
    if (adminAuthAlert) adminAuthAlert.hidden = true;

    const email = adminEmail?.value?.trim() || "";
    const password = adminPassword?.value || "";
    if (!email || !password) {
        if (adminAuthMessage) adminAuthMessage.textContent = "Please enter both administrative ID/email and password.";
        if (adminAuthAlert) adminAuthAlert.hidden = false;
        return;
    }

    setBtnLoading(adminSubmitBtn, true, "Signing In...");
    try {
        const response = await fetch("/auth/admin/sign-in", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password }),
        });
        const data = await response.json();
        if (response.ok) {
            updateModuleUI(data.user);
            window.location.href = "/admin-panel";
        } else {
            if (adminAuthMessage) adminAuthMessage.textContent = data.message || "Administrative email or password is incorrect.";
            if (adminAuthAlert) adminAuthAlert.hidden = false;
        }
    } catch (error) {
        if (adminAuthMessage) adminAuthMessage.textContent = "Could not contact the authentication service.";
        if (adminAuthAlert) adminAuthAlert.hidden = false;
    } finally {
        setBtnLoading(adminSubmitBtn, false, "Sign In to Administration");
    }
}

async function loadRequestHistory() {
    if (!requestHistory) return;

    try {
        const res = await fetch("/request-support/history");
        const data = await res.json();
        renderRequestHistory(data.requests || []);
    } catch (e) {
        console.error("Request history load error:", e);
    }
}

function renderResourceCardInContainer(container, meta) {
    if (!container || !meta || (!meta.link && !meta.title)) return;
    container.innerHTML = "";
    const isPdf = (meta.kind === "pdf") || (meta.link && meta.link.toLowerCase().includes(".pdf"));
    const label = isPdf ? "Open PDF ↗" : "Open Source ↗";
    const title = meta.title || (isPdf ? "Official GNDEC PDF" : "Official GNDEC Source");
    const icon = isPdf ? "📄" : "🔗";

    const card = document.createElement("div");
    card.className = "source-attachment";
    card.innerHTML = `
        <div class="source-attachment-left">
            <span class="source-icon">${icon}</span>
            <span class="source-title" title="${escapeHtml(title)}">${escapeHtml(title)}</span>
        </div>
        <a href="${escapeHtml(meta.link)}" target="_blank" rel="noopener noreferrer" class="source-open-btn">${escapeHtml(label)}</a>
    `;

    container.appendChild(card);
}

function addRow(message, who = "bot", meta = null, speechText = "", speechLang = "") {
    const row = document.createElement("div");
    row.className = `row ${who === "user" ? "user-row" : "bot-row"}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = who === "user" ? "You" : "AI";

    const contentWrap = document.createElement("div");
    contentWrap.className = "content-wrap";

    const bubble = document.createElement("div");
    bubble.className = `bubble ${who === "user" ? "user" : "bot"}`;
    bubble.innerHTML = formatMessage(message);

    contentWrap.appendChild(bubble);

    if (meta && who === "bot") {
        renderResourceCardInContainer(contentWrap, meta);
        tryAutoOpen(meta);
    }

    if (who === "bot" && message) {
        const spoken = speechText || message;
        const lang = speechLang || languageSelect?.value || "auto";
        createMessageVoiceToolbar(contentWrap, () => spoken, () => lang);
    }

    row.appendChild(avatar);
    row.appendChild(contentWrap);
    chatBox.appendChild(row);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function addTypingIndicator() {
    const row = document.createElement("div");
    row.className = "row bot-row";
    row.id = "typingRow";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "AI";

    const contentWrap = document.createElement("div");
    contentWrap.className = "content-wrap";

    const bubble = document.createElement("div");
    bubble.className = "bubble bot";
    bubble.innerHTML = `
        <div class="thinking-box">
            <span>Thinking</span>
            <div class="thinking-dots"><span></span><span></span><span></span></div>
        </div>
    `;

    contentWrap.appendChild(bubble);
    row.appendChild(avatar);
    row.appendChild(contentWrap);
    chatBox.appendChild(row);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function removeTypingIndicator() {
    const typingRow = document.getElementById("typingRow");
    if (typingRow) {
        typingRow.remove();
    }
}

async function fallbackNonStreamingChat(message, shouldSpeak, bubble, metaWrap, toolbar) {
    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message,
                language: languageSelect.value,
            }),
        });

        const data = await res.json();
        const reply = data.reply || "No reply received.";
        bubble.innerHTML = formatMessage(reply);

        if (data.meta) {
            renderResourceCardInContainer(metaWrap, data.meta);
            tryAutoOpen(data.meta);
        }

        if (shouldSpeak) {
            replayMessage(data.speech_text || reply, data.speech_lang || languageSelect.value, toolbar);
        }
    } catch (e) {
        console.error("Non-streaming fallback error:", e);
        bubble.innerHTML = "<p>Server connection error. Please ensure the Flask app is running.</p>";
        voiceQueue.stop();
    }
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    const welcomeState = document.getElementById("chatWelcomeState");
    if (welcomeState) {
        welcomeState.style.display = "none";
    }
    const initialGreeting = document.getElementById("initialGreetingRow");
    if (initialGreeting) {
        initialGreeting.style.display = "none";
    }

    // Immediately clear voice transcription/status from bottom bar
    if (voiceStatus) {
        voiceStatus.textContent = "";
    }

    const isVoiceTurn = lastQueryWasVoice;
    lastQueryWasVoice = false;

    // 1. Immediately cancel previous voice output and audio queue
    stopAllSpeech();

    // 2. Add user message row
    addRow(message, "user");
    userInput.value = "";

    // 3. Create bot row for streaming response
    const row = document.createElement("div");
    row.className = "row bot-row";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "AI";

    const contentWrap = document.createElement("div");
    contentWrap.className = "content-wrap";

    const bubble = document.createElement("div");
    bubble.className = "bubble bot";
    bubble.innerHTML = `
        <div class="thinking-box">
            <span>Thinking</span>
            <div class="thinking-dots"><span></span><span></span><span></span></div>
        </div>
    `;
    contentWrap.appendChild(bubble);

    const metaWrap = document.createElement("div");
    contentWrap.appendChild(metaWrap);

    let streamedText = "";
    let detectedSpeechLang = languageSelect?.value || "auto";
    let pendingMeta = null;

    const toolbar = createMessageVoiceToolbar(
        contentWrap,
        () => streamedText,
        () => detectedSpeechLang
    );

    row.appendChild(avatar);
    row.appendChild(contentWrap);
    chatBox.appendChild(row);
    chatBox.scrollTop = chatBox.scrollHeight;

    const shouldSpeak = autoSpeakEnabled || isVoiceTurn;
    const abortController = new AbortController();
    currentAbortController = abortController;

    if (shouldSpeak) {
        voiceQueue.startNewSession(toolbar, detectedSpeechLang, abortController);
    }

    if (window.set3DActivity) {
        window.set3DActivity("thinking");
    }

    try {
        const response = await fetch("/chat/stream", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message,
                language: languageSelect.value,
                history: chatConversationHistory.slice(-6),
            }),
            signal: abortController.signal,
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let buffer = "";
        let hasReceivedToken = false;

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const parts = buffer.split("\n\n");
            buffer = parts.pop();

            for (const part of parts) {
                const trimmed = part.trim();
                if (!trimmed || !trimmed.startsWith("data: ")) continue;
                const jsonStr = trimmed.slice(6);
                try {
                    const event = JSON.parse(jsonStr);

                    if (event.type === "meta") {
                        if (event.lang) {
                            detectedSpeechLang = event.lang;
                            voiceQueue.currentLang = event.lang;
                        }
                        if (event.meta) {
                            // Store meta to render AFTER answer completes (never prematurely!)
                            pendingMeta = event.meta;
                            window.activeResourceMeta = event.meta;
                        }
                    } else if (event.type === "token") {
                        if (!hasReceivedToken) {
                            hasReceivedToken = true;
                            streamedText = "";
                            if (window.set3DActivity && !shouldSpeak) {
                                window.set3DActivity("speaking");
                            }
                        }
                        streamedText += event.text;
                        bubble.innerHTML = formatMessage(streamedText);
                        chatBox.scrollTop = chatBox.scrollHeight;
                    } else if (event.type === "chunk") {
                        if (event.lang) {
                            detectedSpeechLang = event.lang;
                            voiceQueue.currentLang = event.lang;
                        }
                        if (shouldSpeak && event.sentence) {
                            voiceQueue.enqueueChunk(event.sentence, event.lang, event.index);
                        }
                    } else if (event.type === "done") {
                        const finalMeta = event.meta || pendingMeta;
                        if (finalMeta) {
                            window.activeResourceMeta = finalMeta;
                        }
                        if (event.full_text) {
                            streamedText = event.full_text;
                            bubble.innerHTML = formatMessage(streamedText);
                        }
                        chatConversationHistory.push({ role: "user", text: message });
                        chatConversationHistory.push({ role: "assistant", text: streamedText });
                        if (chatConversationHistory.length > 10) {
                            chatConversationHistory = chatConversationHistory.slice(-10);
                        }
                        // Render official source card attached to answer ONLY after response is ready
                        if (finalMeta && !metaWrap.hasChildNodes()) {
                            renderResourceCardInContainer(metaWrap, finalMeta);
                            tryAutoOpen(finalMeta);
                        }
                        if (shouldSpeak) {
                            voiceQueue.onStreamDone(streamedText);
                        } else if (window.set3DActivity) {
                            window.set3DActivity("idle");
                        }
                    } else if (event.type === "error") {
                        bubble.innerHTML = `<p>${escapeHtml(event.reply || "An error occurred.")}</p>`;
                        if (shouldSpeak) voiceQueue.stop();
                        if (window.set3DActivity) window.set3DActivity("idle");
                    }
                } catch (e) {
                    console.warn("SSE JSON parse error:", e, jsonStr);
                }
            }
        }

        if (shouldSpeak) {
            voiceQueue.onStreamDone(streamedText);
        } else if (window.set3DActivity) {
            window.set3DActivity("idle");
        }
    } catch (err) {
        if (err.name === "AbortError") {
            console.log("Stream stopped by user. Keeping generated content intact.");
        } else {
            console.warn("Streaming fetch failed, falling back to non-streaming /chat:", err);
            await fallbackNonStreamingChat(message, shouldSpeak, bubble, metaWrap, toolbar);
        }
    } finally {
        currentAbortController = null;
    }
}

function sendQuick(text) {
    userInput.value = text;
    sendMessage();
}

async function sendRequestMessage(message) {
    if (!message) return;

    renderRequestOutput("", null, true);

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message,
                language: languageSelect.value,
            }),
        });

        const data = await res.json();
        renderRequestOutput(data.reply || "No reply received.", data.meta || null);
    } catch (e) {
        console.error("Request panel fetch error:", e);
        renderRequestOutput(
            "Request section could not connect to the server. Please check whether `py app.py` is running."
        );
    }
}

function sendRequestQuick(text) {
    const payload = {
        student_name: requestStudentName?.value?.trim() || "",
        roll_number: requestRollNo?.value?.trim() || "",
        request_type: text,
        priority: requestPriority?.value?.trim() || "Normal",
        reason: "",
        language: languageSelect.value,
    };
    sendRequestPayload(payload);
}

async function sendRequestPayload(payload) {
    renderRequestOutput("", null, true);

    try {
        const res = await fetch("/request-support", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await res.json();
        renderRequestOutput(data.reply || "No reply received.", data.meta || null);
        await loadRequestHistory();
    } catch (e) {
        console.error("Request panel fetch error:", e);
        renderRequestOutput(
            "Request section could not connect to the server. Please check whether `py app.py` is running."
        );
    }
}

function submitRequestForm(event) {
    event.preventDefault();

    const studentName = requestStudentName?.value?.trim();
    const rollNumber = requestRollNo?.value?.trim();
    const type = requestType?.value?.trim();
    const priority = requestPriority?.value?.trim();
    const reason = requestReason?.value?.trim();

    if (!type) return;

    sendRequestPayload({
        student_name: studentName,
        roll_number: rollNumber,
        request_type: type,
        priority: priority || "Normal",
        reason,
        language: languageSelect.value,
    });

    if (requestReason) {
        requestReason.value = "";
    }
}

async function updateRequestStatus(requestId) {
    if (!requestId) return;

    renderRequestOutput("", null, true);

    try {
        const res = await fetch("/request-support/status", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ request_id: requestId }),
        });

        const data = await res.json();
        renderRequestOutput(data.reply || "Status updated.", data.meta || null);
        await loadRequestHistory();
    } catch (e) {
        console.error("Request status update error:", e);
        renderRequestOutput("Request status could not be updated right now.");
    }
}

window.sendQuick = sendQuick;
window.sendRequestQuick = sendRequestQuick;

sendBtn.addEventListener("click", sendMessage);
if (voiceBtn) voiceBtn.addEventListener("click", toggleVoiceInput);
if (autoSpeakToggle) {
    updateAutoSpeakUI();
    autoSpeakToggle.addEventListener("click", () => {
        autoSpeakEnabled = !autoSpeakEnabled;
        localStorage.setItem("gndec_auto_speak", String(autoSpeakEnabled));
        updateAutoSpeakUI();
        if (!autoSpeakEnabled) {
            stopAllSpeech();
        }
    });
}
if (topPauseResumeBtn) {
    topPauseResumeBtn.addEventListener("click", () => {
        if (voiceQueue.state === "speaking") {
            voiceQueue.pause();
        } else if (voiceQueue.state === "paused") {
            voiceQueue.resume();
        }
    });
}

if (topStopBtn) {
    topStopBtn.addEventListener("click", () => {
        voiceQueue.stop();
    });
}

if (stopSpeechBtn && stopSpeechBtn !== topStopBtn) {
    stopSpeechBtn.addEventListener("click", stopAllSpeech);
}

const welcomeBubble = document.querySelector("#chatBox .bot-row .content-wrap");
if (welcomeBubble && !welcomeBubble.querySelector(".message-voice-toolbar")) {
    createMessageVoiceToolbar(
        welcomeBubble,
        () => "Hello! I am your GNDEC chatbot. How can I help you?",
        () => "en"
    );
}

if (requestForm) {
    requestForm.addEventListener("submit", submitRequestForm);
}
userInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
        sendMessage();
    }
});

if (requestHistory) {
    requestHistory.addEventListener("click", (event) => {
        const button = event.target.closest("[data-request-status]");
        if (!button || button.disabled) return;
        updateRequestStatus(button.dataset.requestStatus);
    });
}

if (requestToggle) {
    requestToggle.addEventListener("click", () => setRequestPanel(true));
}

if (requestClose) {
    requestClose.addEventListener("click", () => setRequestPanel(false));
}

if (accountButton) {
    accountButton.addEventListener("click", returnToModules);
}

if (studentSignInButton) {
    studentSignInButton.addEventListener("click", () => {
        renderStudentMode("signin");
        showAuth("student");
    });
}

document.querySelectorAll("[data-landing-module]").forEach((button) => {
    button.addEventListener("click", () => openModule(button.dataset.landingModule));
});

document.querySelectorAll("[data-student-mode]").forEach((button) => {
    button.addEventListener("click", () => renderStudentMode(button.dataset.studentMode));
});

if (authClose) authClose.addEventListener("click", hideAuth);
if (authModal) {
    authModal.addEventListener("click", (event) => {
        if (event.target === authModal) hideAuth();
    });
}
document.querySelectorAll(".auth-return-btn").forEach((btn) => {
    btn.addEventListener("click", hideAuth);
});
window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
        if (authModal && authModal.classList.contains("auth-modal-open")) {
            hideAuth();
        }
        if (typeof docUploadModal !== "undefined" && docUploadModal && docUploadModal.classList.contains("auth-modal-open")) {
            closeDocUploadModal();
        }
        if (typeof marksheetVerifyModal !== "undefined" && marksheetVerifyModal && marksheetVerifyModal.classList.contains("auth-modal-open")) {
            closeMarksheetVerifyModal();
        }
    }
});
if (studentAuthForm) studentAuthForm.addEventListener("submit", submitStudentAuth);
if (adminAuthForm) adminAuthForm.addEventListener("submit", submitAdminAuth);

// --- Show/Hide Password Toggles ---
document.querySelectorAll(".pwd-toggle-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        const targetId = btn.dataset.target;
        const input = document.getElementById(targetId);
        if (!input) return;
        const isPassword = input.type === "password";
        input.type = isPassword ? "text" : "password";
        const eye = btn.querySelector(".eye-icon");
        if (eye) eye.textContent = isPassword ? "👁️‍🗨️" : "👁️";
        btn.title = isPassword ? "Hide password" : "Show password";
    });
});

// --- Forgot Password Navigation ---
if (forgotPasswordBtn) {
    forgotPasswordBtn.addEventListener("click", (e) => {
        e.preventDefault();
        renderStudentMode("forgot");
    });
}

// --- Footer Navigation Switches ---
document.querySelectorAll("[data-switch-to]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
        e.preventDefault();
        renderStudentMode(btn.dataset.switchTo);
    });
});

// --- Forgot Password Step 1: Request OTP ---
if (forgotSendOtpBtn) {
    forgotSendOtpBtn.addEventListener("click", async () => {
        const email = studentEmail?.value?.trim() || currentResetEmail || "";
        if (!email) {
            setAuthAlert("Please enter your registered student email address.");
            studentEmail?.focus();
            return;
        }
        setAuthAlert("");
        setBtnLoading(forgotSendOtpBtn, true, "Sending Code...");
        try {
            const res = await fetch("/auth/student/forgot-password", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email }),
            });
            const data = await res.json();
            if (res.ok) {
                currentResetEmail = email;
                if (verifyTargetEmail) {
                    verifyTargetEmail.textContent = email;
                }
                renderStudentMode("verify-otp");
                setAuthAlert(data.message || "A 6-digit verification code has been sent to your registered email.", "success");
                startResetCooldown(45);
            } else {
                setAuthAlert(data.message || "Could not send verification code. Please check your email.");
            }
        } catch (e) {
            setAuthAlert("Failed to send verification code. Please try again.");
        } finally {
            setBtnLoading(forgotSendOtpBtn, false, "Send Verification Code");
        }
    });
}

// --- Forgot Password Step 2: Verify OTP Code ---
if (verifyOtpBtn) {
    verifyOtpBtn.addEventListener("click", async () => {
        const email = currentResetEmail || studentEmail?.value?.trim() || "";
        const otp = resetOtpCode?.value?.trim() || "";
        if (!email) {
            setAuthAlert("Session expired. Please request a new verification code.");
            renderStudentMode("forgot");
            return;
        }
        if (!otp || otp.length !== 6) {
            setAuthAlert("Please enter the complete 6-digit verification code.");
            resetOtpCode?.focus();
            return;
        }

        setAuthAlert("");
        setBtnLoading(verifyOtpBtn, true, "Verifying Code...");
        try {
            const res = await fetch("/auth/student/verify-reset-otp", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, otp }),
            });
            const data = await res.json();
            if (res.ok) {
                currentResetToken = data.reset_token || "";
                renderStudentMode("reset-password");
                setAuthAlert("Verification code accepted. Please set your new password.", "success");
            } else {
                setAuthAlert(data.message || "Invalid verification code. Please try again.");
                resetOtpCode?.focus();
            }
        } catch (e) {
            setAuthAlert("Could not contact server to verify code. Please try again.");
        } finally {
            setBtnLoading(verifyOtpBtn, false, "Verify Code");
        }
    });
}

if (resetOtpCode) {
    resetOtpCode.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            verifyOtpBtn?.click();
        }
    });
}

// --- Resend Reset Code with Cooldown Timer ---
if (resetResendBtn) {
    resetResendBtn.addEventListener("click", async () => {
        if (resetResendBtn.disabled) return;
        const email = currentResetEmail || studentEmail?.value?.trim() || "";
        if (!email) {
            renderStudentMode("forgot");
            return;
        }
        resetResendBtn.disabled = true;
        resetResendBtn.textContent = "Resending...";
        try {
            const res = await fetch("/auth/student/forgot-password", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email }),
            });
            const data = await res.json();
            if (res.ok) {
                setAuthAlert(data.message || "A fresh verification code has been sent to your registered email.", "success");
                startResetCooldown(45);
            } else {
                setAuthAlert(data.message || "Could not resend code.");
                resetResendBtn.disabled = false;
                resetResendBtn.textContent = "Didn't receive code? Resend Code";
            }
        } catch (e) {
            setAuthAlert("Could not contact server to resend code.");
            resetResendBtn.disabled = false;
            resetResendBtn.textContent = "Didn't receive code? Resend Code";
        }
    });
}

// --- Forgot Password Step 3: Confirm & Reset Password ---
if (resetSubmitBtn) {
    resetSubmitBtn.addEventListener("click", async () => {
        const email = currentResetEmail || studentEmail?.value?.trim() || "";
        const newPwd = resetNewPassword?.value || "";
        const confirmPwd = resetConfirmPassword?.value || "";

        if (!email) {
            setAuthAlert("Please enter your registered email address.");
            renderStudentMode("forgot");
            return;
        }
        if (!newPwd || newPwd.length < 6) {
            setAuthAlert("New password must be at least 6 characters long.");
            resetNewPassword?.focus();
            return;
        }
        if (newPwd !== confirmPwd) {
            setAuthAlert("Passwords do not match. Please re-enter.");
            resetConfirmPassword?.focus();
            return;
        }

        setAuthAlert("");
        setBtnLoading(resetSubmitBtn, true, "Resetting Password...");
        try {
            const res = await fetch("/auth/student/reset-password", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email,
                    reset_token: currentResetToken,
                    new_password: newPwd,
                }),
            });
            const data = await res.json();
            if (res.ok) {
                if (resetCooldownTimer) {
                    clearInterval(resetCooldownTimer);
                    resetCooldownTimer = null;
                }
                renderStudentMode("signin");
                setAuthAlert(data.message || "Password reset successfully. Please sign in with your new password.", "success");
                if (studentEmail) studentEmail.value = email;
                if (studentPassword) {
                    studentPassword.value = "";
                    studentPassword.focus();
                }
            } else {
                setAuthAlert(data.message || "Failed to reset password. Please try again.");
            }
        } catch (e) {
            setAuthAlert("Could not contact the server to reset password. Please try again.");
        } finally {
            setBtnLoading(resetSubmitBtn, false, "Reset Password");
        }
    });
}

if (resetConfirmPassword) {
    resetConfirmPassword.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            resetSubmitBtn?.click();
        }
    });
}

if (studentResendOtpBtn) {
    studentResendOtpBtn.addEventListener("click", async () => {
        const email = studentEmail?.value?.trim() || "";
        const password = studentPassword?.value || "";
        if (!email) {
            setAuthAlert("Please enter your college email first.");
            return;
        }
        studentResendOtpBtn.disabled = true;
        studentResendOtpBtn.textContent = "Sending fresh OTP...";
        try {
            const res = await fetch("/auth/student/request-otp", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password, purpose: studentMode }),
            });
            const data = await res.json();
            setAuthAlert(data.message || "A fresh OTP has been sent to your email.", res.ok ? "success" : "error");
            if (studentOtp) {
                studentOtp.value = "";
                studentOtp.focus();
            }
        } catch (e) {
            setAuthAlert("Could not resend OTP right now.");
        } finally {
            studentResendOtpBtn.disabled = false;
            studentResendOtpBtn.textContent = "Didn't receive email? Resend OTP";
        }
    });
}

// Student Portal Tabs & Signout
document.querySelectorAll("[data-portal-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchStudentPortalTab(btn.dataset.portalTab));
});
document.querySelectorAll("[data-portal-quick]").forEach((btn) => {
    btn.addEventListener("click", () => {
        switchStudentPortalTab("chat");
        const q = btn.dataset.portalQuick;
        if (q) {
            userInput.value = q;
            sendMessage();
        }
    });
});
document.querySelectorAll("[data-quick-query]").forEach((card) => {
    card.addEventListener("click", () => {
        const q = card.dataset.quickQuery;
        if (q) {
            userInput.value = q;
            sendMessage();
        }
    });
});
const mobileMenuBtn = document.getElementById("mobileMenuBtn");
const mobileSidebarClose = document.getElementById("mobileSidebarClose");
if (mobileMenuBtn && studentPortalNav) {
    mobileMenuBtn.addEventListener("click", () => studentPortalNav.classList.add("sidebar-open"));
}
if (mobileSidebarClose && studentPortalNav) {
    mobileSidebarClose.addEventListener("click", () => studentPortalNav.classList.remove("sidebar-open"));
}
if (studentSignOutBtn) studentSignOutBtn.addEventListener("click", studentSignOut);
if (sidebarLostFoundBtn) sidebarLostFoundBtn.addEventListener("click", () => switchStudentPortalTab("lost-found"));
if (topLostFoundBtn) topLostFoundBtn.addEventListener("click", () => switchStudentPortalTab("lost-found"));
if (lfBackToChatBtn) lfBackToChatBtn.addEventListener("click", () => switchStudentPortalTab("chat"));

// Lost & Found Subtabs
document.querySelectorAll("[data-lf-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchLfSubtab(btn.dataset.lfTab));
});
if (lfNotifBellBtn) {
    lfNotifBellBtn.addEventListener("click", () => switchLfSubtab("notifications"));
}
if (lfRefreshReportsBtn) lfRefreshReportsBtn.addEventListener("click", loadMyReports);
if (lfRefreshNotifsBtn) lfRefreshNotifsBtn.addEventListener("click", loadStudentNotifications);

// Lost & Found Forms
if (formReportLost) {
    formReportLost.addEventListener("submit", (e) => submitReportForm(e, "lost"));
}
if (formReportFound) {
    formReportFound.addEventListener("submit", (e) => submitReportForm(e, "found"));
}

// Image Previews
function setupImagePreview(fileInput, previewContainer) {
    if (!fileInput || !previewContainer) return;
    fileInput.addEventListener("change", () => {
        const file = fileInput.files?.[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                previewContainer.hidden = false;
                previewContainer.innerHTML = `<img src="${e.target.result}" alt="Preview" />`;
            };
            reader.readAsDataURL(file);
        } else {
            previewContainer.hidden = true;
            previewContainer.innerHTML = "";
        }
    });
}
setupImagePreview(lostImage, lostImagePreview);
setupImagePreview(foundImage, foundImagePreview);

// Notifications Click Delegation
if (myNotifsList) {
    myNotifsList.addEventListener("click", async (e) => {
        const btn = e.target.closest('[data-notif-action="read"]');
        if (!btn) return;
        const notifId = btn.dataset.notifId;
        if (!notifId) return;
        btn.disabled = true;
        btn.textContent = "Updating...";
        try {
            await fetch(`/api/student/notifications/${encodeURIComponent(notifId)}/read`, { method: "POST" });
            await loadStudentNotifications();
        } catch (err) {
            console.error("Mark notification read error:", err);
            btn.disabled = false;
            btn.textContent = "✓ Mark as Read";
        }
    });
}

// Set Today as default date for Lost/Found forms
const todayDateStr = new Date().toISOString().split("T")[0];
const lostDateInput = document.getElementById("lostDate");
const foundDateInput = document.getElementById("foundDate");
if (lostDateInput) {
    lostDateInput.value = todayDateStr;
    lostDateInput.max = todayDateStr;
}
if (foundDateInput) {
    foundDateInput.value = todayDateStr;
    foundDateInput.max = todayDateStr;
}

// --- Header More / Options Dropdown (⋯) ---
const headerMoreBtn = document.getElementById("headerMoreBtn");
const headerMoreDropdown = document.getElementById("headerMoreDropdown");
const topDocRequestBtn = document.getElementById("topDocRequestBtn");
if (topDocRequestBtn) {
    topDocRequestBtn.addEventListener("click", () => {
        if (activeUser && activeUser.role === "student") {
            switchStudentPortalTab("requests");
        } else {
            renderStudentMode("signin");
            if (studentAuthMessage) {
                studentAuthMessage.textContent = "Please sign in to the Student Portal to submit or track official Document Requests.";
            }
            showAuth("student");
        }
    });
}
const topAcademicMentorBtn = document.getElementById("topAcademicMentorBtn");
if (topAcademicMentorBtn) {
    topAcademicMentorBtn.addEventListener("click", () => {
        if (activeUser && activeUser.role === "student") {
            switchStudentPortalTab("academic-mentor");
        } else {
            renderStudentMode("signin");
            if (studentAuthMessage) {
                studentAuthMessage.textContent = "Please sign in to the Student Portal to access Academic Records & Insights.";
            }
            showAuth("student");
        }
    });
}
if (headerMoreBtn && headerMoreDropdown) {
    headerMoreBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        headerMoreDropdown.hidden = !headerMoreDropdown.hidden;
    });
    headerMoreDropdown.querySelectorAll(".dropdown-item").forEach((item) => {
        item.addEventListener("click", () => {
            headerMoreDropdown.hidden = true;
        });
    });
}

// --- Bottom Input Bar Language Popover (🌐) ---
const langPopoverBtn = document.getElementById("langPopoverBtn");
const langPopover = document.getElementById("langPopover");
const langCurrentBadge = document.getElementById("langCurrentBadge");

const LANG_LABELS = {
    auto: "Auto",
    en: "English",
    pa: "ਪੰਜਾਬੀ",
    pinglish: "Pinglish",
    hi: "हिंदी",
    hinglish: "Hinglish"
};

if (langPopoverBtn && langPopover) {
    langPopoverBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        langPopover.hidden = !langPopover.hidden;
    });

    langPopover.querySelectorAll(".lang-option").forEach((optBtn) => {
        optBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            const chosen = optBtn.dataset.lang || "auto";
            if (languageSelect) {
                languageSelect.value = chosen;
                languageSelect.dispatchEvent(new Event("change"));
            }
            if (langCurrentBadge) {
                langCurrentBadge.textContent = LANG_LABELS[chosen] || "Auto";
            }
            langPopover.querySelectorAll(".lang-option").forEach((b) => {
                const isActive = b.dataset.lang === chosen;
                b.classList.toggle("active", isActive);
                const check = b.querySelector(".lang-check");
                if (check) check.textContent = isActive ? "✓" : "";
            });
            langPopover.hidden = true;
        });
    });
}

// Close dropdowns when clicking outside
document.addEventListener("click", (e) => {
    if (headerMoreDropdown && !headerMoreDropdown.hidden && !e.target.closest(".more-menu-wrap")) {
        headerMoreDropdown.hidden = true;
    }
    if (langPopover && !langPopover.hidden && !e.target.closest(".lang-popover-wrap")) {
        langPopover.hidden = true;
    }
});

getSession();

/* =========================================================
   DYNAMIC 3D IMMERSIVE WEBGL ENGINE (THREE.JS)
   - Real-Time Dynamic 3D Holographic AI Core Orb
   - Full-Screen 3D Futuristic Neural Space Ambient System
   - Live Microphone Audio Frequency Analysis & Amplitude Hook
   - Autonomous Lissajous Parallax Camera & Interactive Physics
   - Dynamic 3D Card Tilt & Specular Physics
   ========================================================= */

// 0. State Controller & Audio Reactivity Bridge
window.current3DActivity = "idle"; // "idle" | "listening" | "thinking" | "speaking"
let liveAudioLevel = 0; // 0.0 to 1.0 smoothed
let audioCtx = null;
let analyserNode = null;
let audioFreqData = null;

window.set3DActivity = function(state) {
    if (window.current3DActivity === state) return;
    window.current3DActivity = state;
    const orb = document.getElementById("ai3dOrb");
    if (orb) {
        orb.classList.toggle("is-listening", state === "listening");
        orb.classList.toggle("is-speaking", state === "speaking");
        orb.classList.toggle("is-thinking", state === "thinking");
    }
};

window.attachLiveAudioAnalyser = function(mediaStream) {
    try {
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) return;
        if (!audioCtx || audioCtx.state === "closed") {
            audioCtx = new AudioContextClass();
        }
        if (audioCtx.state === "suspended") {
            audioCtx.resume();
        }
        const source = audioCtx.createMediaStreamSource(mediaStream);
        analyserNode = audioCtx.createAnalyser();
        analyserNode.fftSize = 64;
        analyserNode.smoothingTimeConstant = 0.75;
        source.connect(analyserNode);
        audioFreqData = new Uint8Array(analyserNode.frequencyBinCount);
    } catch (e) {
        console.warn("Live audio analyser attach error:", e);
    }
};

window.detachLiveAudioAnalyser = function() {
    try {
        if (analyserNode) {
            analyserNode.disconnect();
            analyserNode = null;
        }
        audioFreqData = null;
        liveAudioLevel = 0;
    } catch (e) {
        console.warn("Live audio analyser detach error:", e);
    }
};

// Global normalized pointer position (-1 to 1)
let mouseNormX = 0;
let mouseNormY = 0;
window.addEventListener("pointermove", (e) => {
    mouseNormX = (e.clientX / window.innerWidth) * 2 - 1;
    mouseNormY = -(e.clientY / window.innerHeight) * 2 + 1;
}, { passive: true });

// 1. DYNAMIC 3D HOLOGRAPHIC AI CORE ORB (MINIMALIST & FLUID)
function initThreeCoreOrb() {
    const canvas = document.getElementById("core3dCanvas");
    if (!canvas) return;
    if (typeof THREE === "undefined") {
        console.warn("Three.js not found, skipping 3D core orb.");
        return;
    }

    const width = 200;
    const height = 200;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    let renderer;
    try {
        renderer = new THREE.WebGLRenderer({
            canvas,
            alpha: true,
            antialias: true,
            powerPreference: "high-performance",
            preserveDrawingBuffer: true
        });
        renderer.setPixelRatio(dpr);
        renderer.setSize(width, height, false);
    } catch (e) {
        console.warn("WebGL renderer creation failed for core orb:", e);
        return;
    }

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 500);
    camera.position.z = 74;

    const coreGroup = new THREE.Group();
    scene.add(coreGroup);

    // Subtle Illumination
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.90);
    const corePointLight = new THREE.PointLight(0x38bdf8, 2.2, 85);
    corePointLight.position.set(0, 0, 0);
    const rimLight = new THREE.DirectionalLight(0x818cf8, 1.4);
    rimLight.position.set(30, 40, 30);
    scene.add(ambientLight, corePointLight, rimLight);

    // 1.1 Fluid Multi-Harmonic Minimalist Core Mesh
    const coreGeom = new THREE.IcosahedronGeometry(16.5, 4); // 642 vertices
    const basePos = coreGeom.attributes.position.clone();
    const posAttr = coreGeom.attributes.position;
    const vertexCount = posAttr.count;

    const coreColors = new Float32Array(vertexCount * 3);
    coreGeom.setAttribute("color", new THREE.BufferAttribute(coreColors, 3));

    const coreMat = new THREE.MeshPhongMaterial({
        vertexColors: true,
        emissive: 0x1e3a8a,
        emissiveIntensity: 0.45,
        shininess: 75,
        specular: 0x60a5fa,
        flatShading: false,
        transparent: true,
        opacity: 0.92
    });
    const coreMesh = new THREE.Mesh(coreGeom, coreMat);
    coreGroup.add(coreMesh);

    // 1.2 Holographic Subtle Cyber Lattice Outer Shell
    const shellGeom = new THREE.IcosahedronGeometry(18.4, 2);
    const shellMat = new THREE.MeshBasicMaterial({
        color: 0x38bdf8,
        wireframe: true,
        transparent: true,
        opacity: 0.22,
        blending: THREE.AdditiveBlending
    });
    const shellMesh = new THREE.Mesh(shellGeom, shellMat);
    coreGroup.add(shellMesh);

    // 1.3 Luminous Quantum Nucleus
    const nucleusGeom = new THREE.SphereGeometry(5.4, 20, 20);
    const nucleusMat = new THREE.MeshBasicMaterial({
        color: 0xbae6fd,
        transparent: true,
        opacity: 0.75,
        blending: THREE.AdditiveBlending
    });
    const nucleusMesh = new THREE.Mesh(nucleusGeom, nucleusMat);
    coreGroup.add(nucleusMesh);

    // 1.4 Two Sleek Minimal Gyroscopic Halo Rings & Traveling Photon Accents
    const beadGeom = new THREE.SphereGeometry(0.85, 12, 12);

    // Ring 1: Inner Translucent Halo Ring
    const ring1Geom = new THREE.TorusGeometry(24.5, 0.22, 16, 80);
    const ring1Mat = new THREE.MeshBasicMaterial({
        color: 0x38bdf8,
        transparent: true,
        opacity: 0.50,
        blending: THREE.AdditiveBlending
    });
    const ring1 = new THREE.Mesh(ring1Geom, ring1Mat);
    ring1.rotation.x = Math.PI * 0.32;
    coreGroup.add(ring1);

    const beadMat1 = new THREE.MeshBasicMaterial({ color: 0xf0f9ff, blending: THREE.AdditiveBlending });
    const bead1A = new THREE.Mesh(beadGeom, beadMat1);
    ring1.add(bead1A);

    // Ring 2: Outer Inclined Accent Ring
    const ring2Geom = new THREE.TorusGeometry(28.5, 0.18, 16, 80);
    const ring2Mat = new THREE.MeshBasicMaterial({
        color: 0x818cf8,
        transparent: true,
        opacity: 0.38,
        blending: THREE.AdditiveBlending
    });
    const ring2 = new THREE.Mesh(ring2Geom, ring2Mat);
    ring2.rotation.y = Math.PI * 0.38;
    ring2.rotation.z = Math.PI * 0.18;
    coreGroup.add(ring2);

    const beadMat2 = new THREE.MeshBasicMaterial({ color: 0x93c5fd, blending: THREE.AdditiveBlending });
    const bead2A = new THREE.Mesh(beadGeom, beadMat2);
    ring2.add(bead2A);

    // 1.5 Minimalist Stardust Orbiters (36 particles)
    const SWARM_COUNT = 36;
    const swarmGeom = new THREE.BufferGeometry();
    const swarmPositions = new Float32Array(SWARM_COUNT * 3);
    const swarmColors = new Float32Array(SWARM_COUNT * 3);
    const swarmMeta = [];

    const baseColorCyan = new THREE.Color(0x38bdf8);
    const baseColorBlue = new THREE.Color(0x3a86ff);
    const baseColorViolet = new THREE.Color(0xa78bfa);

    for (let i = 0; i < SWARM_COUNT; i++) {
        const radius = 22 + (i % 3) * 5 + Math.random() * 4;
        const speed = (0.008 + (i % 4) * 0.004) * (i % 2 === 0 ? 1 : -1);
        const inclination = ((i % 5) - 2) * 0.28;
        const radialAmp = 0.8 + Math.random() * 1.2;
        const theta = (i / SWARM_COUNT) * Math.PI * 2 + Math.random() * 0.3;

        swarmMeta.push({
            radius,
            baseRadius: radius,
            speed,
            theta,
            inclination,
            radialAmp,
            offset: (i * 17) % 100
        });

        const colChoice = Math.random();
        const c = colChoice < 0.5 ? baseColorCyan : colChoice < 0.85 ? baseColorBlue : baseColorViolet;
        swarmColors[i * 3] = c.r;
        swarmColors[i * 3 + 1] = c.g;
        swarmColors[i * 3 + 2] = c.b;
    }

    swarmGeom.setAttribute("position", new THREE.BufferAttribute(swarmPositions, 3));
    swarmGeom.setAttribute("color", new THREE.BufferAttribute(swarmColors, 3));

    const swarmMat = new THREE.PointsMaterial({
        size: 1.8,
        vertexColors: true,
        transparent: true,
        opacity: 0.70,
        blending: THREE.AdditiveBlending
    });
    const swarmPoints = new THREE.Points(swarmGeom, swarmMat);
    coreGroup.add(swarmPoints);

    // 1.6 Delicate Acoustic Shockwave Ripples (2 soft rings)
    const SHOCKWAVE_COUNT = 2;
    const shockwaves = [];
    const shockwaveMat = new THREE.MeshBasicMaterial({
        color: 0x38bdf8,
        transparent: true,
        opacity: 0.35,
        side: THREE.DoubleSide,
        blending: THREE.AdditiveBlending
    });

    for (let i = 0; i < SHOCKWAVE_COUNT; i++) {
        const swGeom = new THREE.RingGeometry(16.5, 17.2, 48);
        const swMesh = new THREE.Mesh(swGeom, shockwaveMat.clone());
        swMesh.rotation.x = Math.PI * 0.5 + (i * 0.3);
        coreGroup.add(swMesh);
        shockwaves.push({ mesh: swMesh, offset: i / SHOCKWAVE_COUNT });
    }

    // Color State Themes
    const colorThemes = {
        idle: {
            primary: new THREE.Color(0x3a86ff),
            secondary: new THREE.Color(0x38bdf8),
            highlight: new THREE.Color(0x93c5fd),
            emissive: new THREE.Color(0x1e3a8a),
            light: 0x38bdf8
        },
        listening: {
            primary: new THREE.Color(0xf43f5e),
            secondary: new THREE.Color(0xfb7185),
            highlight: new THREE.Color(0xffe4e6),
            emissive: new THREE.Color(0x881337),
            light: 0xf43f5e
        },
        thinking: {
            primary: new THREE.Color(0x818cf8),
            secondary: new THREE.Color(0x6366f1),
            highlight: new THREE.Color(0xe0e7ff),
            emissive: new THREE.Color(0x312e81),
            light: 0x818cf8
        },
        speaking: {
            primary: new THREE.Color(0x06b6d4),
            secondary: new THREE.Color(0x38bdf8),
            highlight: new THREE.Color(0xecfeff),
            emissive: new THREE.Color(0x0e7490),
            light: 0x06b6d4
        }
    };

    const currentPrimary = new THREE.Color(0x3a86ff);
    const currentSecondary = new THREE.Color(0x38bdf8);
    const currentHighlight = new THREE.Color(0x93c5fd);
    const currentEmissive = new THREE.Color(0x1e3a8a);

    // Interactive pointer & damped elastic click shockwave physics
    let springDisp = 0;
    let springVel = 0;

    const orbContainer = document.getElementById("ai3dOrb");
    if (orbContainer) {
        orbContainer.addEventListener("click", () => {
            springVel = 12.0;
            if (window.set3DActivity) {
                const prev = window.current3DActivity;
                window.set3DActivity("speaking");
                setTimeout(() => {
                    if (window.current3DActivity === "speaking") window.set3DActivity(prev);
                }, 900);
            }
        });
    }

    // Topbar Canvas Mirror
    const topbarCanvas = document.getElementById("topbarCoreCanvas");
    const topbarCtx = topbarCanvas ? topbarCanvas.getContext("2d") : null;

    let isVisible = true;
    document.addEventListener("visibilitychange", () => {
        isVisible = !document.hidden;
    });

    // Main 60 FPS Render Loop
    let lastTime = performance.now();

    function renderCore(now) {
        requestAnimationFrame(renderCore);
        if (!isVisible) return;

        const delta = Math.min(0.08, (now - lastTime) / 1000);
        lastTime = now;
        const timeSec = now * 0.001;

        // Poll Live Audio Frequency Data
        if (analyserNode && audioFreqData) {
            analyserNode.getByteFrequencyData(audioFreqData);
            let sum = 0;
            for (let i = 0; i < audioFreqData.length; i++) sum += audioFreqData[i];
            const avg = sum / (audioFreqData.length * 255);
            liveAudioLevel += (avg - liveAudioLevel) * 0.35;
        } else {
            liveAudioLevel += (0 - liveAudioLevel) * 0.12;
        }

        // Damped Spring Shockwave Burst Physics
        const springK = 32.0;
        const springDamp = 6.2;
        const springForce = -springK * springDisp - springDamp * springVel;
        springVel += springForce * delta;
        springDisp += springVel * delta;
        const clickSurge = Math.max(0, springDisp);

        const state = window.current3DActivity || "idle";
        const theme = colorThemes[state] || colorThemes.idle;

        // Smooth Color Transitions
        currentPrimary.lerp(theme.primary, 0.06);
        currentSecondary.lerp(theme.secondary, 0.06);
        currentHighlight.lerp(theme.highlight, 0.06);
        currentEmissive.lerp(theme.emissive, 0.06);

        coreMat.emissive.copy(currentEmissive);
        shellMat.color.copy(currentSecondary);
        ring1Mat.color.copy(currentSecondary);
        ring2Mat.color.copy(currentPrimary);
        corePointLight.color.copy(currentSecondary);

        // State-Dependent Motion Dynamics (Calm & Minimal)
        let morphSpeed = 1.0;
        let baseDisplacement = 0.07;
        let spinSpeed = 0.009;
        let breathAmp = 0.035;
        let breathFreq = 1.8;

        if (state === "listening") {
            morphSpeed = 1.8 + liveAudioLevel * 1.8;
            baseDisplacement = 0.11 + liveAudioLevel * 0.3;
            spinSpeed = 0.016 + liveAudioLevel * 0.02;
            breathAmp = 0.06 + liveAudioLevel * 0.14;
            breathFreq = 2.8;
        } else if (state === "thinking") {
            morphSpeed = 2.4;
            baseDisplacement = 0.10 + Math.sin(timeSec * 5) * 0.03;
            spinSpeed = 0.022;
            breathAmp = 0.05;
            breathFreq = 3.6;
        } else if (state === "speaking") {
            morphSpeed = 2.0;
            baseDisplacement = 0.12 + Math.abs(Math.sin(timeSec * 4.5)) * 0.06;
            spinSpeed = 0.018;
            breathAmp = 0.06;
            breathFreq = 2.6;
        }

        // 1.1 Liquid Vertex Morphing: Smooth Fluid Waves + Elevation Colors
        const tMorph = timeSec * morphSpeed;
        const totalAmp = baseDisplacement + clickSurge * 0.22;

        const cycle = (timeSec * 0.2) % (Math.PI * 2);
        let w1 = Math.pow(Math.max(0, Math.sin(cycle)), 1.5);
        let w2 = Math.pow(Math.max(0, Math.cos(cycle)), 1.5);
        const wSum = (w1 + w2) || 1.0;
        w1 /= wSum;
        w2 /= wSum;

        for (let i = 0; i < vertexCount; i++) {
            const bx = basePos.getX(i);
            const by = basePos.getY(i);
            const bz = basePos.getZ(i);

            const len = Math.sqrt(bx * bx + by * by + bz * bz) || 1;
            const nx = bx / len;
            const ny = by / len;
            const nz = bz / len;

            // Smooth Harmonic Liquid Wave
            const arc1 = Math.sin(nx * 2.4 + tMorph * 1.5) * Math.cos(ny * 2.2 + tMorph * 1.2) * 0.5 +
                         Math.sin(nz * 2.2 - tMorph * 1.3) * 0.3;

            // Smooth Organic Toroidal Wave
            const arc2 = Math.sin(Math.atan2(ny, nx) * 2.0 + nz * 0.3 + tMorph * 1.8) * 0.45 +
                         Math.cos(nx * 1.8 - tMorph * 1.1) * 0.25;

            const dispBlend = (w1 * arc1 + w2 * arc2) * totalAmp;
            const finalScale = 1.0 + dispBlend;

            posAttr.setXYZ(i, bx * finalScale, by * finalScale, bz * finalScale);

            // Dynamic Elevation-Based Vertex Coloring
            const elevNorm = Math.min(1.0, Math.max(0, (dispBlend + 0.18) / 0.36));
            const cr = currentPrimary.r + (currentHighlight.r - currentPrimary.r) * elevNorm;
            const cg = currentPrimary.g + (currentHighlight.g - currentPrimary.g) * elevNorm;
            const cb = currentPrimary.b + (currentHighlight.b - currentPrimary.b) * elevNorm;

            coreColors[i * 3] = cr;
            coreColors[i * 3 + 1] = cg;
            coreColors[i * 3 + 2] = cb;
        }

        posAttr.needsUpdate = true;
        coreGeom.attributes.color.needsUpdate = true;
        coreGeom.computeVertexNormals();

        // 1.2 Organic Biological Breathing Cycle
        const breath = 1.0 + Math.sin(timeSec * breathFreq) * breathAmp + clickSurge * 0.14;
        coreMesh.scale.set(breath, breath, breath);
        nucleusMesh.scale.set(breath * 1.05, breath * 1.05, breath * 1.05);

        // Cyber shell counter-rotation and flex
        shellMesh.rotation.y -= spinSpeed * 0.7;
        shellMesh.rotation.x += spinSpeed * 0.35;
        const shellBreathe = 1.0 + Math.sin(timeSec * 2.2 + 1.0) * 0.03 + clickSurge * 0.10;
        shellMesh.scale.set(shellBreathe, shellBreathe, shellBreathe);

        // Core base rotation
        coreMesh.rotation.y += spinSpeed;
        coreMesh.rotation.z += spinSpeed * 0.30;

        // 1.3 Minimalist Gyroscopic Halo Rings Motion
        ring1.rotation.y += spinSpeed * 0.85;
        ring1.rotation.z += spinSpeed * 0.40;
        const beadTheta1 = timeSec * (1.8 * (1 + clickSurge * 1.5));
        bead1A.position.set(Math.cos(beadTheta1) * 24.5, Math.sin(beadTheta1) * 24.5, 0);

        ring2.rotation.x -= spinSpeed * 0.70;
        ring2.rotation.z -= spinSpeed * 0.50;
        const beadTheta2 = -timeSec * (2.0 * (1 + clickSurge * 1.4));
        bead2A.position.set(Math.cos(beadTheta2) * 28.5, Math.sin(beadTheta2) * 28.5, 0);

        // 1.4 Minimalist Stardust Simulation
        const swarmPos = swarmGeom.attributes.position;
        const speedBoost = 1.0 + clickSurge * 1.5 + liveAudioLevel * 1.2;

        for (let i = 0; i < SWARM_COUNT; i++) {
            const m = swarmMeta[i];
            m.theta += m.speed * speedBoost;

            const r = m.baseRadius + Math.sin(timeSec * 1.8 + m.offset) * m.radialAmp + clickSurge * 4.0;
            const cosT = Math.cos(m.theta);
            const sinT = Math.sin(m.theta);
            const cosInc = Math.cos(m.inclination);
            const sinInc = Math.sin(m.inclination);

            const px = r * cosT;
            const py = r * sinT * cosInc + Math.sin(timeSec * 1.6 + m.offset) * 1.0;
            const pz = r * sinT * sinInc;

            swarmPos.setXYZ(i, px, py, pz);
        }
        swarmPos.needsUpdate = true;

        // 1.5 Expanding Acoustic Shockwave Ripples
        const rippleSpeed = state === "speaking" ? 1.2 : state === "listening" ? 1.0 : 0.6;
        for (let i = 0; i < shockwaves.length; i++) {
            const sw = shockwaves[i];
            const progress = (timeSec * rippleSpeed + sw.offset) % 1.0;
            const swScale = 1.0 + progress * 1.35;
            const swAlpha = Math.pow(1.0 - progress, 1.8) * (0.35 + clickSurge * 0.2);

            sw.mesh.scale.set(swScale, swScale, swScale);
            sw.mesh.material.opacity = Math.max(0, swAlpha);
            sw.mesh.material.color.copy(currentSecondary);
        }

        // 1.6 Gentle Floating, Tilting & Subtle Interactive Parallax
        const autoTiltX = Math.sin(timeSec * 0.8) * 0.08;
        const autoTiltY = Math.cos(timeSec * 0.65) * 0.12;
        const autoFloatY = Math.sin(timeSec * 1.5) * 0.9;
        const autoFloatX = Math.cos(timeSec * 1.1) * 0.6;

        const targetRotY = autoTiltY + mouseNormX * 0.20;
        const targetRotX = autoTiltX - mouseNormY * 0.16;

        coreGroup.rotation.y += (targetRotY - coreGroup.rotation.y) * 0.065;
        coreGroup.rotation.x += (targetRotX - coreGroup.rotation.x) * 0.065;
        coreGroup.position.y += (autoFloatY - coreGroup.position.y) * 0.065;
        coreGroup.position.x += (autoFloatX - coreGroup.position.x) * 0.065;

        // Render to core canvas
        renderer.render(scene, camera);

        // Synchronize frame to Topbar Mini Canvas (zero WebGL overhead)
        if (topbarCtx) {
            topbarCtx.clearRect(0, 0, 64, 64);
            topbarCtx.drawImage(canvas, 0, 0, 64, 64);
        }
    }

    requestAnimationFrame(renderCore);
}

// 2. FULL-SCREEN 3D MINIMAL NEURAL SPACE ENVIRONMENT (SUBTLE & LIVING)
function initThreeAmbientScene() {
    const canvas = document.getElementById("ambient3dCanvas");
    if (!canvas) return;
    if (typeof THREE === "undefined") {
        console.warn("Three.js not found, skipping ambient 3D scene.");
        return;
    }

    let width = window.innerWidth;
    let height = window.innerHeight;
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);

    let renderer;
    try {
        renderer = new THREE.WebGLRenderer({
            canvas,
            alpha: true,
            antialias: false,
            powerPreference: "high-performance"
        });
        renderer.setPixelRatio(dpr);
        renderer.setSize(width, height, false);
    } catch (e) {
        console.warn("WebGL renderer creation failed for ambient space:", e);
        return;
    }

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(50, width / height, 1, 2000);
    camera.position.set(0, 0, 480);

    function onResize() {
        width = window.innerWidth;
        height = window.innerHeight;
        camera.aspect = width / height;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height, false);
    }
    window.addEventListener("resize", onResize, { passive: true });

    // Subtle Ambient Illumination
    const ambLight = new THREE.AmbientLight(0xffffff, 0.55);
    const ambPointLight = new THREE.PointLight(0x38bdf8, 2.0, 750);
    ambPointLight.position.set(0, 80, 160);
    scene.add(ambLight, ambPointLight);

    // 2.1 Layer A: Delicate Stardust Field (160 points with subtle twinkle)
    const STAR_COUNT = 160;
    const starGeom = new THREE.BufferGeometry();
    const starPositions = new Float32Array(STAR_COUNT * 3);
    const starColors = new Float32Array(STAR_COUNT * 3);
    const starMeta = [];

    const starCyan = new THREE.Color(0x38bdf8);
    const starBlue = new THREE.Color(0x3a86ff);
    const starViolet = new THREE.Color(0x818cf8);
    const starWhite = new THREE.Color(0xffffff);

    for (let i = 0; i < STAR_COUNT; i++) {
        starPositions[i * 3] = (Math.random() - 0.5) * 1600;
        starPositions[i * 3 + 1] = (Math.random() - 0.5) * 1100;
        starPositions[i * 3 + 2] = -220 - Math.random() * 600;

        const choice = Math.random();
        const c = choice < 0.4 ? starCyan : choice < 0.75 ? starBlue : choice < 0.90 ? starViolet : starWhite;
        starColors[i * 3] = c.r;
        starColors[i * 3 + 1] = c.g;
        starColors[i * 3 + 2] = c.b;

        starMeta.push({
            speedZ: 0.10 + Math.random() * 0.16,
            twinkleFreq: 1.2 + Math.random() * 2.5,
            phase: Math.random() * Math.PI * 2
        });
    }

    starGeom.setAttribute("position", new THREE.BufferAttribute(starPositions, 3));
    starGeom.setAttribute("color", new THREE.BufferAttribute(starColors, 3));

    const starMat = new THREE.PointsMaterial({
        size: 1.6,
        vertexColors: true,
        transparent: true,
        opacity: 0.65,
        blending: THREE.AdditiveBlending
    });
    const starPoints = new THREE.Points(starGeom, starMat);
    scene.add(starPoints);

    // 2.2 Layer B: Living Neural Constellation (36 nodes + organic connections)
    const NODE_COUNT = 36;
    const nodeGeom = new THREE.BufferGeometry();
    const nodePositions = new Float32Array(NODE_COUNT * 3);
    const nodeMeta = [];

    for (let i = 0; i < NODE_COUNT; i++) {
        const bx = (Math.random() - 0.5) * 900;
        const by = (Math.random() - 0.5) * 620;
        const bz = (Math.random() - 0.5) * 240;

        nodePositions[i * 3] = bx;
        nodePositions[i * 3 + 1] = by;
        nodePositions[i * 3 + 2] = bz;

        nodeMeta.push({
            baseX: bx,
            baseY: by,
            baseZ: bz,
            freqX: 0.20 + Math.random() * 0.22,
            freqY: 0.18 + Math.random() * 0.20,
            freqZ: 0.15 + Math.random() * 0.18,
            ampX: 24 + Math.random() * 28,
            ampY: 18 + Math.random() * 24,
            ampZ: 16 + Math.random() * 20,
            phase: Math.random() * Math.PI * 2
        });
    }

    nodeGeom.setAttribute("position", new THREE.BufferAttribute(nodePositions, 3));

    const nodeMat = new THREE.PointsMaterial({
        size: 3.4,
        color: 0x60a5fa,
        transparent: true,
        opacity: 0.75,
        blending: THREE.AdditiveBlending
    });
    const nodePoints = new THREE.Points(nodeGeom, nodeMat);
    scene.add(nodePoints);

    // Dynamic Line Segments Buffer (Translucent connections, max 75)
    const MAX_LINES = 75;
    const lineGeom = new THREE.BufferGeometry();
    const linePositions = new Float32Array(MAX_LINES * 6);
    const lineColors = new Float32Array(MAX_LINES * 6);

    lineGeom.setAttribute("position", new THREE.BufferAttribute(linePositions, 3));
    lineGeom.setAttribute("color", new THREE.BufferAttribute(lineColors, 3));

    const lineMat = new THREE.LineBasicMaterial({
        vertexColors: true,
        transparent: true,
        opacity: 0.30,
        blending: THREE.AdditiveBlending
    });
    const lineSegments = new THREE.LineSegments(lineGeom, lineMat);
    scene.add(lineSegments);

    // 2.3 Layer C: Traveling Luminous Data Packets (4 gentle pulses)
    const PACKET_COUNT = 4;
    const packetGeom = new THREE.BufferGeometry();
    const packetPositions = new Float32Array(PACKET_COUNT * 3);
    const packetMeta = [];

    for (let i = 0; i < PACKET_COUNT; i++) {
        const fromNode = Math.floor(Math.random() * NODE_COUNT);
        let toNode = (fromNode + 1 + Math.floor(Math.random() * (NODE_COUNT - 1))) % NODE_COUNT;
        packetMeta.push({
            fromNode,
            toNode,
            progress: Math.random(),
            speed: 0.009 + Math.random() * 0.012
        });
    }

    packetGeom.setAttribute("position", new THREE.BufferAttribute(packetPositions, 3));
    const packetMat = new THREE.PointsMaterial({
        size: 3.2,
        color: 0xe0f2fe,
        transparent: true,
        opacity: 0.85,
        blending: THREE.AdditiveBlending
    });
    const packetPoints = new THREE.Points(packetGeom, packetMat);
    scene.add(packetPoints);

    // Ambient Space Animation Loop
    let isVisible = true;
    document.addEventListener("visibilitychange", () => {
        isVisible = !document.hidden;
    });

    let frameCount = 0;
    const ambientColorLerp = new THREE.Color(0x38bdf8);
    const ambientHighlightLerp = new THREE.Color(0xe0f2fe);

    function renderAmbient(now) {
        requestAnimationFrame(renderAmbient);
        if (!isVisible) return;

        frameCount++;
        const timeSec = now * 0.001;
        const state = window.current3DActivity || "idle";

        // Ambient Color Adaptation
        if (state === "listening") {
            ambientColorLerp.lerp(new THREE.Color(0xf43f5e), 0.03);
            ambientHighlightLerp.lerp(new THREE.Color(0xffe4e6), 0.03);
        } else if (state === "thinking") {
            ambientColorLerp.lerp(new THREE.Color(0x818cf8), 0.03);
            ambientHighlightLerp.lerp(new THREE.Color(0xe0e7ff), 0.03);
        } else if (state === "speaking") {
            ambientColorLerp.lerp(new THREE.Color(0x06b6d4), 0.03);
            ambientHighlightLerp.lerp(new THREE.Color(0xecfeff), 0.03);
        } else {
            ambientColorLerp.lerp(new THREE.Color(0x38bdf8), 0.03);
            ambientHighlightLerp.lerp(new THREE.Color(0xe0e7ff), 0.03);
        }

        nodeMat.color.copy(ambientColorLerp);
        packetMat.color.copy(ambientHighlightLerp);
        ambPointLight.color.copy(ambientColorLerp);

        // Smooth Living Light tracking mouse
        ambPointLight.position.x += (mouseNormX * 120 - ambPointLight.position.x) * 0.05;
        ambPointLight.position.y += (mouseNormY * 90 + 50 - ambPointLight.position.y) * 0.05;

        // 2.1 Deep Stars Slow Drift
        const starPos = starGeom.attributes.position;
        for (let i = 0; i < STAR_COUNT; i++) {
            const sm = starMeta[i];
            let z = starPos.getZ(i) + sm.speedZ;
            if (z > -200) z = -820;
            starPos.setZ(i, z);
        }
        starPos.needsUpdate = true;

        // 2.2 Constellation Nodes Gentle Float
        const nodePos = nodeGeom.attributes.position;
        const driftSpeedMult = state === "thinking" ? 1.3 : state === "listening" ? 1.15 : 1.0;

        for (let i = 0; i < NODE_COUNT; i++) {
            const nm = nodeMeta[i];
            const nx = nm.baseX + Math.sin(timeSec * nm.freqX * driftSpeedMult + nm.phase) * nm.ampX;
            const ny = nm.baseY + Math.cos(timeSec * nm.freqY * driftSpeedMult + nm.phase) * nm.ampY;
            const nz = nm.baseZ + Math.sin(timeSec * nm.freqZ * driftSpeedMult + nm.phase) * nm.ampZ;
            nodePos.setXYZ(i, nx, ny, nz);
        }
        nodePos.needsUpdate = true;

        // Dynamic Line Connections (Recomputed every 2 frames for responsive 60 FPS)
        if (frameCount % 2 === 0) {
            let lineIdx = 0;
            const linePositionsAttr = lineGeom.attributes.position;
            const lineColorsAttr = lineGeom.attributes.color;
            const maxDistSq = 135 * 135;

            for (let i = 0; i < NODE_COUNT && lineIdx < MAX_LINES; i++) {
                const x1 = nodePos.getX(i);
                const y1 = nodePos.getY(i);
                const z1 = nodePos.getZ(i);

                for (let j = i + 1; j < NODE_COUNT && lineIdx < MAX_LINES; j++) {
                    const x2 = nodePos.getX(j);
                    const y2 = nodePos.getY(j);
                    const z2 = nodePos.getZ(j);

                    const dx = x1 - x2;
                    const dy = y1 - y2;
                    const dz = z1 - z2;
                    const distSq = dx * dx + dy * dy + dz * dz;

                    if (distSq < maxDistSq) {
                        const alpha = Math.max(0.12, (1.0 - Math.sqrt(distSq) / 135) * 0.45);

                        linePositionsAttr.setXYZ(lineIdx * 2, x1, y1, z1);
                        linePositionsAttr.setXYZ(lineIdx * 2 + 1, x2, y2, z2);

                        const cr = ambientColorLerp.r * alpha;
                        const cg = ambientColorLerp.g * alpha;
                        const cb = ambientColorLerp.b * alpha;

                        lineColorsAttr.setXYZ(lineIdx * 2, cr, cg, cb);
                        lineColorsAttr.setXYZ(lineIdx * 2 + 1, cr, cg, cb);

                        lineIdx++;
                    }
                }
            }

            lineGeom.setDrawRange(0, lineIdx * 2);
            linePositionsAttr.needsUpdate = true;
            lineColorsAttr.needsUpdate = true;
        }

        // 2.3 Traveling Data Packets / Pulses
        const packetPos = packetGeom.attributes.position;
        for (let i = 0; i < PACKET_COUNT; i++) {
            const pk = packetMeta[i];
            pk.progress += pk.speed;

            if (pk.progress >= 1.0) {
                pk.progress = 0;
                pk.fromNode = pk.toNode;
                pk.toNode = Math.floor(Math.random() * NODE_COUNT);
            }

            const xA = nodePos.getX(pk.fromNode);
            const yA = nodePos.getY(pk.fromNode);
            const zA = nodePos.getZ(pk.fromNode);

            const xB = nodePos.getX(pk.toNode);
            const yB = nodePos.getY(pk.toNode);
            const zB = nodePos.getZ(pk.toNode);

            const px = xA + (xB - xA) * pk.progress;
            const py = yA + (yB - yA) * pk.progress;
            const pz = zA + (zB - zA) * pk.progress;

            packetPos.setXYZ(i, px, py, pz);
        }
        packetPos.needsUpdate = true;

        // 2.4 Autonomous Calm Camera Float & Gentle Parallax
        const camT = timeSec * 0.14;
        const autoCamX = Math.sin(camT * 0.8) * 16;
        const autoCamY = Math.cos(camT * 0.6) * 12;
        const autoCamZ = 480 + Math.sin(camT * 0.5) * 10;

        const targetCamX = autoCamX + mouseNormX * 24;
        const targetCamY = autoCamY - mouseNormY * 18;
        const targetCamZ = autoCamZ;

        camera.position.x += (targetCamX - camera.position.x) * 0.045;
        camera.position.y += (targetCamY - camera.position.y) * 0.045;
        camera.position.z += (targetCamZ - camera.position.z) * 0.045;
        camera.lookAt(0, 0, 0);

        renderer.render(scene, camera);
    }

    requestAnimationFrame(renderAmbient);
}

// 3. DYNAMIC 3D TILT & SPECULAR PHYSICS ON CARDS (MINIMAL & TACTILE)
function init3DTiltCards() {
    function applyTilt(el) {
        if (!el || el._tiltInitialized) return;
        el._tiltInitialized = true;

        let glare = el.querySelector(".tilt-glare-effect");
        if (!glare) {
            glare = document.createElement("div");
            glare.className = "tilt-glare-effect";
            el.appendChild(glare);
        }

        const maxTilt = el.classList.contains("landing-module-card") ? 4.5 : 3.0;

        el.addEventListener("pointermove", (e) => {
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;

            const rotX = -((y - centerY) / centerY) * maxTilt;
            const rotY = ((x - centerX) / centerX) * maxTilt;

            el.style.transform = `perspective(900px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) translateZ(4px) scale3d(1.01, 1.01, 1.01)`;

            if (glare) {
                glare.classList.add("active");
                const pctX = ((x / rect.width) * 100).toFixed(1);
                const pctY = ((y / rect.height) * 100).toFixed(1);
                glare.style.background = `radial-gradient(circle at ${pctX}% ${pctY}%, rgba(255, 255, 255, 0.08) 0%, transparent 65%)`;
            }
        });

        el.addEventListener("pointerleave", () => {
            el.style.transform = "perspective(900px) rotateX(0deg) rotateY(0deg) translateZ(0px) scale3d(1, 1, 1)";
            if (glare) {
                glare.classList.remove("active");
            }
        });
    }

    // Attach to existing cards
    document.querySelectorAll('[data-tilt-3d="true"], .quick-card, .landing-module-card, .sidebar-user-card, .profile-card').forEach(applyTilt);

    // Dynamic observer for incoming chat bubbles
    const chatBox = document.getElementById("chatBox");
    if (chatBox) {
        const obs = new MutationObserver((mutations) => {
            for (const m of mutations) {
                for (const node of m.addedNodes) {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        const bubbles = node.classList?.contains("bubble") ? [node] : node.querySelectorAll?.(".bubble") || [];
                        bubbles.forEach((b) => applyTilt(b));
                    }
                }
            }
        });
        obs.observe(chatBox, { childList: true, subtree: true });
    }
}

// 4. Initialize Dynamic 3D Experience System
function init3DSystem() {
    initThreeAmbientScene();
    initThreeCoreOrb();
    init3DTiltCards();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init3DSystem);
} else {
    init3DSystem();
}

// =========================================================================
// ACADEMIC RECORDS & INSIGHTS CONTROLLER
// =========================================================================

let currentAcademicProfile = null;
let currentFoldersData = null;
let activeOpenedFolderId = null;
let trendChartInstance = null;
let subjectChartInstance = null;
let mentorChatHistoryList = [];

// Unified Academic Data Loader
async function loadAcademicData() {
    await Promise.all([
        loadAcademicProfile(),
        loadFoldersData(),
        loadAcademicPerformance(),
    ]);
}

// 1. Load Academic Profile & Records
async function loadAcademicProfile() {
    const statOverallCgpa = document.getElementById("statOverallCgpa");
    const statLatestSgpa = document.getElementById("statLatestSgpa");
    const statLatestSgpaLabel = document.getElementById("statLatestSgpaLabel");
    const statSemCount = document.getElementById("statSemCount");
    const statDocCount = document.getElementById("statDocCount");
    const storedList = document.getElementById("storedSemestersList");

    try {
        const resp = await fetch("/api/student/academic/profile");
        if (!resp.ok) {
            console.warn("Could not load academic profile:", resp.status);
            return;
        }
        const data = await resp.json();
        if (!data.success || !data.profile) return;

        currentAcademicProfile = data.profile;
        const semesters = currentAcademicProfile.semesters || {};
        const semKeys = Object.keys(semesters).sort((a, b) => parseInt(a) - parseInt(b));
        const docs = currentAcademicProfile.documents || [];

        // 1. Current CGPA (Show N/A if unavailable/0)
        const overallCgpa = currentAcademicProfile.overall_cgpa;
        if (statOverallCgpa) {
            statOverallCgpa.textContent = (overallCgpa && overallCgpa > 0) ? overallCgpa.toFixed(2) : "N/A";
        }

        // 2. Latest Semester SGPA (Show N/A if none)
        if (statLatestSgpa) {
            if (semKeys.length > 0) {
                const latestSemKey = semKeys[semKeys.length - 1];
                const latestSemData = semesters[latestSemKey] || {};
                const latestSgpa = parseFloat(latestSemData.sgpa || 0.0);
                statLatestSgpa.textContent = latestSgpa > 0 ? latestSgpa.toFixed(2) : "N/A";
                if (statLatestSgpaLabel) {
                    statLatestSgpaLabel.textContent = `Latest SGPA (Sem ${latestSemKey})`;
                }
            } else {
                statLatestSgpa.textContent = "N/A";
                if (statLatestSgpaLabel) {
                    statLatestSgpaLabel.textContent = "Latest Semester SGPA";
                }
            }
        }

        // 3. Semesters Recorded
        if (statSemCount) {
            statSemCount.textContent = semKeys.length > 0 ? `${semKeys.length}` : "N/A";
        }

        // 4. Documents Stored
        if (statDocCount) {
            statDocCount.textContent = docs.length > 0 ? `${docs.length}` : "N/A";
        }

        // Render Stored Semester Records List
        if (storedList) {
            if (semKeys.length === 0) {
                storedList.innerHTML = `
                    <div class="academic-empty-state">
                        <p>No semester marksheets recorded yet.</p>
                        <small>Upload your marksheet in Folder 1 (Results) or Folder 2 (DMC) to extract and track your grades.</small>
                    </div>
                `;
            } else {
                storedList.innerHTML = "";
                semKeys.forEach((sk, idx) => {
                    const sem = semesters[sk];
                    const item = document.createElement("div");
                    item.className = "sem-accordion-item" + (idx === semKeys.length - 1 ? " open" : "");

                    const subs = sem.subjects || [];
                    let subsHtml = "";
                    if (subs.length === 0) {
                        subsHtml = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted); padding: 12px;">No individual subject breakdown recorded for this semester.</td></tr>`;
                    } else {
                        subs.forEach((sub) => {
                            const grade = (sub.grade || "P").toUpperCase().trim();
                            let gradeClass = "grade-B";
                            if (grade === "O" || grade === "A+") gradeClass = "grade-Ap";
                            else if (grade === "A") gradeClass = "grade-A";
                            else if (grade === "B+") gradeClass = "grade-Bp";
                            else if (grade === "C" || grade === "P") gradeClass = "grade-C";
                            else if (grade === "F") gradeClass = "grade-F";

                            const marksDisplay = (sub.marks !== null && sub.marks !== undefined) 
                                ? (sub.max_marks ? `${sub.marks}/${sub.max_marks}` : sub.marks) 
                                : "-";

                            subsHtml += `
                                <tr>
                                    <td><code>${escapeHtml(sub.code || "SUB")}</code></td>
                                    <td><strong>${escapeHtml(sub.name || "Course Subject")}</strong></td>
                                    <td><span class="grade-pill ${gradeClass}">${escapeHtml(grade)}</span></td>
                                    <td>${marksDisplay}</td>
                                    <td>${sub.credits || "-"}</td>
                                </tr>
                            `;
                        });
                    }

                    // Build badges for DMC and Result
                    let badgesHtml = "";
                    if (sem.sgpa !== null && sem.sgpa !== undefined && parseFloat(sem.sgpa) > 0) {
                        badgesHtml += `<span class="badge-sgpa">📜 DMC: SGPA ${(parseFloat(sem.sgpa)).toFixed(2)}</span>`;
                    }
                    if (sem.total_credits !== null && sem.total_credits !== undefined && parseFloat(sem.total_credits) > 0) {
                        badgesHtml += `<span class="badge-credits">${sem.total_credits} Credits</span>`;
                    }
                    if (sem.result_status) {
                        badgesHtml += `<span class="badge-status" style="background:rgba(56,189,248,0.15);color:#38BDF8;border:1px solid rgba(56,189,248,0.3);padding:3px 8px;border-radius:12px;font-size:0.75rem;font-weight:600;">📄 Result: ${escapeHtml(sem.result_status)}</span>`;
                    }

                    item.innerHTML = `
                        <div class="sem-header">
                            <div class="sem-title">
                                <span class="sem-icon">
                                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#60A5FA" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
                                </span>
                                <strong>Semester ${escapeHtml(sk)} (${escapeHtml(sem.academic_year || "2024-25")})</strong>
                            </div>
                            <div class="sem-badges">
                                ${badgesHtml}
                                <div class="sem-actions">
                                    <button type="button" class="sem-delete-btn" data-delete-sem="${sk}" title="Delete semester record">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                                    </button>
                                    <span class="sem-toggle-icon">
                                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
                                    </span>
                                </div>
                            </div>
                        </div>
                        <div class="sem-body">
                            <table class="subs-table">
                                <thead>
                                    <tr>
                                        <th>Code</th>
                                        <th>Course Title</th>
                                        <th>Grade</th>
                                        <th>Marks</th>
                                        <th>Credits</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${subsHtml}
                                </tbody>
                            </table>
                        </div>
                    `;

                    // Accordion toggle
                    const header = item.querySelector(".sem-header");
                    header.addEventListener("click", (e) => {
                        if (e.target.closest(".sem-delete-btn")) return;
                        item.classList.toggle("open");
                    });

                    // Delete button
                    const delBtn = item.querySelector(".sem-delete-btn");
                    if (delBtn) {
                        delBtn.addEventListener("click", async (e) => {
                            e.stopPropagation();
                            if (!confirm(`Are you sure you want to delete Semester ${sk} from your recorded academic history?`)) return;
                            try {
                                const delResp = await fetch(`/api/student/academic/record/${sk}`, { method: "DELETE" });
                                const delData = await delResp.json();
                                if (delData.success) {
                                    loadAcademicData();
                                }
                            } catch (err) {
                                alert("Could not delete record: " + err);
                            }
                        });
                    }

                    storedList.appendChild(item);
                });
            }
        }

    } catch (err) {
        console.error("Error in loadAcademicProfile:", err);
    }
}

// 2. Load and Render 3 Document Folders
async function loadFoldersData() {
    const badgeResults = document.getElementById("folderBadgeResults");
    const badgeDmc = document.getElementById("folderBadgeDmc");
    const badgeOther = document.getElementById("folderBadgeOther");

    try {
        const resp = await fetch("/api/student/academic/folders");
        if (!resp.ok) return;
        const data = await resp.json();
        if (!data.success || !data.folders) return;

        currentFoldersData = data.folders;

        const countResults = data.folders.results?.count || 0;
        const countDmc = data.folders.dmc?.count || 0;
        const countOther = data.folders.other?.count || 0;

        if (badgeResults) badgeResults.textContent = `${countResults} file${countResults === 1 ? '' : 's'}`;
        if (badgeDmc) badgeDmc.textContent = `${countDmc} file${countDmc === 1 ? '' : 's'}`;
        if (badgeOther) badgeOther.textContent = `${countOther} file${countOther === 1 ? '' : 's'}`;

        // If a folder drawer is currently open, refresh its document list
        if (activeOpenedFolderId && currentFoldersData[activeOpenedFolderId]) {
            renderFolderDrawer(activeOpenedFolderId);
        }
    } catch (err) {
        console.error("Error loading folders data:", err);
    }
}

function openFolderDrawer(folderId) {
    activeOpenedFolderId = folderId;
    const drawer = document.getElementById("activeFolderPanel");
    const breadcrumb = document.getElementById("activeFolderBreadcrumb");

    if (!drawer) return;
    drawer.hidden = false;

    const folderNames = {
        results: "Results & Marksheets",
        dmc: "DMC (Detailed Marks Certificate)",
        other: "Other Documents",
    };

    if (breadcrumb) breadcrumb.textContent = folderNames[folderId] || "Documents";
    renderFolderDrawer(folderId);
    drawer.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function closeFolderDrawer() {
    activeOpenedFolderId = null;
    const drawer = document.getElementById("activeFolderPanel");
    if (drawer) drawer.hidden = true;
}

function renderFolderDrawer(folderId) {
    const listEl = document.getElementById("activeFolderDocsList");
    const countChip = document.getElementById("activeFolderCountChip");
    if (!listEl || !currentFoldersData) return;

    const folderInfo = currentFoldersData[folderId] || { count: 0, documents: [] };
    const docs = folderInfo.documents || [];

    if (countChip) countChip.textContent = `${docs.length} file${docs.length === 1 ? "" : "s"}`;

    if (docs.length === 0) {
        listEl.innerHTML = `
            <div class="academic-empty-state">
                <p>No documents uploaded in this folder yet.</p>
                <small>Click "Upload Into Folder" to add a PDF or image file.</small>
            </div>
        `;
        return;
    }

    listEl.innerHTML = "";
    docs.forEach((doc) => {
        const item = document.createElement("div");
        item.className = "folder-doc-item";

        const isPdf = (doc.file_ext || "").toLowerCase() === "pdf";
        const fileIconSvg = isPdf 
            ? `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#F87171" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>`
            : `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><circle cx="8.5" cy="8.5" r="1.5"></circle><polyline points="21 15 16 10 5 21"></polyline></svg>`;
        const kb = doc.file_size ? Math.round(doc.file_size / 1024) : 0;
        const sizeStr = kb > 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${kb} KB`;
        const uploadDateStr = doc.uploaded_at ? new Date(doc.uploaded_at).toLocaleDateString() : "";

        let dmcBadgeHtml = "";
        if (doc.folder === "results") {
            dmcBadgeHtml = `<span class="dmc-chip" style="background:rgba(56,189,248,0.15);color:#38BDF8;border:1px solid rgba(56,189,248,0.3);">Sem ${doc.semester || ''} Result</span>`;
        } else if (doc.folder === "dmc") {
            dmcBadgeHtml = `<span class="dmc-chip">Sem ${doc.semester || ''} DMC</span>`;
        } else {
            dmcBadgeHtml = `<span class="dmc-chip" style="background:rgba(148,163,184,0.15);color:#94A3B8;border:1px solid rgba(148,163,184,0.3);">Document</span>`;
        }

        item.innerHTML = `
            <div class="doc-item-left">
                <span class="doc-file-icon">${fileIconSvg}</span>
                <div class="doc-item-meta">
                    <strong>${escapeHtml(doc.name || doc.original_filename || "Document")}</strong>
                    <span>${escapeHtml(doc.original_filename || "")} • ${sizeStr} • ${uploadDateStr}</span>
                    ${dmcBadgeHtml}
                </div>
            </div>
            <div class="doc-item-actions">
                <a href="${escapeHtml(doc.url)}" target="_blank" rel="noopener noreferrer" class="doc-action-btn" title="View Document">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                    <span>View</span>
                </a>
                <a href="${escapeHtml(doc.url)}" download="${escapeHtml(doc.original_filename || 'document')}" class="doc-action-btn" title="Download Document">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
                    <span>Download</span>
                </a>
                <button type="button" class="doc-action-btn doc-action-del" data-delete-doc-id="${doc.id}" title="Delete Document">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                    <span>Delete</span>
                </button>
            </div>
        `;

        const delBtn = item.querySelector("[data-delete-doc-id]");
        if (delBtn) {
            delBtn.addEventListener("click", async () => {
                if (!confirm(`Are you sure you want to permanently delete "${doc.name || doc.original_filename}"?`)) return;
                try {
                    const resp = await fetch(`/api/student/academic/document/${doc.id}`, { method: "DELETE" });
                    const resData = await resp.json();
                    if (resData.success) {
                        loadAcademicData();
                    } else {
                        alert(resData.message || "Could not delete document.");
                    }
                } catch (err) {
                    alert("Error deleting document: " + err);
                }
            });
        }

        listEl.appendChild(item);
    });
}

// 3. Document Upload Modal & Event Listeners
const docUploadModal = document.getElementById("docUploadModal");
const docUploadModalClose = document.getElementById("docUploadModalClose");
const docUploadCancelBtn = document.getElementById("docUploadCancelBtn");
const docUploadSubmitBtn = document.getElementById("docUploadSubmitBtn");
const docTargetFolderSelect = document.getElementById("docTargetFolderSelect");
const docUploadTitleInput = document.getElementById("docUploadTitleInput");
const modalDropzone = document.getElementById("modalDropzone");
const modalFileInput = document.getElementById("modalFileInput");
const modalDropPrompt = document.getElementById("modalDropPrompt");
const modalDropSelected = document.getElementById("modalDropSelected");
const modalSelectedFileName = document.getElementById("modalSelectedFileName");
const modalSelectedFileSize = document.getElementById("modalSelectedFileSize");
const modalRemoveFileBtn = document.getElementById("modalRemoveFileBtn");
const docUploadStatusBanner = document.getElementById("docUploadStatusBanner");
const docUploadStatusMsg = document.getElementById("docUploadStatusMsg");
const docUploadSpinner = document.getElementById("docUploadSpinner");
const docUploadBtnText = document.getElementById("docUploadBtnText");

function openDocUploadModal(targetFolder = "auto") {
    if (!docUploadModal) return;
    docUploadModal.removeAttribute("hidden");
    docUploadModal.hidden = false;
    docUploadModal.classList.add("auth-modal-open");
    docUploadModal.setAttribute("aria-hidden", "false");
    document.body.classList.add("modal-open");

    if (docTargetFolderSelect) docTargetFolderSelect.value = targetFolder;
    if (docUploadTitleInput) docUploadTitleInput.value = "";
    resetModalFileUpload();
}

function closeDocUploadModal() {
    if (!docUploadModal) return;
    docUploadModal.classList.remove("auth-modal-open");
    docUploadModal.hidden = true;
    docUploadModal.setAttribute("hidden", "");
    docUploadModal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
    resetModalFileUpload();
}

function resetModalFileUpload() {
    if (modalFileInput) modalFileInput.value = "";
    if (modalDropPrompt) modalDropPrompt.hidden = false;
    if (modalDropSelected) modalDropSelected.hidden = true;
    if (docUploadSubmitBtn) docUploadSubmitBtn.disabled = true;
    if (docUploadStatusBanner) docUploadStatusBanner.hidden = true;
    if (docUploadSpinner) docUploadSpinner.hidden = true;
    if (docUploadBtnText) docUploadBtnText.textContent = "Upload Document";
}

if (docUploadModalClose) docUploadModalClose.addEventListener("click", closeDocUploadModal);
if (docUploadCancelBtn) docUploadCancelBtn.addEventListener("click", closeDocUploadModal);
if (docUploadModal) {
    docUploadModal.addEventListener("click", (e) => {
        if (e.target === docUploadModal) closeDocUploadModal();
    });
}

// Attach Folder Card Buttons
document.querySelectorAll("[data-open-folder]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
        e.stopPropagation();
        openFolderDrawer(btn.dataset.openFolder);
    });
});

document.querySelectorAll(".compact-folder-card").forEach((card) => {
    card.addEventListener("click", (e) => {
        if (e.target.closest("button")) return;
        const fid = card.dataset.folderTarget;
        if (fid) openFolderDrawer(fid);
    });
});

document.querySelectorAll("[data-upload-folder]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
        e.stopPropagation();
        openDocUploadModal(btn.dataset.uploadFolder);
    });
});

const drawerUploadBtn = document.getElementById("drawerUploadBtn");
if (drawerUploadBtn) {
    drawerUploadBtn.addEventListener("click", () => {
        openDocUploadModal(activeOpenedFolderId || "auto");
    });
}

const quickUploadDmcBtn = document.getElementById("quickUploadDmcBtn");
if (quickUploadDmcBtn) {
    quickUploadDmcBtn.addEventListener("click", () => {
        openDocUploadModal("dmc");
    });
}

const closeFolderDrawerBtn = document.getElementById("closeFolderDrawerBtn");
if (closeFolderDrawerBtn) {
    closeFolderDrawerBtn.addEventListener("click", closeFolderDrawer);
}

// Modal Dropzone
if (modalDropzone && modalFileInput) {
    modalDropzone.addEventListener("click", (e) => {
        if (e.target.closest("#modalRemoveFileBtn")) return;
        modalFileInput.click();
    });

    modalDropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        modalDropzone.classList.add("dragover");
    });

    modalDropzone.addEventListener("dragleave", () => {
        modalDropzone.classList.remove("dragover");
    });

    modalDropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        modalDropzone.classList.remove("dragover");
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            modalFileInput.files = e.dataTransfer.files;
            handleModalFileSelected(modalFileInput.files[0]);
        }
    });

    modalFileInput.addEventListener("change", () => {
        if (modalFileInput.files && modalFileInput.files.length > 0) {
            handleModalFileSelected(modalFileInput.files[0]);
        }
    });
}

function handleModalFileSelected(file) {
    if (!file) return;
    if (modalDropPrompt) modalDropPrompt.hidden = true;
    if (modalDropSelected) modalDropSelected.hidden = false;
    if (modalSelectedFileName) modalSelectedFileName.textContent = file.name;
    if (modalSelectedFileSize) {
        const kb = Math.round(file.size / 1024);
        modalSelectedFileSize.textContent = kb > 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${kb} KB`;
    }
    if (docUploadSubmitBtn) docUploadSubmitBtn.disabled = false;
}

if (modalRemoveFileBtn) {
    modalRemoveFileBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        resetModalFileUpload();
    });
}

// Upload Submission Handler
if (docUploadSubmitBtn) {
    docUploadSubmitBtn.addEventListener("click", async () => {
        if (!modalFileInput.files || modalFileInput.files.length === 0) return;
        const file = modalFileInput.files[0];
        const folder = docTargetFolderSelect ? docTargetFolderSelect.value : "auto";
        const title = docUploadTitleInput ? docUploadTitleInput.value : "";

        docUploadSubmitBtn.disabled = true;
        if (docUploadSpinner) docUploadSpinner.hidden = false;
        if (docUploadBtnText) docUploadBtnText.textContent = "Processing...";
        if (docUploadStatusBanner) {
            docUploadStatusBanner.hidden = false;
            if (docUploadStatusMsg) docUploadStatusMsg.textContent = "Uploading file and running OCR extraction...";
        }

        const formData = new FormData();
        formData.append("file", file);
        formData.append("folder", folder);
        formData.append("title", title);

        try {
            const resp = await fetch("/api/student/academic/upload-document", {
                method: "POST",
                body: formData,
            });
            const result = await resp.json();

            if (result.success) {
                // Immediately refresh background academic data so records are never out-of-sync
                await loadAcademicData();

                if (result.action_required === "confirm_marksheet") {
                    closeDocUploadModal();
                    openMarksheetVerifyModal(
                        result.doc?.id,
                        result.extracted_data,
                        result.is_duplicate,
                        result.existing_record,
                        result.doc_type || (folder === "results" ? "results" : "dmc")
                    );
                } else {
                    closeDocUploadModal();
                }
            } else {
                if (docUploadStatusBanner) {
                    docUploadStatusBanner.style.color = "#F87171";
                    if (docUploadStatusMsg) docUploadStatusMsg.textContent = result.message || "Failed to upload document.";
                }
                docUploadSubmitBtn.disabled = false;
                if (docUploadSpinner) docUploadSpinner.hidden = true;
                if (docUploadBtnText) docUploadBtnText.textContent = "Upload Document";
            }
        } catch (err) {
            console.error("Upload error:", err);
            if (docUploadStatusBanner) {
                docUploadStatusBanner.style.color = "#F87171";
                if (docUploadStatusMsg) docUploadStatusMsg.textContent = "Error: " + err.message;
            }
            docUploadSubmitBtn.disabled = false;
            if (docUploadSpinner) docUploadSpinner.hidden = true;
            if (docUploadBtnText) docUploadBtnText.textContent = "Upload Document";
        }
    });
}

// 4. Marksheet OCR Verification & Confirmation Modal
const marksheetVerifyModal = document.getElementById("marksheetVerifyModal");
const marksheetVerifyClose = document.getElementById("marksheetVerifyClose");
const verifyCancelBtn = document.getElementById("verifyCancelBtn");
const verifyConfirmBtn = document.getElementById("verifyConfirmBtn");
const verifyDocId = document.getElementById("verifyDocId");
const verifySemester = document.getElementById("verifySemester");
const verifySgpa = document.getElementById("verifySgpa");
const verifyCgpa = document.getElementById("verifyCgpa");
const verifyCredits = document.getElementById("verifyCredits");
const verifySession = document.getElementById("verifySession");
const verifySubsTableBody = document.getElementById("verifySubsTableBody");
const duplicateSemNotice = document.getElementById("duplicateSemNotice");
const addVerifySubjectRowBtn = document.getElementById("addVerifySubjectRowBtn");
const verifySpinner = document.getElementById("verifySpinner");

function openMarksheetVerifyModal(docId, extractedData = {}, isDuplicate = false, existingRecord = null, docType = "dmc") {
    if (!marksheetVerifyModal) return;
    marksheetVerifyModal.removeAttribute("hidden");
    marksheetVerifyModal.hidden = false;
    marksheetVerifyModal.classList.add("auth-modal-open");
    marksheetVerifyModal.setAttribute("aria-hidden", "false");
    document.body.classList.add("modal-open");

    const actualDocType = docType || extractedData.doc_type || "dmc";
    const verifyDocType = document.getElementById("verifyDocType");
    if (verifyDocType) verifyDocType.value = actualDocType;

    const verifyDocTypeBadge = document.getElementById("verifyDocTypeBadge");
    const verifyModalTitle = document.getElementById("verifyModalTitle");
    const verifyModalSubtitle = document.getElementById("verifyModalSubtitle");
    const verifyDmcSpecificFields = document.getElementById("verifyDmcSpecificFields");
    const verifyResultSpecificFields = document.getElementById("verifyResultSpecificFields");
    const verifyResultStatus = document.getElementById("verifyResultStatus");
    const verifyMarksHeader = document.getElementById("verifyMarksHeader");
    const verifyCreditsHeader = document.getElementById("verifyCreditsHeader");

    if (verifyDocId) verifyDocId.value = docId || "";
    if (verifySemester) verifySemester.value = extractedData.semester || "1";
    if (verifySession) verifySession.value = extractedData.academic_year || "2024-2025";

    if (actualDocType === "results") {
        if (verifyDocTypeBadge) verifyDocTypeBadge.textContent = "📄 Result / Marksheet Verification";
        if (verifyModalTitle) verifyModalTitle.textContent = "Verify & Confirm Result / Marksheet";
        if (verifyModalSubtitle) verifyModalSubtitle.textContent = "Review extracted subject marks and examination status. Course credits and SGPA are recorded via official DMC.";
        if (verifyDmcSpecificFields) verifyDmcSpecificFields.hidden = true;
        if (verifyResultSpecificFields) verifyResultSpecificFields.hidden = false;
        if (verifyResultStatus) verifyResultStatus.value = extractedData.result_status || "PASS";
        if (verifyMarksHeader) verifyMarksHeader.hidden = false;
        if (verifyCreditsHeader) verifyCreditsHeader.hidden = true;
    } else {
        if (verifyDocTypeBadge) verifyDocTypeBadge.textContent = "📜 DMC Verification";
        if (verifyModalTitle) verifyModalTitle.textContent = "Verify & Confirm Detailed Marks Certificate";
        if (verifyModalSubtitle) verifyModalSubtitle.textContent = "Review extracted course credits, semester SGPA, and cumulative CGPA.";
        if (verifyDmcSpecificFields) verifyDmcSpecificFields.hidden = false;
        if (verifyResultSpecificFields) verifyResultSpecificFields.hidden = true;
        if (verifySgpa) verifySgpa.value = extractedData.sgpa || "";
        if (verifyCgpa) verifyCgpa.value = extractedData.cgpa || "";
        if (verifyCredits) verifyCredits.value = extractedData.total_credits || "22";
        if (verifyMarksHeader) verifyMarksHeader.hidden = true;
        if (verifyCreditsHeader) verifyCreditsHeader.hidden = false;
    }

    if (duplicateSemNotice) {
        duplicateSemNotice.hidden = !isDuplicate;
    }

    renderVerifySubjectRows(extractedData.subjects || [], actualDocType);
}

function closeMarksheetVerifyModal() {
    if (!marksheetVerifyModal) return;
    marksheetVerifyModal.classList.remove("auth-modal-open");
    marksheetVerifyModal.hidden = true;
    marksheetVerifyModal.setAttribute("hidden", "");
    marksheetVerifyModal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("modal-open");
}

if (marksheetVerifyClose) marksheetVerifyClose.addEventListener("click", closeMarksheetVerifyModal);
if (verifyCancelBtn) verifyCancelBtn.addEventListener("click", closeMarksheetVerifyModal);
if (marksheetVerifyModal) {
    marksheetVerifyModal.addEventListener("click", (e) => {
        if (e.target === marksheetVerifyModal) closeMarksheetVerifyModal();
    });
}

function renderVerifySubjectRows(subjects, docType = "dmc") {
    if (!verifySubsTableBody) return;
    verifySubsTableBody.innerHTML = "";

    const list = subjects.length > 0 ? subjects : [{ code: "", name: "", grade: "A", marks: 80, credits: 4 }];
    list.forEach((sub) => addVerifySubjectRow(sub, docType));
}

function addVerifySubjectRow(sub = {}, docType = "dmc") {
    if (!verifySubsTableBody) return;
    const isResult = docType === "results";
    const tr = document.createElement("tr");

    const marksCol = isResult ? `
        <td><input type="number" class="verify-input sub-marks" value="${sub.marks !== null && sub.marks !== undefined ? sub.marks : ''}" placeholder="Obtained Marks" /></td>
    ` : `<td hidden><input type="number" class="verify-input sub-marks" value="" /></td>`;

    const creditsCol = !isResult ? `
        <td><input type="number" step="0.5" class="verify-input sub-credits" value="${sub.credits || '4'}" placeholder="Credits" /></td>
    ` : `<td hidden><input type="number" class="verify-input sub-credits" value="" /></td>`;

    tr.innerHTML = `
        <td><input type="text" class="verify-input sub-code" value="${escapeHtml(sub.code || '')}" placeholder="CS-14401" /></td>
        <td><input type="text" class="verify-input sub-name" value="${escapeHtml(sub.name || '')}" placeholder="Operating Systems" /></td>
        <td>
            <select class="verify-input sub-grade">
                <option value="O" ${sub.grade === "O" ? "selected" : ""}>O</option>
                <option value="A+" ${sub.grade === "A+" || !sub.grade ? "selected" : ""}>A+</option>
                <option value="A" ${sub.grade === "A" ? "selected" : ""}>A</option>
                <option value="B+" ${sub.grade === "B+" ? "selected" : ""}>B+</option>
                <option value="B" ${sub.grade === "B" ? "selected" : ""}>B</option>
                <option value="C" ${sub.grade === "C" ? "selected" : ""}>C</option>
                <option value="P" ${sub.grade === "P" ? "selected" : ""}>P</option>
                <option value="F" ${sub.grade === "F" ? "selected" : ""}>F</option>
            </select>
        </td>
        ${marksCol}
        ${creditsCol}
        <td><button type="button" class="row-del-btn" title="Remove row">✕</button></td>
    `;

    tr.querySelector(".row-del-btn").addEventListener("click", () => tr.remove());
    verifySubsTableBody.appendChild(tr);
}

if (addVerifySubjectRowBtn) {
    addVerifySubjectRowBtn.addEventListener("click", () => {
        const actualDocType = document.getElementById("verifyDocType")?.value || "dmc";
        addVerifySubjectRow({}, actualDocType);
    });
}

// Confirmation Submit
if (verifyConfirmBtn) {
    verifyConfirmBtn.addEventListener("click", async () => {
        const actualDocType = document.getElementById("verifyDocType")?.value || "dmc";
        const sem = parseInt(verifySemester ? verifySemester.value : "1");
        const sessionVal = verifySession ? verifySession.value.trim() : "2024-2025";
        const docId = verifyDocId ? verifyDocId.value : "";

        let sgpa = null;
        let cgpa = null;
        let credits = null;
        let resultStatus = "PASS";

        if (actualDocType === "dmc") {
            sgpa = parseFloat(verifySgpa ? verifySgpa.value : "0.0") || 0.0;
            cgpa = verifyCgpa && verifyCgpa.value ? parseFloat(verifyCgpa.value) : null;
            credits = parseFloat(verifyCredits ? verifyCredits.value : "22") || 22.0;
        } else {
            resultStatus = document.getElementById("verifyResultStatus")?.value || "PASS";
        }

        const subjects = [];
        if (verifySubsTableBody) {
            verifySubsTableBody.querySelectorAll("tr").forEach((tr) => {
                const code = tr.querySelector(".sub-code")?.value.trim() || "";
                const name = tr.querySelector(".sub-name")?.value.trim() || "";
                const grade = tr.querySelector(".sub-grade")?.value.trim() || "A";
                const marksVal = tr.querySelector(".sub-marks")?.value.trim();
                const marks = marksVal ? parseFloat(marksVal) : null;
                const credVal = tr.querySelector(".sub-credits")?.value.trim();
                const cred = credVal ? parseFloat(credVal) : (actualDocType === "dmc" ? 4 : null);
                if (code || name) {
                    subjects.push({
                        code,
                        name: name || code,
                        grade,
                        marks: marks,
                        max_marks: 100,
                        credits: cred,
                    });
                }
            });
        }

        const marksheetPayload = {
            doc_type: actualDocType,
            semester: sem,
            sgpa: sgpa,
            cgpa: cgpa,
            total_credits: credits,
            result_status: resultStatus,
            academic_year: sessionVal,
            subjects: subjects,
        };

        verifyConfirmBtn.disabled = true;
        if (verifySpinner) verifySpinner.hidden = false;

        try {
            const resp = await fetch("/api/student/academic/confirm-marksheet", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    doc_id: docId,
                    doc_type: actualDocType,
                    marksheet_data: marksheetPayload,
                }),
            });
            const result = await resp.json();

            if (result.success) {
                closeMarksheetVerifyModal();
                await loadAcademicData();
            } else {
                alert(result.message || "Failed to save verified record.");
            }
        } catch (err) {
            console.error("Error saving verified marksheet:", err);
            alert("Error: " + err.message);
        } finally {
            verifyConfirmBtn.disabled = false;
            if (verifySpinner) verifySpinner.hidden = true;
        }
    });
}

// 5. Dynamic Semester-wise Academic Performance Analysis
let currentPerformanceData = null;
let currentSelectedSemester = null;

async function loadAcademicPerformance() {
    const emptyState = document.getElementById("academicPerfEmptyState");
    const content = document.getElementById("academicPerfContent");
    const semSelect = document.getElementById("academicSemesterSelect");

    try {
        const resp = await fetch("/api/student/academic/performance-analysis");
        if (!resp.ok) return;
        const data = await resp.json();

        if (data.success && data.analysis && data.analysis.has_data) {
            currentPerformanceData = data.analysis;
            if (emptyState) emptyState.hidden = true;
            if (content) content.hidden = false;

            // Initialize semester dropdown with available recorded semesters
            initSemesterDropdown(currentPerformanceData);

            // Render overall progression line chart
            renderSemesterTrendChart(currentPerformanceData.semester_trends || []);

            // Render active semester view (defaults to latest available semester)
            const activeSem = currentPerformanceData.active_semester || currentPerformanceData.latest_semester || 1;
            currentSelectedSemester = activeSem;
            if (semSelect) {
                semSelect.value = String(activeSem);
            }
            renderSelectedSemesterAnalysis(activeSem);
        } else {
            currentPerformanceData = null;
            if (emptyState) emptyState.hidden = false;
            if (content) content.hidden = true;
        }
    } catch (err) {
        console.error("Error loading performance analysis:", err);
    }
}

function initSemesterDropdown(analysis) {
    const semSelect = document.getElementById("academicSemesterSelect");
    if (!semSelect) return;

    const availableSemesters = (analysis.available_semesters || []).map(Number);

    // Populate or format options 1 to 8 with indicator if recorded
    Array.from(semSelect.options).forEach((opt) => {
        const semNum = parseInt(opt.value, 10);
        const isRecorded = availableSemesters.includes(semNum);
        opt.textContent = isRecorded ? `Semester ${semNum} (Recorded)` : `Semester ${semNum}`;
    });

    // Attach listener once
    if (!semSelect.dataset.listenerAttached) {
        semSelect.dataset.listenerAttached = "true";
        semSelect.addEventListener("change", (e) => {
            const semVal = parseInt(e.target.value, 10);
            currentSelectedSemester = semVal;
            renderSelectedSemesterAnalysis(semVal);
        });
    }
}

function renderSelectedSemesterAnalysis(semesterNum) {
    if (!currentPerformanceData) return;

    const semSelect = document.getElementById("academicSemesterSelect");
    if (semSelect && semSelect.value !== String(semesterNum)) {
        semSelect.value = String(semesterNum);
    }

    const statusBadge = document.getElementById("semDataStatusBadge");
    const noDataCard = document.getElementById("semNoDataCard");
    const activeContent = document.getElementById("semActiveContent");
    const noDataTitle = document.getElementById("semNoDataTitle");

    // KPI Elements
    const sgpaEl = document.getElementById("semSummarySgpa");
    const sgpaSubEl = document.getElementById("semSummarySgpaSub");
    const subjectsEl = document.getElementById("semSummarySubjects");
    const creditsSubEl = document.getElementById("semSummaryCreditsSub");
    const highestEl = document.getElementById("semSummaryHighest");
    const highestScoreEl = document.getElementById("semSummaryHighestScore");
    const lowestEl = document.getElementById("semSummaryLowest");
    const lowestScoreEl = document.getElementById("semSummaryLowestScore");
    const impCard = document.getElementById("semSummaryImpCard");
    const impCountEl = document.getElementById("semSummaryImpCount");
    const impSubEl = document.getElementById("semSummaryImpSub");

    const semData = currentPerformanceData.semesters_analysis
        ? currentPerformanceData.semesters_analysis[String(semesterNum)]
        : null;

    if (!semData || !semData.subjects || semData.subjects.length === 0) {
        // No records available for this semester
        if (statusBadge) {
            statusBadge.textContent = "Not Uploaded";
            statusBadge.className = "sem-status-badge status-none";
        }
        if (noDataCard) {
            noDataCard.hidden = false;
            if (noDataTitle) noDataTitle.textContent = `No academic records available for Semester ${semesterNum}.`;
        }
        if (activeContent) activeContent.hidden = true;

        // Reset KPIs
        if (sgpaEl) sgpaEl.textContent = "—";
        if (sgpaSubEl) sgpaSubEl.textContent = `Semester ${semesterNum}`;
        if (subjectsEl) subjectsEl.textContent = "0";
        if (creditsSubEl) creditsSubEl.textContent = "0 Modules";
        if (highestEl) highestEl.textContent = "—";
        if (highestScoreEl) highestScoreEl.textContent = "—";
        if (lowestEl) lowestEl.textContent = "—";
        if (lowestScoreEl) lowestScoreEl.textContent = "—";
        if (impCountEl) impCountEl.textContent = "—";
        if (impSubEl) impSubEl.textContent = "No data recorded";
        if (impCard) impCard.classList.remove("has-danger");

        // Destroy old bar chart instance
        if (subjectChartInstance) {
            subjectChartInstance.destroy();
            subjectChartInstance = null;
        }
        return;
    }

    // Records exist for this semester
    if (statusBadge) {
        statusBadge.textContent = "Recorded";
        statusBadge.className = "sem-status-badge";
    }
    if (noDataCard) noDataCard.hidden = true;
    if (activeContent) activeContent.hidden = false;

    // 1. Populate Semester Summary KPIs
    if (sgpaEl) {
        sgpaEl.textContent = (semData.sgpa !== null && semData.sgpa !== undefined && parseFloat(semData.sgpa) > 0)
            ? Number(semData.sgpa).toFixed(2)
            : "N/A";
    }
    if (sgpaSubEl) {
        sgpaSubEl.textContent = (semData.sgpa !== null && parseFloat(semData.sgpa) > 0)
            ? `Official SGPA (Sem ${semesterNum})`
            : "Marksheet Record";
    }
    if (subjectsEl) {
        subjectsEl.textContent = semData.total_subjects || semData.subjects.length;
    }
    if (creditsSubEl) {
        creditsSubEl.textContent = `${semData.total_credits || 0} Credits (${semData.academic_year || '2024-25'})`;
    }

    if (highestEl) {
        highestEl.textContent = semData.highest_subject ? semData.highest_subject.name : "—";
        highestEl.title = semData.highest_subject ? semData.highest_subject.name : "";
    }
    if (highestScoreEl) {
        highestScoreEl.textContent = semData.highest_subject
            ? `${semData.highest_subject.marks}/${semData.highest_subject.max_marks} (${semData.highest_subject.percentage}%)`
            : "—";
    }

    if (lowestEl) {
        lowestEl.textContent = semData.lowest_subject ? semData.lowest_subject.name : "—";
        lowestEl.title = semData.lowest_subject ? semData.lowest_subject.name : "";
    }
    if (lowestScoreEl) {
        lowestScoreEl.textContent = semData.lowest_subject
            ? `${semData.lowest_subject.marks}/${semData.lowest_subject.max_marks} (${semData.lowest_subject.percentage}%)`
            : "—";
    }

    const impCount = semData.improvement_count || 0;
    if (impCountEl) impCountEl.textContent = impCount;
    if (impSubEl) {
        impSubEl.textContent = impCount > 0 ? `${impCount} subject${impCount > 1 ? 's' : ''} < 65%` : "All on track! 🎉";
    }
    if (impCard) {
        if (impCount > 0) impCard.classList.add("has-danger");
        else impCard.classList.remove("has-danger");
    }

    // 2. Render Dynamic Subject Performance Bar Chart
    const chartTitle = document.getElementById("semSubjectChartTitle");
    const chartSub = document.getElementById("semSubjectChartSub");
    if (chartTitle) chartTitle.textContent = `Semester ${semesterNum} Subject Performance`;
    if (chartSub) chartSub.textContent = `Comparing obtained marks vs max marks for ${semData.total_subjects} subjects`;
    renderSemesterSubjectBarChart(semData.subjects || []);

    // 3. Render Subject Performance Categorization Table
    renderSemesterSubjectTable(semData.subjects || []);

    // 4. Render Strengths & Improvement Suggestions
    renderSemesterStrengthsAndSuggestions(semData, semesterNum);
}

function renderSemesterSubjectBarChart(subjects) {
    const canvas = document.getElementById("semesterSubjectBarChart");
    if (!canvas) return;

    if (subjectChartInstance) {
        subjectChartInstance.destroy();
        subjectChartInstance = null;
    }

    if (!window.Chart) {
        canvas.parentElement.innerHTML = `<div style="padding: 20px; text-align: center; color: var(--text-muted);">${subjects.map(s => `${s.name}: ${s.marks}/${s.max_marks}`).join(' | ')}</div>`;
        return;
    }

    const labels = subjects.map((s) => (s.name.length > 18 ? s.name.substring(0, 16) + "…" : s.name));
    const obtainedData = subjects.map((s) => s.marks);
    const maxData = subjects.map((s) => s.max_marks || 100);

    const barColors = subjects.map((s) => {
        if (s.percentage >= 80) return "rgba(16, 185, 129, 0.85)";  // Emerald
        if (s.percentage >= 65) return "rgba(59, 130, 246, 0.85)";   // Blue
        if (s.percentage >= 50) return "rgba(245, 158, 11, 0.85)";   // Amber
        return "rgba(239, 68, 68, 0.85)";                            // Red
    });

    const borderColors = subjects.map((s) => {
        if (s.percentage >= 80) return "#10B981";
        if (s.percentage >= 65) return "#3B82F6";
        if (s.percentage >= 50) return "#F59E0B";
        return "#EF4444";
    });

    subjectChartInstance = new Chart(canvas, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [
                {
                    label: "Obtained Marks",
                    data: obtainedData,
                    backgroundColor: barColors,
                    borderColor: borderColors,
                    borderWidth: 1.5,
                    borderRadius: 6,
                    maxBarThickness: 32,
                    order: 1,
                },
                {
                    label: "Maximum Marks",
                    data: maxData,
                    backgroundColor: "rgba(148, 163, 184, 0.16)",
                    borderColor: "rgba(148, 163, 184, 0.35)",
                    borderWidth: 1,
                    borderRadius: 6,
                    maxBarThickness: 32,
                    order: 2,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    min: 0,
                    suggestedMax: 100,
                    grid: { color: "rgba(255, 255, 255, 0.06)" },
                    ticks: { color: "#94A3B8" },
                    title: {
                        display: true,
                        text: "Marks",
                        color: "#64748B",
                        font: { size: 11, weight: "600" },
                    },
                },
                x: {
                    grid: { color: "rgba(255, 255, 255, 0.04)" },
                    ticks: {
                        color: "#94A3B8",
                        font: { size: 10 },
                        maxRotation: 25,
                        minRotation: 0,
                    },
                },
            },
            plugins: {
                legend: {
                    display: false,
                },
                tooltip: {
                    backgroundColor: "#0B1427",
                    titleColor: "#FFFFFF",
                    bodyColor: "#E2E8F0",
                    borderColor: "rgba(56, 189, 248, 0.25)",
                    borderWidth: 1,
                    padding: 10,
                    callbacks: {
                        title: function (items) {
                            if (!items.length) return "";
                            const idx = items[0].dataIndex;
                            const sub = subjects[idx];
                            return `${sub.name} (${sub.code || 'Course'})`;
                        },
                        label: function (ctx) {
                            const idx = ctx.dataIndex;
                            const sub = subjects[idx];
                            if (ctx.datasetIndex === 0) {
                                return `Marks: ${sub.marks} / ${sub.max_marks} (${sub.percentage}%) • ${sub.category}`;
                            } else {
                                return `Max Marks: ${sub.max_marks} • Grade: ${sub.grade} (${sub.credits} Credits)`;
                            }
                        },
                    },
                },
            },
        },
    });
}

function renderSemesterSubjectTable(subjects) {
    const tbody = document.getElementById("semAnalysisTableBody");
    if (!tbody) return;
    tbody.innerHTML = "";

    subjects.forEach((sub) => {
        const tr = document.createElement("tr");

        let badgeClass = "badge-good";
        if (sub.category === "Excellent") badgeClass = "badge-excellent";
        else if (sub.category === "Needs Improvement") badgeClass = "badge-warning";
        else if (sub.category === "Requires Attention") badgeClass = "badge-danger";

        tr.innerHTML = `
            <td><code class="sem-sub-code">${escapeHtml(sub.code || "SUB")}</code></td>
            <td><strong>${escapeHtml(sub.name || "Subject")}</strong></td>
            <td><span style="font-weight:600; color:#F8FAFC;">${sub.marks}</span></td>
            <td><span style="color:#94A3B8;">${sub.max_marks}</span></td>
            <td><span style="font-weight:700; color:${sub.color || '#38BDF8'};">${sub.percentage}%</span></td>
            <td><span class="category-badge ${badgeClass}">${escapeHtml(sub.category)}</span></td>
            <td>Grade <strong>${escapeHtml(sub.grade || '—')}</strong> <small style="color:#94A3B8;">(${sub.credits || '—'} cr)</small></td>
        `;
        tbody.appendChild(tr);
    });
}

function renderSemesterStrengthsAndSuggestions(semData, semesterNum) {
    const strengthsContainer = document.getElementById("semStrengthsList");
    const improvementsContainer = document.getElementById("semImprovementsList");
    const strengthsTitle = document.getElementById("diagStrengthsTitle");
    const improvementsTitle = document.getElementById("diagImprovementsTitle");

    if (strengthsTitle) strengthsTitle.textContent = `Semester ${semesterNum} Academic Strengths`;
    if (improvementsTitle) improvementsTitle.textContent = `Semester ${semesterNum} Personalized Improvement Suggestions`;

    // 1. Render Strengths
    if (strengthsContainer) {
        strengthsContainer.innerHTML = "";
        const strongSubs = semData.strongest_subjects || [];

        if (strongSubs.length === 0) {
            strengthsContainer.innerHTML = `
                <div style="font-size:0.78rem; color:#94A3B8; padding:8px;">
                    Baseline semester academic performance maintained. Continue focusing on course objectives.
                </div>
            `;
        } else {
            strongSubs.forEach((st) => {
                const item = document.createElement("div");
                item.className = "strength-item-card";
                item.innerHTML = `
                    <div class="strength-header">
                        <span class="strength-sub-title">${escapeHtml(st.subject_name)}</span>
                        <span class="strength-score-pill">${st.marks}/${st.max_marks} (${st.percentage}%)</span>
                    </div>
                    <p class="strength-desc">${escapeHtml(st.highlight)}</p>
                `;
                strengthsContainer.appendChild(item);
            });
        }
    }

    // 2. Render Personalized Improvement Suggestions
    if (improvementsContainer) {
        improvementsContainer.innerHTML = "";
        const suggestions = semData.improvement_suggestions || [];

        if (suggestions.length === 0) {
            // All on track
            improvementsContainer.innerHTML = `
                <div class="all-on-track-banner">
                    <h5>🎉 Outstanding Performance!</h5>
                    <p>All ${semData.total_subjects || 0} subjects in Semester ${semesterNum} meet or exceed good academic standing (≥ 65%). Maintain your disciplined study routine and practice previous-year questions to target distinction.</p>
                </div>
            `;
        } else {
            suggestions.forEach((sug) => {
                const isDanger = sug.category === "Requires Attention";
                const card = document.createElement("div");
                card.className = "improvement-item-card" + (isDanger ? " is-danger" : "");

                const bulletsHtml = (sug.suggestions || [])
                    .map((item) => `<li>${escapeHtml(item)}</li>`)
                    .join("");

                card.innerHTML = `
                    <div class="imp-header">
                        <span class="imp-sub-title">${escapeHtml(sug.subject_name)} <code>(${escapeHtml(sug.code || "SUB")})</code></span>
                        <span class="imp-score-pill">${sug.score}/${sug.max_marks} (${sug.percentage}%)</span>
                    </div>
                    <p class="imp-why-text"><strong>Why attention needed:</strong> ${escapeHtml(sug.why)}</p>
                    <div class="imp-strategy-box">
                        <div class="imp-strategy-title">
                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="9 18 15 12 9 6"></polyline></svg>
                            ${escapeHtml(sug.strategy_title || "Recommended Improvement Actions")}
                        </div>
                        <ul class="imp-sug-bullets">
                            ${bulletsHtml}
                        </ul>
                    </div>
                `;
                improvementsContainer.appendChild(card);
            });
        }
    }
}

const refreshAcademicDataBtn = document.getElementById("refreshAcademicDataBtn");
if (refreshAcademicDataBtn) {
    refreshAcademicDataBtn.addEventListener("click", loadAcademicData);
}


function renderSemesterTrendChart(trends) {
    const canvas = document.getElementById("semesterTrendChart");
    if (!canvas) return;

    if (trendChartInstance) {
        trendChartInstance.destroy();
        trendChartInstance = null;
    }

    if (!window.Chart) {
        canvas.parentElement.innerHTML = `<div style="padding: 20px; text-align: center; color: var(--text-muted);">${trends.map(t => `${t.semester_label}: SGPA ${t.sgpa}`).join(' | ')}</div>`;
        return;
    }

    const labels = trends.map((t) => t.semester_label || `Sem ${t.semester}`);
    const sgpaData = trends.map((t) => t.sgpa);
    const cgpaData = trends.map((t) => t.cgpa);

    trendChartInstance = new Chart(canvas, {
        type: "line",
        data: {
            labels: labels,
            datasets: [
                {
                    label: "Semester SGPA",
                    data: sgpaData,
                    borderColor: "#3A86FF",
                    backgroundColor: "rgba(58, 134, 255, 0.15)",
                    borderWidth: 3,
                    fill: true,
                    tension: 0.35,
                    pointBackgroundColor: "#3A86FF",
                    pointRadius: 5,
                },
                {
                    label: "Cumulative CGPA",
                    data: cgpaData,
                    borderColor: "#38BDF8",
                    backgroundColor: "transparent",
                    borderWidth: 2,
                    borderDash: [5, 5],
                    tension: 0.35,
                    pointBackgroundColor: "#38BDF8",
                    pointRadius: 4,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    min: 0,
                    max: 10,
                    grid: { color: "rgba(255, 255, 255, 0.06)" },
                    ticks: { color: "#94A3B8" },
                },
                x: {
                    grid: { color: "rgba(255, 255, 255, 0.04)" },
                    ticks: { color: "#94A3B8" },
                },
            },
            plugins: {
                legend: {
                    labels: { color: "#E2E8F0", font: { family: "'Inter', sans-serif", size: 12 } },
                },
                tooltip: {
                    backgroundColor: "#16244C",
                    titleColor: "#FFFFFF",
                    bodyColor: "#E2E8F0",
                },
            },
        },
    });
}

// 6. AI Chatbot For College Helpdesk Academic Guidance Launcher
function quickAskMainChat(promptText) {
    if (!promptText) return;
    // Switch to main Helpdesk Chat tab
    switchStudentPortalTab("chat");
    const userInput = document.getElementById("userInput");
    const sendButton = document.getElementById("sendButton");
    if (userInput && sendButton) {
        userInput.value = promptText;
        userInput.dispatchEvent(new Event("input", { bubbles: true }));
        setTimeout(() => {
            sendButton.click();
        }, 120);
    }
}
window.quickAskMainChat = quickAskMainChat;

document.querySelectorAll("[data-quick-prompt]").forEach((chip) => {
    chip.addEventListener("click", () => {
        const prompt = chip.getAttribute("data-quick-prompt");
        if (prompt) quickAskMainChat(prompt);
    });
});

document.querySelectorAll(".query-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
        const q = chip.dataset.quickPrompt || chip.dataset.mentorQuery;
        if (q) quickAskMainChat(q);
    });
});



