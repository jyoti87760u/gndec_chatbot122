const adminRequestList = document.getElementById("adminRequestList");
const adminMessage = document.getElementById("adminMessage");
const statTotal = document.getElementById("statTotal");
const statSubmitted = document.getElementById("statSubmitted");
const statReview = document.getElementById("statReview");
const statApproved = document.getElementById("statApproved");

// Lost & Found Elements
const adminSectionRequests = document.getElementById("adminSectionRequests");
const adminSectionLostFound = document.getElementById("adminSectionLostFound");
const adminLfBadge = document.getElementById("adminLfBadge");
const adminLfReportList = document.getElementById("adminLfReportList");
const lfAdminMessage = document.getElementById("lfAdminMessage");
const lfStatTotal = document.getElementById("lfStatTotal");
const lfStatLost = document.getElementById("lfStatLost");
const lfStatFound = document.getElementById("lfStatFound");
const lfStatMatching = document.getElementById("lfStatMatching");
const lfStatVerified = document.getElementById("lfStatVerified");
const lfStatResolved = document.getElementById("lfStatResolved");
const lfSearchInput = document.getElementById("lfSearchInput");
const lfFilterType = document.getElementById("lfFilterType");
const lfFilterStatus = document.getElementById("lfFilterStatus");
const lfRefreshBtn = document.getElementById("lfRefreshBtn");
const lfSettingsForm = document.getElementById("lfSettingsForm");
const lfDefaultLocation = document.getElementById("lfDefaultLocation");
const lfDefaultInstructions = document.getElementById("lfDefaultInstructions");
const lfSettingsMsg = document.getElementById("lfSettingsMsg");

let allLfReports = [];
let lfSettings = {};

function esc(text) {
    return String(text || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function formatDateTime(isoString) {
    if (!isoString) return "-";
    try {
        const d = new Date(isoString);
        if (isNaN(d.getTime())) return String(isoString);
        return d.toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            hour12: true
        });
    } catch {
        return String(isoString);
    }
}

function formatDateOnly(dateStr) {
    if (!dateStr) return "-";
    try {
        const d = new Date(dateStr);
        if (isNaN(d.getTime())) return String(dateStr);
        return d.toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "short",
            year: "numeric"
        });
    } catch {
        return String(dateStr);
    }
}

function setStats(stats = {}) {
    statTotal.textContent = stats.total ?? 0;
    statSubmitted.textContent = stats.submitted ?? 0;
    statReview.textContent = stats.under_review ?? 0;
    statApproved.textContent = stats.approved ?? 0;
}

function renderRequests(requests = []) {
    if (!adminRequestList) return;

    if (!requests.length) {
        adminRequestList.innerHTML = `<div class="admin-empty">No requests submitted yet.</div>`;
        return;
    }

    adminRequestList.innerHTML = requests.map((request) => `
        <article class="admin-request-card" data-request-id="${esc(request.request_id)}">
            <div class="admin-request-head">
                <div>
                    <h3>${esc(request.request_type)}</h3>
                    <p>${esc(request.request_id)} - ${esc(request.office || "Administrative Office")}</p>
                </div>
                <span class="admin-status">${esc(request.status)}</span>
            </div>

            <div class="admin-request-grid">
                <p><strong>Student:</strong> ${esc(request.student_name || "Not provided")}</p>
                <p><strong>Roll No:</strong> ${esc(request.roll_number || "Not provided")}</p>
                <p><strong>Priority:</strong> ${esc(request.priority || "Normal")}</p>
                <p><strong>Created:</strong> ${esc(request.created_at || "-")}</p>
            </div>

            <div class="admin-reason">
                <strong>Reason</strong>
                <p>${esc(request.reason || "No reason shared by the student.")}</p>
            </div>

            <div class="admin-actions">
                <label>
                    Status
                    <select class="admin-status-select">
                        <option value="Submitted" ${request.status === "Submitted" ? "selected" : ""}>Submitted</option>
                        <option value="Under Review" ${request.status === "Under Review" ? "selected" : ""}>Under Review</option>
                        <option value="Approved" ${request.status === "Approved" ? "selected" : ""}>Approved</option>
                        <option value="Need Admin Action" ${request.status === "Need Admin Action" ? "selected" : ""}>Need Admin Action</option>
                    </select>
                </label>

                <label>
                    Admin Note
                    <textarea class="admin-note-input" rows="3" placeholder="Add internal admin note...">${esc(request.admin_note || "")}</textarea>
                </label>

                <button type="button" class="admin-update-btn">Update Request</button>
            </div>
        </article>
    `).join("");
}

