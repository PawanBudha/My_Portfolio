/* ==========================================================================
   No-Code Admin Studio Controller
   ========================================================================== */

let state = {
    portfolio: window.__INITIAL_ADMIN_DATA__ || {},
    messages: window.__INITIAL_MESSAGES__ || [],
    expFilter: "all",
};

const TAB_TITLES = {
    overview: "Overview",
    profile: "Profile & Hero",
    about: "About & Interests",
    skills: "Skills & Toolkits",
    projects: "Projects",
    experiences: "Experience & Awards",
    messages: "Contact Inbox",
    settings: "Account Settings",
};

// ----- API Helper -----
async function api(url, options = {}) {
    const res = await fetch(url, {
        headers: { "Content-Type": "application/json", ...(options.headers || {}) },
        ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.ok === false) {
        throw new Error(data.error || "Request failed");
    }
    return data;
}

async function refreshAll() {
    const res = await api("/api/admin/portfolio");
    state.portfolio = res.data;
    state.messages = res.data.messages || [];
    renderAll();
}

// ----- Tab Navigation -----
function switchTab(tabName) {
    document.querySelectorAll(".admin-nav-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.tab === tabName);
    });
    document.querySelectorAll(".admin-panel").forEach((p) => {
        p.classList.toggle("active", p.id === `tab-${tabName}`);
    });
    const heading = document.getElementById("tabHeading");
    if (heading) heading.textContent = TAB_TITLES[tabName] || "Admin Studio";
    document.getElementById("adminSidebar")?.classList.remove("open");
}

document.querySelectorAll(".admin-nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

document.querySelectorAll("[data-switch-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.switchTab));
});

document.getElementById("adminMobileMenu")?.addEventListener("click", () => {
    document.getElementById("adminSidebar")?.classList.toggle("open");
});