async function loadAdminRequests() {
    try {
        const res = await fetch("/admin/requests");
        const data = await res.json();
        setStats(data.stats || {});
        renderRequests(data.requests || []);
    } catch (error) {
        console.error("Admin request load error:", error);
        if (adminMessage) adminMessage.textContent = "Admin requests could not be loaded.";
    }
}

async function updateAdminRequest(card) {
    const requestId = card.dataset.requestId;
    const status = card.querySelector(".admin-status-select")?.value;
    const adminNote = card.querySelector(".admin-note-input")?.value || "";

    if (!requestId || !status) return;

    if (adminMessage) adminMessage.textContent = "Saving admin update...";

    try {
        const res = await fetch("/admin/requests/update", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                request_id: requestId,
                status,
                admin_note: adminNote,
            }),
        });

        const data = await res.json();
        if (adminMessage) adminMessage.textContent = data.message || "Request updated.";
        await loadAdminRequests();
    } catch (error) {
        console.error("Admin request update error:", error);
        if (adminMessage) adminMessage.textContent = "Admin update failed.";
    }
}

if (adminRequestList) {
    adminRequestList.addEventListener("click", (event) => {
        const button = event.target.closest(".admin-update-btn");
        if (!button) return;
        const card = button.closest(".admin-request-card");
        if (!card) return;
        updateAdminRequest(card);
    });
}

// ========================================================
// Tab Switching
// ========================================================
const adminSectionEmailOtp = document.getElementById("adminSectionEmailOtp");
const smtpSettingsForm = document.getElementById("smtpSettingsForm");
const smtpFromInput = document.getElementById("smtpFromInput");
const smtpPasswordInput = document.getElementById("smtpPasswordInput");
const smtpHostInput = document.getElementById("smtpHostInput");
const smtpPortInput = document.getElementById("smtpPortInput");
const smtpTestBtn = document.getElementById("smtpTestBtn");
const smtpSettingsMsg = document.getElementById("smtpSettingsMsg");

async function loadSmtpSettings() {
    try {
        const res = await fetch("/api/admin/smtp-settings");
        const data = await res.json();
        const cfg = data.settings || {};
        if (smtpFromInput && cfg.smtp_from) smtpFromInput.value = cfg.smtp_from;
        if (smtpHostInput && cfg.smtp_host) smtpHostInput.value = cfg.smtp_host;
        if (smtpPortInput && cfg.smtp_port) smtpPortInput.value = cfg.smtp_port;
        if (smtpSettingsMsg) {
            smtpSettingsMsg.textContent = cfg.configured
                ? `✓ Active SMTP Configured (${cfg.smtp_from})`
                : "SMTP not configured yet. Enter your Gmail & 16-digit App Password below.";
        }
    } catch (e) {
        console.error("Error loading SMTP settings:", e);
    }
}

document.querySelectorAll(".admin-tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".admin-tab-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const tab = btn.dataset.adminTab;
        if (tab === "requests") {
            if (adminSectionRequests) adminSectionRequests.hidden = false;
            if (adminSectionLostFound) adminSectionLostFound.hidden = true;
            if (adminSectionEmailOtp) adminSectionEmailOtp.hidden = true;
            loadAdminRequests();
        } else if (tab === "lost-found") {
            if (adminSectionRequests) adminSectionRequests.hidden = true;
            if (adminSectionLostFound) adminSectionLostFound.hidden = false;
            if (adminSectionEmailOtp) adminSectionEmailOtp.hidden = true;
            loadAdminLfReports();
        } else if (tab === "email-otp") {
            if (adminSectionRequests) adminSectionRequests.hidden = true;
            if (adminSectionLostFound) adminSectionLostFound.hidden = true;
            if (adminSectionEmailOtp) adminSectionEmailOtp.hidden = false;
            loadSmtpSettings();
        }
    });
});