// ----- Renderers -----
function esc(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function renderAll() {
    const { skills = [], projects = [], experiences = [], about_details = [], interests = [] } = state.portfolio;
    const unread = state.messages.filter((m) => !m.is_read).length;

    document.getElementById("navSkillCount").textContent = skills.length;
    document.getElementById("navProjectCount").textContent = projects.length;
    document.getElementById("navExpCount").textContent = experiences.length;
    document.getElementById("navMsgCount").textContent = unread;

    renderOverview(skills, projects, experiences, unread);
    populateProfileForm();
    renderAboutDetails(about_details);
    renderInterests(interests);
    renderSkills(skills);
    renderProjects(projects);
    renderExperiences(experiences);
    renderMessages(state.messages);
}

function renderOverview(skills, projects, experiences, unread) {
    const statsEl = document.getElementById("overviewStats");
    statsEl.innerHTML = `
        <div class="admin-stat-box"><span>SKILL GROUPS</span><strong>${skills.length}</strong></div>
        <div class="admin-stat-box"><span>PROJECTS</span><strong>${projects.length}</strong></div>
        <div class="admin-stat-box"><span>EXPERIENCE & AWARDS</span><strong>${experiences.length}</strong></div>
        <div class="admin-stat-box"><span>UNREAD MESSAGES</span><strong>${unread}</strong></div>
    `;

    const recentEl = document.getElementById("overviewMessages");
    const recent = state.messages.slice(0, 3);
    if (!recent.length) {
        recentEl.innerHTML = `<p style="color: var(--text-muted); font-size: 14px;">No messages yet. Visitor messages from Contact page will appear here.</p>`;
        return;
    }
    recentEl.innerHTML = recent
        .map(
            (m) => `
        <div class="admin-item-card ${m.is_read ? "" : "is-unread"}" style="margin-bottom: 10px;">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge ${m.is_read ? "muted" : ""}">${m.is_read ? "READ" : "NEW"}</span>
                    <span class="mini-badge muted">${esc(m.created_at)}</span>
                </div>
                <h3>${esc(m.subject)}</h3>
                <p><strong>${esc(m.name)}</strong> (${esc(m.email)}) — ${esc(m.message.slice(0, 110))}${m.message.length > 110 ? "..." : ""}</p>
            </div>
        </div>`
        )
        .join("");
}

function populateProfileForm() {
    const p = state.portfolio.profile || {};
    const form = document.getElementById("profileForm");
    if (!form) return;
    const set = (name, val) => {
        if (form.elements[name]) form.elements[name].value = val ?? "";
    };
    set("brand_name", p.brand_name);
    set("full_name", p.full_name);
    set("eyebrow", p.eyebrow);
    set("role_title", p.role_title);
    set("location", p.location);
    set("status_badge", p.status_badge);
    set("hero_description", p.hero_description);
    set("hero_tags", (p.hero_tags || []).join(", "));
    set("profile_image", p.profile_image);
    set("cv_file", p.cv_file);
    set("email", p.email);
    set("github_url", p.github_url);
    set("linkedin_url", p.linkedin_url);
    set("open_to_opportunities", p.open_to_opportunities ? "1" : "0");
    set("availability_title", p.availability_title);
    set("availability_subtitle", p.availability_subtitle);
    set("about_heading", p.about_heading);
    set("about_paragraphs", (p.about_paragraphs || []).join("\n"));
    set("career_goal_title", p.career_goal_title);
    set("career_goal_text", p.career_goal_text);
}

function renderAboutDetails(items) {
    const el = document.getElementById("aboutDetailsList");
    if (!items.length) {
        el.innerHTML = `<p style="color: var(--text-muted);">No detail cards yet.</p>`;
        return;
    }
    el.innerHTML = items
        .map(
            (d) => `
        <div class="admin-item-card ${d.is_visible ? "" : "is-hidden"}">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge">${esc(d.label)}</span>
                    <span class="mini-badge muted">Order #${d.sort_order}</span>
                    ${!d.is_visible ? `<span class="mini-badge muted">Hidden</span>` : ""}
                </div>
                <h3>${esc(d.title)}</h3>
                <p>${esc(d.subtitle)}</p>
            </div>
            <div class="admin-item-actions">
                <button type="button" class="icon-btn" onclick="openAboutDetailModal(${d.id})">Edit</button>
                <button type="button" class="icon-btn danger" onclick="deleteItem('/api/admin/about-details/${d.id}')">Delete</button>
            </div>
        </div>`
        )
        .join("");
}

function renderInterests(items) {
    const el = document.getElementById("interestsList");
    if (!items.length) {
        el.innerHTML = `<p style="color: var(--text-muted);">No interests added yet.</p>`;
        return;
    }
    el.innerHTML = items
        .map(
            (it) => `
        <div class="admin-item-card ${it.is_visible ? "" : "is-hidden"}">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge">${esc(it.icon)} INTEREST</span>
                    <span class="mini-badge muted">Order #${it.sort_order}</span>
                </div>
                <h3>${esc(it.title)}</h3>
                <p>${esc(it.description)}</p>
            </div>
            <div class="admin-item-actions">
                <button type="button" class="icon-btn" onclick="openInterestModal(${it.id})">Edit</button>
                <button type="button" class="icon-btn danger" onclick="deleteItem('/api/admin/interests/${it.id}')">Delete</button>
            </div>
        </div>`
        )
        .join("");
}

function renderSkills(items) {
    const el = document.getElementById("skillsAdminList");
    if (!items.length) {
        el.innerHTML = `<p style="color: var(--text-muted);">No skills yet. Click "+ Add Skill" to create one.</p>`;
        return;
    }
    el.innerHTML = items
        .map(
            (s) => `
        <div class="admin-item-card ${s.is_visible ? "" : "is-hidden"}">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge">${esc(s.icon)} ${esc(s.category)}</span>
                    <span class="mini-badge green">${s.proficiency}%</span>
                    ${s.featured_on_home ? `<span class="mini-badge">Home</span>` : ""}
                    ${!s.is_visible ? `<span class="mini-badge muted">Hidden</span>` : ""}
                </div>
                <h3>${esc(s.title)}</h3>
                <p>${esc(s.description)}</p>
                <div class="admin-item-tags">
                    ${(s.tags || []).map((t) => `<span>${esc(t)}</span>`).join("")}
                </div>
            </div>
            <div class="admin-item-actions">
                <button type="button" class="icon-btn" onclick="openSkillModal(${s.id})">Edit</button>
                <button type="button" class="icon-btn danger" onclick="deleteItem('/api/admin/skills/${s.id}')">Delete</button>
            </div>
        </div>`
        )
        .join("");
}

function renderProjects(items) {
    const el = document.getElementById("projectsAdminList");
    if (!items.length) {
        el.innerHTML = `<p style="color: var(--text-muted);">No projects yet. Click "+ Add Project" to add your first one.</p>`;
        return;
    }
    el.innerHTML = items
        .map(
            (p) => `
        <div class="admin-item-card ${p.is_visible ? "" : "is-hidden"}">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge">${esc(p.category)}</span>
                    <span class="mini-badge green">${esc(p.status_label)}</span>
                    ${p.featured_on_home ? `<span class="mini-badge">Featured on Home</span>` : ""}
                    ${!p.is_visible ? `<span class="mini-badge muted">Hidden</span>` : ""}
                </div>
                <h3>${esc(p.title)}</h3>
                <p>${esc(p.overview)}</p>
                <div class="admin-item-tags">
                    ${(p.tech_tags || []).map((t) => `<span>${esc(t)}</span>`).join("")}
                </div>
            </div>
            <div class="admin-item-actions">
                <button type="button" class="icon-btn" onclick="openProjectModal(${p.id})">Edit</button>
                <button type="button" class="icon-btn danger" onclick="deleteItem('/api/admin/projects/${p.id}')">Delete</button>
            </div>
        </div>`
        )
        .join("");
}

function renderExperiences(items) {
    const el = document.getElementById("experiencesAdminList");
    const filtered = state.expFilter === "all" ? items : items.filter((e) => e.section_type === state.expFilter);
    if (!filtered.length) {
        el.innerHTML = `<p style="color: var(--text-muted);">No items in this category.</p>`;
        return;
    }
    el.innerHTML = filtered
        .map(
            (e) => `
        <div class="admin-item-card ${e.is_visible ? "" : "is-hidden"}">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge">${esc(e.icon)} ${esc(e.section_type.toUpperCase())}</span>
                    <span class="mini-badge muted">${esc(e.badge_label)}</span>
                    ${e.featured_on_home ? `<span class="mini-badge green">Home Highlight</span>` : ""}
                    ${!e.is_visible ? `<span class="mini-badge muted">Hidden</span>` : ""}
                </div>
                <h3>${esc(e.title)}</h3>
                <p><strong>${esc(e.organization)}${e.period ? " · " + esc(e.period) : ""}</strong></p>
                <p>${esc(e.description)}</p>
            </div>
            <div class="admin-item-actions">
                <button type="button" class="icon-btn" onclick="openExpModal(${e.id})">Edit</button>
                <button type="button" class="icon-btn danger" onclick="deleteItem('/api/admin/experiences/${e.id}')">Delete</button>
            </div>
        </div>`
        )
        .join("");
}

function renderMessages(msgs) {
    const el = document.getElementById("messagesAdminList");
    if (!msgs.length) {
        el.innerHTML = `<p style="color: var(--text-muted);">Your inbox is empty.</p>`;
        return;
    }
    el.innerHTML = msgs
        .map(
            (m) => `
        <div class="admin-item-card ${m.is_read ? "" : "is-unread"}">
            <div class="admin-item-main">
                <div class="admin-item-badges">
                    <span class="mini-badge ${m.is_read ? "muted" : ""}">${m.is_read ? "READ" : "UNREAD"}</span>
                    <span class="mini-badge muted">${esc(m.created_at)}</span>
                </div>
                <h3>${esc(m.subject)}</h3>
                <p><strong>${esc(m.name)}</strong> · <a href="mailto:${esc(m.email)}" style="color:var(--accent)">${esc(m.email)}</a></p>
                <p style="margin-top:8px; white-space: pre-wrap;">${esc(m.message)}</p>
            </div>
            <div class="admin-item-actions">
                <button type="button" class="icon-btn" onclick="toggleMessageRead(${m.id}, ${m.is_read ? 0 : 1})">
                    ${m.is_read ? "Mark Unread" : "Mark Read"}
                </button>
                <button type="button" class="icon-btn danger" onclick="deleteItem('/api/admin/messages/${m.id}')">Delete</button>
            </div>
        </div>`
        )
        .join("");
}

// ----- Profile & Upload Handlers -----
document.getElementById("profileForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    const payload = {
        brand_name: form.brand_name.value,
        full_name: form.full_name.value,
        eyebrow: form.eyebrow.value,
        role_title: form.role_title.value,
        location: form.location.value,
        status_badge: form.status_badge.value,
        hero_description: form.hero_description.value,
        hero_tags: form.hero_tags.value,
        profile_image: form.profile_image.value,
        cv_file: form.cv_file.value,
        email: form.email.value,
        github_url: form.github_url.value,
        linkedin_url: form.linkedin_url.value,
        open_to_opportunities: form.open_to_opportunities.value === "1",
        availability_title: form.availability_title.value,
        availability_subtitle: form.availability_subtitle.value,
        about_heading: form.about_heading.value,
        about_paragraphs: form.about_paragraphs.value,
        career_goal_title: form.career_goal_title.value,
        career_goal_text: form.career_goal_text.value,
    };
    try {
        await api("/api/admin/profile", { method: "PUT", body: JSON.stringify(payload) });
        showToast("Profile updated successfully!");
        await refreshAll();
    } catch (err) {
        showToast(err.message);
    }
});

async function uploadFile(fileInput, kind, targetInputId) {
    const file = fileInput.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    fd.append("kind", kind);
    try {
        const res = await fetch("/api/admin/upload", { method: "POST", body: fd });
        const data = await res.json();
        if (!res.ok || !data.ok) throw new Error(data.error || "Upload failed");
        if (targetInputId) document.getElementById(targetInputId).value = data.path;
        showToast("File uploaded! Click Save to apply.");
        return data.path;
    } catch (err) {
        showToast(err.message);
    }
}

document.getElementById("profileImageFile")?.addEventListener("change", (e) => uploadFile(e.target, "profile", "profileImageInput"));
document.getElementById("cvUploadFile")?.addEventListener("change", (e) => uploadFile(e.target, "cv", "cvFileInput"));

// ----- Password Change -----
document.getElementById("passwordForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    try {
        const res = await api("/api/admin/password", {
            method: "POST",
            body: JSON.stringify({
                username: form.username.value,
                current_password: form.current_password.value,
                new_password: form.new_password.value,
            }),
        });
        showToast(res.message || "Credentials updated!");
        form.current_password.value = "";
        form.new_password.value = "";
    } catch (err) {
        showToast(err.message);
    }
});

// ----- Delete & Message Toggles -----
window.deleteItem = async function (url) {
    if (!confirm("Are you sure you want to delete this item?")) return;
    try {
        await api(url, { method: "DELETE" });
        showToast("Deleted successfully");
        await refreshAll();
    } catch (err) {
        showToast(err.message);
    }
};