// ========================================================
// Lost & Found Management
// ========================================================
function setLfStats(stats = {}) {
    if (lfStatTotal) lfStatTotal.textContent = stats.total ?? 0;
    if (lfStatLost) lfStatLost.textContent = stats.lost ?? 0;
    if (lfStatFound) lfStatFound.textContent = stats.found ?? 0;
    if (lfStatMatching) lfStatMatching.textContent = stats.matching ?? 0;
    if (lfStatVerified) lfStatVerified.textContent = stats.verified ?? 0;
    if (lfStatResolved) lfStatResolved.textContent = stats.resolved ?? 0;

    if (adminLfBadge) {
        const matchingCount = stats.matching ?? 0;
        adminLfBadge.textContent = matchingCount;
        adminLfBadge.hidden = matchingCount === 0;
    }
}

async function loadAdminLfReports() {
    if (lfAdminMessage) lfAdminMessage.textContent = "Fetching Lost & Found items from server...";
    try {
        const res = await fetch("/api/admin/lost-found");
        if (!res.ok) throw new Error("Failed to load reports");
        const data = await res.json();
        allLfReports = data.reports || [];
        lfSettings = data.settings || {};

        setLfStats(data.stats || {});

        if (lfDefaultLocation && !lfDefaultLocation.value && lfSettings.collection_desk) {
            lfDefaultLocation.value = lfSettings.collection_desk;
        }
        if (lfDefaultInstructions && !lfDefaultInstructions.value && lfSettings.default_instructions) {
            lfDefaultInstructions.value = lfSettings.default_instructions;
        }

        if (lfAdminMessage) {
            lfAdminMessage.textContent = `Showing ${allLfReports.length} total report(s). Potential matches are highlighted.`;
        }
        filterAndRenderLfReports();
    } catch (error) {
        console.error("LF Admin load error:", error);
        if (lfAdminMessage) lfAdminMessage.textContent = "Could not load Lost & Found items. Please check if server is active.";
    }
}