window.toggleMessageRead = async function (id, nextState) {
    try {
        await api(`/api/admin/messages/${id}`, {
            method: "PATCH",
            body: JSON.stringify({ is_read: Boolean(nextState) }),
        });
        await refreshAll();
    } catch (err) {
        showToast(err.message);
    }
};

// ----- Modal & Interactive Chip Editor Helpers -----
const modal = document.getElementById("adminModal");
const modalTitle = document.getElementById("modalTitle");
const modalForm = document.getElementById("modalForm");
let currentModalSubmit = null;

function openModal(title, html, onSubmit) {
    modalTitle.textContent = title;
    modalForm.innerHTML = html;
    currentModalSubmit = onSubmit;
    modal.hidden = false;
    document.body.style.overflow = "hidden";
}

function closeModal() {
    modal.hidden = true;
    modalForm.innerHTML = "";
    currentModalSubmit = null;
    document.body.style.overflow = "";
}

document.getElementById("modalCloseBtn")?.addEventListener("click", closeModal);
modal?.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
});
modalForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (currentModalSubmit) await currentModalSubmit(modalForm);
});

function initChipEditor(containerId, initialTags) {
    const container = document.getElementById(containerId);
    let tags = [...(initialTags || [])];

    const render = () => {
        container.innerHTML = `
            ${tags
                .map(
                    (t, idx) =>
                        `<span class="chip-item">${esc(t)} <button type="button" data-rm="${idx}" aria-label="Remove">×</button></span>`
                )
                .join("")}
            <input type="text" class="chip-input" placeholder="Type & press Enter...">
        `;
        container.querySelectorAll("[data-rm]").forEach((btn) => {
            btn.addEventListener("click", () => {
                tags.splice(Number(btn.dataset.rm), 1);
                render();
            });
        });
        const input = container.querySelector(".chip-input");
        input.addEventListener("keydown", (e) => {
            if (e.key === "Enter" || e.key === ",") {
                e.preventDefault();
                const val = input.value.replace(/,/g, "").trim();
                if (val && !tags.includes(val)) tags.push(val);
                render();
                container.querySelector(".chip-input")?.focus();
            }
        });
        input.addEventListener("blur", () => {
            const val = input.value.replace(/,/g, "").trim();
            if (val && !tags.includes(val)) {
                tags.push(val);
                render();
            }
        });
    };

    render();
    return () => tags;
}

function bindEmojiPicker(inputName) {
    modalForm.querySelectorAll(".emoji-pick").forEach((btn) => {
        btn.addEventListener("click", () => {
            modalForm.elements[inputName].value = btn.textContent;
        });
    });
}

// ----- Skill Modal -----
window.openSkillModal = function (id = null) {
    const item = id ? state.portfolio.skills.find((s) => s.id === id) : null;
    const html = `
        <div class="admin-form-grid">
            <div class="modern-form-group">
                <label>SKILL GROUP TITLE</label>
                <input type="text" name="title" value="${esc(item?.title || "")}" placeholder="e.g. Deep Learning" required>
            </div>
            <div class="modern-form-group">
                <label>CATEGORY</label>
                <input type="text" name="category" value="${esc(item?.category || "Data Science")}" placeholder="e.g. Programming, Machine Learning">
            </div>
            <div class="modern-form-group">
                <label>ICON / EMOJI</label>
                <input type="text" name="icon" value="${esc(item?.icon || "⚡")}">
                <div class="emoji-picker-row">
                    ${["⌘", "📊", "◈", "🌐", "🛠️", "✳", "🧠", "⚡", "🐍", "🗄️"].map((e) => `<button type="button" class="emoji-pick">${e}</button>`).join("")}
                </div>
            </div>
            <div class="modern-form-group">
                <label>PROFICIENCY (${item?.proficiency || 80}%)</label>
                <input type="range" name="proficiency" min="20" max="100" value="${item?.proficiency || 80}" oninput="this.previousElementSibling.textContent='PROFICIENCY ('+this.value+'%)'">
                <label style="margin-top:8px;">SORT ORDER</label>
                <input type="number" name="sort_order" value="${item?.sort_order ?? state.portfolio.skills.length + 1}">
            </div>
        </div>
        <div class="modern-form-group">
            <label>DESCRIPTION</label>
            <textarea name="description" rows="3">${esc(item?.description || "")}</textarea>
        </div>
        <div class="modern-form-group">
            <label>SKILL TAGS (Type a tag & press Enter or Comma)</label>
            <div class="chip-editor" id="skillChipEditor"></div>
        </div>
        <div class="checkbox-row">
            <label class="checkbox-label"><input type="checkbox" name="featured_on_home" ${(item ? item.featured_on_home : true) ? "checked" : ""}> Feature on Home page</label>
            <label class="checkbox-label"><input type="checkbox" name="is_visible" ${(item ? item.is_visible : true) ? "checked" : ""}> Visible on site</label>
        </div>
        <div class="modal-footer-actions">
            <button type="button" class="btn btn-ghost" onclick="document.getElementById('modalCloseBtn').click()">Cancel</button>
            <button type="submit" class="btn btn-primary">${item ? "Update Skill" : "Create Skill"}</button>
        </div>
    `;
    openModal(item ? "Edit Skill" : "Add New Skill", html, async (form) => {
        const payload = {
            title: form.title.value,
            category: form.category.value,
            icon: form.icon.value,
            proficiency: Number(form.proficiency.value),
            sort_order: Number(form.sort_order.value),
            description: form.description.value,
            tags: getTags(),
            featured_on_home: form.featured_on_home.checked,
            is_visible: form.is_visible.checked,
        };
        try {
            await api(item ? `/api/admin/skills/${item.id}` : "/api/admin/skills", {
                method: item ? "PUT" : "POST",
                body: JSON.stringify(payload),
            });
            closeModal();
            showToast(item ? "Skill updated!" : "New skill added!");
            await refreshAll();
        } catch (err) {
            showToast(err.message);
        }
    });
    const getTags = initChipEditor("skillChipEditor", item?.tags || []);
    bindEmojiPicker("icon");
};