function filterAndRenderLfReports() {
    if (!adminLfReportList) return;

    const searchTerm = (lfSearchInput?.value || "").toLowerCase().trim();
    const typeFilter = lfFilterType?.value || "all";
    const statusFilter = lfFilterStatus?.value || "all";

    const filtered = allLfReports.filter((item) => {
        if (typeFilter !== "all" && item.type !== typeFilter) return false;
        if (statusFilter !== "all" && item.status !== statusFilter) return false;
        if (searchTerm) {
            const haystack = [
                item.title,
                item.category,
                item.location,
                item.student_name,
                item.student_email,
                item.description,
                item.identifying_details,
                item.report_id,
            ].join(" ").toLowerCase();
            if (!haystack.includes(searchTerm)) return false;
        }
        return true;
    });

    if (!filtered.length) {
        adminLfReportList.innerHTML = `<div class="admin-empty">No Lost &amp; Found reports match current filters.</div>`;
        return;
    }

    // Build map for quick matched report lookup
    const reportMap = new Map();
    allLfReports.forEach((r) => reportMap.set(r.report_id, r));

    adminLfReportList.innerHTML = filtered.map((item) => {
        const statusSlug = (item.status || "Reported").replace(/[\s\/]+/g, "-");
        const isMatching = item.status === "Matching";
        const hasMatchedReport = Boolean(item.matched_report_id);
        const matchedItem = hasMatchedReport ? reportMap.get(item.matched_report_id) : null;

        // Render Match Comparison Box if report is in Matching status or has matched report ID
        let matchBoxHtml = "";
        if (isMatching || hasMatchedReport) {
            const scoreLabel = item.match_score ? `${item.match_score}% Score` : "Match Alert";
            const matchReason = item.match_reason ? `<p class="admin-match-reason"><strong>Match Basis:</strong> ${esc(item.match_reason)}</p>` : "";
            const isMatchedItemInView = filtered.some((f) => f.report_id === item.matched_report_id);
            const isSecondaryPair = (item.type === "found" && matchedItem && matchedItem.type === "lost" && isMatchedItemInView && isMatching);

            if (isSecondaryPair) {
                matchBoxHtml = `
                    <div class="admin-match-box match-box-paired">
                        <div class="admin-match-header">
                            <h4>🔗 Paired with Lost Item Report (#${esc(matchedItem.report_id)})</h4>
                            <span class="admin-match-score">${esc(scoreLabel)}</span>
                        </div>
                        <div class="match-paired-content">
                            <p class="match-paired-desc">
                                Matches <strong>${esc(matchedItem.title)}</strong> reported lost by <strong>${esc(matchedItem.student_name)}</strong> (<code>${esc(matchedItem.student_email)}</code>).
                            </p>
                            <div class="match-paired-controls">
                                <span class="match-paired-tip">⚡ Full comparison &amp; approval actions are managed on <strong>Lost Report #${esc(matchedItem.report_id)}</strong>.</span>
                                <button type="button" class="btn-jump-paired" onclick="const el = document.querySelector('[data-report-id=\\'${esc(matchedItem.report_id)}\\']'); if(el){ el.scrollIntoView({behavior:'smooth', block:'center'}); el.classList.add('card-highlight-pulse'); setTimeout(()=>el.classList.remove('card-highlight-pulse'), 1800); }">
                                    🔍 Jump to Lost Report &rarr;
                                </button>
                            </div>
                        </div>
                    </div>
                `;
            } else {
                const matchedSnippet = matchedItem ? `
                    <div class="admin-match-comparison">
                        <div class="admin-match-col">
                            <div class="match-col-header">
                                <span class="match-type-tag ${item.type === 'found' ? 'tag-found' : 'tag-lost'}">${item.type === 'found' ? '📦 Reported Found' : '🔍 Reported Lost'}</span>
                                <span class="match-col-id">${esc(item.report_id)}</span>
                            </div>
                            <p class="match-item-title"><strong>${esc(item.title)}</strong></p>
                            <p>👤 <strong>Student:</strong> ${esc(item.student_name)} <span class="match-email">(${esc(item.student_email)})</span></p>
                            <p>📍 <strong>Location:</strong> ${esc(item.location)}</p>
                            <p>📅 <strong>Date:</strong> ${formatDateOnly(item.date_occurred)}</p>
                        </div>
                        <div class="admin-match-col">
                            <div class="match-col-header">
                                <span class="match-type-tag ${matchedItem.type === 'found' ? 'tag-found' : 'tag-lost'}">${matchedItem.type === 'found' ? '📦 Reported Found' : '🔍 Reported Lost'}</span>
                                <span class="match-col-id">${esc(matchedItem.report_id)}</span>
                            </div>
                            <p class="match-item-title"><strong>${esc(matchedItem.title)}</strong></p>
                            <p>👤 <strong>Student:</strong> ${esc(matchedItem.student_name)} <span class="match-email">(${esc(matchedItem.student_email)})</span></p>
                            <p>📍 <strong>Location:</strong> ${esc(matchedItem.location)}</p>
                            <p>📅 <strong>Date:</strong> ${formatDateOnly(matchedItem.date_occurred)}</p>
                        </div>
                    </div>
                ` : `<p class="admin-match-note">Matched with report ID: <code>${esc(item.matched_report_id)}</code></p>`;

                // Dynamic Action / Confirmation depending on status
                let actionAreaHtml = "";
                if (item.status === "Matching") {
                    actionAreaHtml = `
                        <div class="admin-match-actions">
                            <button type="button" class="admin-match-btn admin-match-approve" data-match-action="approve" data-report-id="${esc(item.report_id)}">
                                ✓ Approve Match &amp; Notify Students
                            </button>
                            <button type="button" class="admin-match-btn admin-match-reject" data-match-action="reject" data-report-id="${esc(item.report_id)}">
                                ✕ Reject Match
                            </button>
                        </div>
                    `;
                } else if (item.status === "Match Verified" || item.status === "Ready for Collection") {
                    actionAreaHtml = `
                        <div class="admin-match-confirmed">
                            <span class="confirmed-icon">✓</span>
                            <div class="confirmed-text">
                                <strong>Match Verified by College Administration</strong>
                                <p>Students have been notified to collect item from <em>${esc(item.collection_location || locationDefault)}</em>.</p>
                            </div>
                        </div>
                    `;
                } else if (item.status === "Collected/Resolved") {
                    actionAreaHtml = `
                        <div class="admin-match-resolved">
                            <span class="resolved-icon">🎉</span>
                            <div class="resolved-text">
                                <strong>Belonging Returned &amp; Case Resolved</strong>
                                <p>Handover successfully completed at ${esc(item.collection_location || locationDefault)}.</p>
                            </div>
                        </div>
                    `;
                }

                const headerTitle = item.status === "Matching" 
                    ? "⚡ Potential Match Identified (Review &amp; Approve)" 
                    : (item.status === "Collected/Resolved" ? "🎉 Verified Match Handover Completed" : "✓ Verified Belonging Match");

                matchBoxHtml = `
                    <div class="admin-match-box ${item.status === 'Matching' ? 'match-box-pending' : 'match-box-verified'}">
                        <div class="admin-match-header">
                            <h4>${headerTitle}</h4>
                            <span class="admin-match-score">${esc(scoreLabel)}</span>
                        </div>
                        ${matchedSnippet}
                        ${matchReason}
                        ${actionAreaHtml}
                    </div>
                `;
            }
        }

        // Image thumbnail
        const imageHtml = item.image_url ? `
            <div class="admin-lf-image-wrap">
                <a href="${esc(item.image_url)}" target="_blank" rel="noopener noreferrer" title="Click to view full photo">
                    <img src="${esc(item.image_url)}" alt="${esc(item.title)}" class="admin-lf-thumbnail" />
                </a>
            </div>
        ` : "";

        // Identifying details
        const identifyingHtml = item.identifying_details ? `
            <p><span class="grid-label">Identifying Marks:</span> <strong>${esc(item.identifying_details)}</strong></p>
        ` : "";

        const locationDefault = item.collection_location || lfSettings.collection_desk || "CSE Department Office";
        const instructionsDefault = item.collection_instructions || lfSettings.default_instructions || "Collect it from CSE Department Office. Bring student ID card and verify ownership.";

        return `
            <article class="admin-lf-card type-${esc(item.type)}" data-report-id="${esc(item.report_id)}">
                <div class="admin-lf-head">
                    <div>
                        <h3>${esc(item.title)}</h3>
                        <p class="admin-lf-subhead">
                            <span class="admin-lf-id"><strong>ID:</strong> ${esc(item.report_id)}</span>
                            <span class="admin-lf-dot">&bull;</span>
                            <span class="admin-lf-time"><strong>Submitted:</strong> ${formatDateTime(item.created_at)}</span>
                        </p>
                    </div>
                    <div class="admin-lf-badges">
                        <span class="lf-type-pill lf-type-${esc(item.type)}">${item.type === 'found' ? '📦 FOUND' : '🔍 LOST'}</span>
                        <span class="lf-status-pill status-${esc(statusSlug)}">${esc(item.status)}</span>
                    </div>
                </div>

                <div class="admin-lf-grid">
                    <p><span class="grid-label">Student:</span> <strong>${esc(item.student_name || "Unknown")}</strong></p>
                    <p><span class="grid-label">Email:</span> <span class="grid-email">${esc(item.student_email || "-")}</span></p>
                    <p><span class="grid-label">Category:</span> <strong>${esc(item.category)}</strong></p>
                    <p><span class="grid-label">Location:</span> <strong>${esc(item.location)}</strong></p>
                    <p><span class="grid-label">Date ${item.type === "lost" ? "Lost" : "Found"}:</span> <strong>${formatDateOnly(item.date_occurred)}</strong></p>
                    ${identifyingHtml}
                </div>

                <div class="admin-lf-desc">
                    <strong>Description</strong>
                    <p>${esc(item.description)}</p>
                </div>

                ${imageHtml}

                ${matchBoxHtml}

                <div class="admin-lf-actions">
                    <div class="admin-lf-actions-row">
                        <label class="action-field-status">
                            <span>Update Status</span>
                            <select class="admin-lf-status-select">
                                <option value="Reported" ${item.status === "Reported" ? "selected" : ""}>Reported</option>
                                <option value="Matching" ${item.status === "Matching" ? "selected" : ""}>Matching (Potential)</option>
                                <option value="Match Verified" ${item.status === "Match Verified" ? "selected" : ""}>Match Verified</option>
                                <option value="Ready for Collection" ${item.status === "Ready for Collection" ? "selected" : ""}>Ready for Collection</option>
                                <option value="Collected/Resolved" ${item.status === "Collected/Resolved" ? "selected" : ""}>Collected / Resolved</option>
                                <option value="Rejected/Invalid" ${item.status === "Rejected/Invalid" ? "selected" : ""}>Rejected / Invalid</option>
                            </select>
                        </label>

                        <label class="action-field-location">
                            <span>Collection Desk</span>
                            <input type="text" class="admin-lf-location-input" value="${esc(locationDefault)}" placeholder="e.g. CSE Department Office" />
                        </label>

                        <div class="action-field-btn">
                            <button type="button" class="admin-update-btn admin-lf-update-btn">Save Status</button>
                        </div>
                    </div>

                    <div class="admin-lf-actions-row">
                        <label class="action-field-instructions">
                            <span>Instructions for Student</span>
                            <input type="text" class="admin-lf-instructions-input" value="${esc(instructionsDefault)}" placeholder="e.g. Collect it from CSE Department Office. Bring student ID card..." />
                        </label>
                    </div>
                </div>
            </article>
        `;
    }).join("");
}