// ----- Project Modal -----
window.openProjectModal = function (id = null) {
    const item = id ? state.portfolio.projects.find((p) => p.id === id) : null;
    let shots = [...(item?.screenshots || [])];

    const html = `
        <div class="admin-form-grid">
            <div class="modern-form-group">
                <label>PROJECT TITLE</label>
                <input type="text" name="title" value="${esc(item?.title || "")}" required>
            </div>
            <div class="modern-form-group">
                <label>CATEGORY LABEL</label>
                <input type="text" name="category" value="${esc(item?.category || "MACHINE LEARNING")}">
            </div>
            <div class="modern-form-group">
                <label>STATUS</label>
                <select name="status">
                    <option value="completed" ${item?.status === "completed" ? "selected" : ""}>Completed</option>
                    <option value="progress" ${item?.status === "progress" ? "selected" : ""}>In Progress</option>
                    <option value="planned" ${item?.status === "planned" ? "selected" : ""}>Planned</option>
                </select>
            </div>
            <div class="modern-form-group">
                <label>STATUS BADGE TEXT</label>
                <input type="text" name="status_label" value="${esc(item?.status_label || "Completed")}">
            </div>
        </div>
        <div class="modern-form-group">
            <label>OVERVIEW</label>
            <textarea name="overview" rows="2" required>${esc(item?.overview || "")}</textarea>
        </div>
        <div class="admin-form-grid">
            <div class="modern-form-group">
                <label>PROBLEM STATEMENT</label>
                <textarea name="problem_statement" rows="2">${esc(item?.problem_statement || "")}</textarea>
            </div>
            <div class="modern-form-group">
                <label>APPROACH</label>
                <textarea name="approach" rows="2">${esc(item?.approach || "")}</textarea>
            </div>
        </div>
        <div class="modern-form-group">
            <label>KEY FEATURES (one feature per line)</label>
            <textarea name="features" rows="4">${esc((item?.features || []).join("\n"))}</textarea>
        </div>
        <div class="modern-form-group">
            <label>MY CONTRIBUTION</label>
            <textarea name="contribution" rows="2">${esc(item?.contribution || "")}</textarea>
        </div>
        <div class="admin-form-grid">
            <div class="modern-form-group">
                <label>RESULT METRIC (e.g. 0.97644 or 94%)</label>
                <input type="text" name="result_metric" value="${esc(item?.result_metric || "")}">
            </div>
            <div class="modern-form-group">
                <label>RESULT DESCRIPTION</label>
                <input type="text" name="result_label" value="${esc(item?.result_label || "")}">
            </div>
            <div class="modern-form-group">
                <label>GITHUB URL</label>
                <input type="url" name="github_url" value="${esc(item?.github_url || "")}">
            </div>
            <div class="modern-form-group">
                <label>LIVE DEMO URL</label>
                <input type="url" name="demo_url" value="${esc(item?.demo_url || "")}">
            </div>
            <div class="modern-form-group">
                <label>FOOTER NOTE</label>
                <input type="text" name="footer_note" value="${esc(item?.footer_note || "")}">
            </div>
            <div class="modern-form-group">
                <label>SORT ORDER</label>
                <input type="number" name="sort_order" value="${item?.sort_order ?? state.portfolio.projects.length + 1}">
            </div>
        </div>
        <div class="modern-form-group">
            <label>TECHNOLOGIES USED (Type & press Enter)</label>
            <div class="chip-editor" id="projTechEditor"></div>
        </div>
        <div class="modern-form-group">
            <label>SCREENSHOTS</label>
            <div id="projShotsList"></div>
            <label class="btn btn-secondary btn-sm upload-btn" style="width: fit-content; margin-top: 6px;">
                + Upload Screenshot
                <input type="file" accept="image/*" hidden id="projShotUpload">
            </label>
        </div>
        <div class="checkbox-row">
            <label class="checkbox-label"><input type="checkbox" name="featured_on_home" ${(item ? item.featured_on_home : true) ? "checked" : ""}> Feature on Home page</label>
            <label class="checkbox-label"><input type="checkbox" name="is_visible" ${(item ? item.is_visible : true) ? "checked" : ""}> Visible on site</label>
        </div>
        <div class="modal-footer-actions">
            <button type="button" class="btn btn-ghost" onclick="document.getElementById('modalCloseBtn').click()">Cancel</button>
            <button type="submit" class="btn btn-primary">${item ? "Update Project" : "Create Project"}</button>
        </div>
    `;
    openModal(item ? "Edit Project" : "Add New Project", html, async (form) => {
        const payload = {
            title: form.title.value,
            category: form.category.value,
            status: form.status.value,
            status_label: form.status_label.value,
            overview: form.overview.value,
            problem_statement: form.problem_statement.value,
            approach: form.approach.value,
            features: form.features.value,
            contribution: form.contribution.value,
            result_metric: form.result_metric.value,
            result_label: form.result_label.value,
            github_url: form.github_url.value,
            demo_url: form.demo_url.value,
            footer_note: form.footer_note.value,
            sort_order: Number(form.sort_order.value),
            tech_tags: getTechTags(),
            screenshots: shots,
            featured_on_home: form.featured_on_home.checked,
            is_visible: form.is_visible.checked,
        };
        try {
            await api(item ? `/api/admin/projects/${item.id}` : "/api/admin/projects", {
                method: item ? "PUT" : "POST",
                body: JSON.stringify(payload),
            });
            closeModal();
            showToast(item ? "Project updated!" : "Project added!");
            await refreshAll();
        } catch (err) {
            showToast(err.message);
        }
    });

    const getTechTags = initChipEditor("projTechEditor", item?.tech_tags || []);
    const shotsListEl = document.getElementById("projShotsList");
    const renderShots = () => {
        shotsListEl.innerHTML = shots
            .map(
                (s, i) => `
            <div class="screenshot-editor-row">
                <input type="text" value="${esc(s.src)}" placeholder="Image path" data-shot-src="${i}">
                <input type="text" value="${esc(s.caption || "")}" placeholder="Caption" data-shot-cap="${i}">
                <label class="checkbox-label"><input type="checkbox" ${s.portrait ? "checked" : ""} data-shot-port="${i}"> Portrait</label>
                <button type="button" class="icon-btn danger" data-shot-rm="${i}">✕</button>
            </div>`
            )
            .join("");
        shotsListEl.querySelectorAll("[data-shot-src]").forEach((inp) =>
            inp.addEventListener("input", () => (shots[inp.dataset.shotSrc].src = inp.value))
        );
        shotsListEl.querySelectorAll("[data-shot-cap]").forEach((inp) =>
            inp.addEventListener("input", () => (shots[inp.dataset.shotCap].caption = inp.value))
        );
        shotsListEl.querySelectorAll("[data-shot-port]").forEach((inp) =>
            inp.addEventListener("change", () => (shots[inp.dataset.shotPort].portrait = inp.checked))
        );
        shotsListEl.querySelectorAll("[data-shot-rm]").forEach((btn) =>
            btn.addEventListener("click", () => {
                shots.splice(Number(btn.dataset.shotRm), 1);
                renderShots();
            })
        );
    };
    renderShots();

    document.getElementById("projShotUpload")?.addEventListener("change", async (e) => {
        const uploadedPath = await uploadFile(e.target, "screenshots", null);
        if (uploadedPath) {
            shots.push({ src: uploadedPath, caption: "Project screenshot", portrait: false });
            renderShots();
        }
    });
};