// Handle Approve / Reject match clicks
if (adminLfReportList) {
    adminLfReportList.addEventListener("click", async (event) => {
        const matchBtn = event.target.closest("[data-match-action]");
        if (matchBtn) {
            const card = matchBtn.closest(".admin-lf-card");
            const reportId = matchBtn.dataset.reportId;
            const action = matchBtn.dataset.matchAction;
            const isApprove = action === "approve";
            const location = card?.querySelector(".admin-lf-location-input")?.value || lfSettings.collection_desk || "CSE Department Office";
            const instructions = card?.querySelector(".admin-lf-instructions-input")?.value || lfSettings.default_instructions || "Collect it from CSE Department Office. Bring student ID card and verify ownership.";

            matchBtn.disabled = true;
            matchBtn.textContent = isApprove ? "Approving..." : "Rejecting...";

            try {
                const res = await fetch("/api/admin/lost-found/verify-match", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        report_id: reportId,
                        action: isApprove ? "approve" : "reject",
                        collection_location: location,
                        collection_instructions: instructions,
                    }),
                });
                const data = await res.json();
                if (lfAdminMessage) {
                    lfAdminMessage.textContent = data.message || (isApprove ? "Match verified and student notified!" : "Match rejected.");
                }
                await loadAdminLfReports();
            } catch (err) {
                console.error("Match verification error:", err);
                if (lfAdminMessage) lfAdminMessage.textContent = "Error processing match action.";
            }
            return;
        }



        const updateBtn = event.target.closest(".admin-lf-update-btn");
        if (updateBtn) {
            const card = updateBtn.closest(".admin-lf-card");
            if (!card) return;
            const reportId = card.dataset.reportId;
            const status = card.querySelector(".admin-lf-status-select")?.value;
            const location = card.querySelector(".admin-lf-location-input")?.value || "";
            const instructions = card.querySelector(".admin-lf-instructions-input")?.value || "";

            updateBtn.disabled = true;
            updateBtn.textContent = "Saving...";

            try {
                const res = await fetch("/api/admin/lost-found/update-status", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        report_id: reportId,
                        status,
                        collection_location: location,
                        collection_instructions: instructions,
                    }),
                });
                const data = await res.json();
                if (lfAdminMessage) lfAdminMessage.textContent = data.message || "Report status saved.";
                await loadAdminLfReports();
            } catch (err) {
                console.error("Status update error:", err);
                if (lfAdminMessage) lfAdminMessage.textContent = "Error updating report status.";
                updateBtn.disabled = false;
                updateBtn.textContent = "Save Status";
            }
        }
    });
}