// ----- Experience Modal -----
window.openExpModal = function (id = null) {
    const item = id ? state.portfolio.experiences.find((e) => e.id === id) : null;
    const html = `
        <div class="admin-form-grid">
            <div class="modern-form-group">
                <label>SECTION TYPE</label>
                <select name="section_type">
                    <option value="leadership" ${item?.section_type === "leadership" ? "selected" : ""}>Leadership & Event Organizing</option>
                    <option value="workshop" ${item?.section_type === "workshop" ? "selected" : ""}>Workshops & Participation</option>
                    <option value="award" ${item?.section_type === "award" ? "selected" : ""}>Awards & Achievements</option>
                </select>
            </div>
            <div class="modern-form-group">
                <label>BADGE LABEL (e.g. INTERNSHIP, WORKSHOP, GOLD MEDAL)</label>
                <input type="text" name="badge_label" value="${esc(item?.badge_label || "LEADERSHIP ROLE")}" required>
            </div>
            <div class="modern-form-group">
                <label>TITLE</label>
                <input type="text" name="title" value="${esc(item?.title || "")}" required>
            </div>
            <div class="modern-form-group">
                <label>ORGANIZATION</label>
                <input type="text" name="organization" value="${esc(item?.organization || "")}">
            </div>
            <div class="modern-form-group">
                <label>PERIOD / YEAR</label>
                <input type="text" name="period" value="${esc(item?.period || "")}" placeholder="e.g. 2026 or 6 Months">
            </div>
            <div class="modern-form-group">
                <label>ICON / EMOJI</label>
                <input type="text" name="icon" value="${esc(item?.icon || "🚀")}">
                <div class="emoji-picker-row">
                    ${["🚀", "🏆", "🥇", "🏅", "🎓", "💼", "⚡", "💻", "🎯", "✨"].map((e) => `<button type="button" class="emoji-pick">${e}</button>`).join("")}
                </div>
            </div>
        </div>
        <div class="modern-form-group">
            <label>DESCRIPTION</label>
            <textarea name="description" rows="3" required>${esc(item?.description || "")}</textarea>
        </div>
        <div class="modern-form-group">
            <label>SORT ORDER</label>
            <input type="number" name="sort_order" value="${item?.sort_order ?? state.portfolio.experiences.length + 1}">
        </div>
        <div class="checkbox-row">
            <label class="checkbox-label"><input type="checkbox" name="featured_on_home" ${item?.featured_on_home ? "checked" : ""}> Highlight on Home page</label>
            <label class="checkbox-label"><input type="checkbox" name="is_visible" ${item?.is_visible ?? true ? "checked" : ""}> Visible on site</label>
        </div>
        <div class="modal-footer-actions">
            <button type="button" class="btn btn-ghost" onclick="document.getElementById('modalCloseBtn').click()">Cancel</button>
            <button type="submit" class="btn btn-primary">${item ? "Update Entry" : "Add Entry"}</button>
        </div>
    `;
    openModal(item ? "Edit Experience / Award" : "Add Experience / Award", html, async (form) => {
        const payload = {
            section_type: form.section_type.value,
            badge_label: form.badge_label.value,
            title: form.title.value,
            organization: form.organization.value,
            period: form.period.value,
            icon: form.icon.value,
            description: form.description.value,
            sort_order: Number(form.sort_order.value),
            featured_on_home: form.featured_on_home.checked,
            is_visible: form.is_visible.checked,
        };
        try {
            await api(item ? `/api/admin/experiences/${item.id}` : "/api/admin/experiences", {
                method: item ? "PUT" : "POST",
                body: JSON.stringify(payload),
            });
            closeModal();
            showToast(item ? "Updated successfully!" : "Added to Experience!");
            await refreshAll();
        } catch (err) {
            showToast(err.message);
        }
    });
    bindEmojiPicker("icon");
};