// Settings Form Submit
if (lfSettingsForm) {
    lfSettingsForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (lfSettingsMsg) lfSettingsMsg.textContent = "Saving settings...";
        try {
            const res = await fetch("/api/admin/lost-found/settings", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    collection_desk: lfDefaultLocation?.value?.trim() || "",
                    default_instructions: lfDefaultInstructions?.value?.trim() || "",
                }),
            });
            const data = await res.json();
            if (lfSettingsMsg) {
                lfSettingsMsg.textContent = data.message || "Settings updated successfully!";
                setTimeout(() => { if (lfSettingsMsg) lfSettingsMsg.textContent = ""; }, 4000);
            }
            lfSettings = data.settings || {};
        } catch (err) {
            console.error("Settings save error:", err);
            if (lfSettingsMsg) lfSettingsMsg.textContent = "Could not save collection settings.";
        }
    });
}

// Search and filter listeners
if (lfSearchInput) lfSearchInput.addEventListener("input", filterAndRenderLfReports);
if (lfFilterType) lfFilterType.addEventListener("change", filterAndRenderLfReports);
if (lfFilterStatus) lfFilterStatus.addEventListener("change", filterAndRenderLfReports);
if (lfRefreshBtn) lfRefreshBtn.addEventListener("click", loadAdminLfReports);