// ----- About Detail & Interest Modals -----
window.openAboutDetailModal = function (id = null) {
    const item = id ? state.portfolio.about_details.find((d) => d.id === id) : null;
    const html = `
        <div class="modern-form-group">
            <label>LABEL (e.g. EDUCATION, CERTIFICATION)</label>
            <input type="text" name="label" value="${esc(item?.label || "")}" required>
        </div>
        <div class="modern-form-group">
            <label>TITLE</label>
            <input type="text" name="title" value="${esc(item?.title || "")}" required>
        </div>
        <div class="modern-form-group">
            <label>SUBTITLE</label>
            <input type="text" name="subtitle" value="${esc(item?.subtitle || "")}">
        </div>
        <div class="modern-form-group">
            <label>SORT ORDER</label>
            <input type="number" name="sort_order" value="${item?.sort_order ?? state.portfolio.about_details.length + 1}">
        </div>
        <div class="checkbox-row">
            <label class="checkbox-label"><input type="checkbox" name="is_visible" ${(item ? item.is_visible : true) ? "checked" : ""}> Visible on site</label>
        </div>
        <div class="modal-footer-actions">
            <button type="button" class="btn btn-ghost" onclick="document.getElementById('modalCloseBtn').click()">Cancel</button>
            <button type="submit" class="btn btn-primary">${item ? "Save Card" : "Add Card"}</button>
        </div>
    `;
    openModal(item ? "Edit About Card" : "Add About Card", html, async (form) => {
        try {
            await api(item ? `/api/admin/about-details/${item.id}` : "/api/admin/about-details", {
                method: item ? "PUT" : "POST",
                body: JSON.stringify({
                    label: form.label.value,
                    title: form.title.value,
                    subtitle: form.subtitle.value,
                    sort_order: Number(form.sort_order.value),
                    is_visible: form.is_visible.checked,
                }),
            });
            closeModal();
            showToast("Saved!");
            await refreshAll();
        } catch (err) {
            showToast(err.message);
        }
    });
};

window.openInterestModal = function (id = null) {
    const item = id ? state.portfolio.interests.find((i) => i.id === id) : null;
    const html = `
        <div class="admin-form-grid">
            <div class="modern-form-group">
                <label>ICON / EMOJI</label>
                <input type="text" name="icon" value="${esc(item?.icon || "💡")}">
                <div class="emoji-picker-row">
                    ${["💡", "📸", "🌍", "⚽", "🚀", "📚", "🎵", "🎮"].map((e) => `<button type="button" class="emoji-pick">${e}</button>`).join("")}
                </div>
            </div>
            <div class="modern-form-group">
                <label>TITLE</label>
                <input type="text" name="title" value="${esc(item?.title || "")}" required>
            </div>
        </div>
        <div class="modern-form-group">
            <label>DESCRIPTION</label>
            <textarea name="description" rows="2">${esc(item?.description || "")}</textarea>
        </div>
        <div class="modern-form-group">
            <label>SORT ORDER</label>
            <input type="number" name="sort_order" value="${item?.sort_order ?? state.portfolio.interests.length + 1}">
        </div>
        <div class="checkbox-row">
            <label class="checkbox-label"><input type="checkbox" name="is_visible" ${(item ? item.is_visible : true) ? "checked" : ""}> Visible on site</label>
        </div>
        <div class="modal-footer-actions">
            <button type="button" class="btn btn-ghost" onclick="document.getElementById('modalCloseBtn').click()">Cancel</button>
            <button type="submit" class="btn btn-primary">${item ? "Save Interest" : "Add Interest"}</button>
        </div>
    `;
    openModal(item ? "Edit Interest" : "Add Interest", html, async (form) => {
        try {
            await api(item ? `/api/admin/interests/${item.id}` : "/api/admin/interests", {
                method: item ? "PUT" : "POST",
                body: JSON.stringify({
                    icon: form.icon.value,
                    title: form.title.value,
                    description: form.description.value,
                    sort_order: Number(form.sort_order.value),
                    is_visible: form.is_visible.checked,
                }),
            });
            closeModal();
            showToast("Saved!");
            await refreshAll();
        } catch (err) {
            showToast(err.message);
        }
    });
    bindEmojiPicker("icon");
};

// ----- Bind Buttons -----
document.getElementById("addSkillBtn")?.addEventListener("click", () => openSkillModal());
document.getElementById("addProjectBtn")?.addEventListener("click", () => openProjectModal());
document.getElementById("addExpBtn")?.addEventListener("click", () => openExpModal());
document.getElementById("addAboutDetailBtn")?.addEventListener("click", () => openAboutDetailModal());
document.getElementById("addInterestBtn")?.addEventListener("click", () => openInterestModal());

document.querySelectorAll("[data-quick-add]").forEach((btn) => {
    btn.addEventListener("click", () => {
        const type = btn.dataset.quickAdd;
        if (type === "skill") openSkillModal();
        if (type === "project") openProjectModal();
        if (type === "experience") openExpModal();
    });
});

document.getElementById("adminExpFilter")?.addEventListener("click", (e) => {
    const btn = e.target.closest(".filter-pill");
    if (!btn) return;
    document.querySelectorAll("#adminExpFilter .filter-pill").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.expFilter = btn.dataset.filter || "all";
    renderExperiences(state.portfolio.experiences || []);
});

renderAll();