if (smtpSettingsForm) {
    smtpSettingsForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (smtpSettingsMsg) smtpSettingsMsg.textContent = "Saving Email OTP settings...";
        try {
            const res = await fetch("/api/admin/smtp-settings", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    smtp_from: smtpFromInput?.value?.trim() || "",
                    smtp_password: smtpPasswordInput?.value?.trim() || "",
                    smtp_host: smtpHostInput?.value?.trim() || "smtp.gmail.com",
                    smtp_port: smtpPortInput?.value || 587,
                }),
            });
            const data = await res.json();
            if (smtpSettingsMsg) {
                smtpSettingsMsg.textContent = data.message || "SMTP settings saved!";
            }
        } catch (err) {
            if (smtpSettingsMsg) smtpSettingsMsg.textContent = "Could not save SMTP settings.";
        }
    });
}

if (smtpTestBtn) {
    smtpTestBtn.addEventListener("click", async () => {
        const targetEmail = smtpFromInput?.value?.trim() || "";
        if (!targetEmail) {
            if (smtpSettingsMsg) smtpSettingsMsg.textContent = "Please save your Sender Gmail & App Password first.";
            return;
        }
        smtpTestBtn.disabled = true;
        smtpTestBtn.textContent = "Sending Test Email...";
        if (smtpSettingsMsg) smtpSettingsMsg.textContent = `Sending test OTP email to ${targetEmail}...`;
        try {
            const res = await fetch("/api/admin/test-smtp", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ test_email: targetEmail }),
            });
            const data = await res.json();
            if (smtpSettingsMsg) smtpSettingsMsg.textContent = data.message || "Test email completed.";
        } catch (err) {
            if (smtpSettingsMsg) smtpSettingsMsg.textContent = "Could not send test email.";
        } finally {
            smtpTestBtn.disabled = false;
            smtpTestBtn.textContent = "Send Test OTP Email";
        }
    });
}

// Initial Load
loadAdminRequests();
loadAdminLfReports();


