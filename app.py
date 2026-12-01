"""Flask backend and dynamic CMS API for Pawan Budha's portfolio."""

from __future__ import annotations

import json
import os
import tempfile
import time
from functools import wraps
from pathlib import Path
from typing import Any, Callable

from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from database import BASE_DIR, get_connection, get_full_portfolio, init_db

load_dotenv(BASE_DIR / ".env")

IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))
UPLOAD_ROOT = (
    Path(tempfile.gettempdir()) / "portfolio_uploads"
    if IS_VERCEL
    else BASE_DIR / "static" / "uploads"
)
ALLOWED_IMAGE_EXTS = {"png", "jpg", "jpeg", "webp", "gif"}
ALLOWED_DOC_EXTS = {"pdf"}

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("PORTFOLIO_SECRET_KEY", "pawan-portfolio-dev-secret-change-me")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB upload limit

init_db()


# ---------------------------------------------------------------------------
# Helpers & Auth
# ---------------------------------------------------------------------------


def login_required(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Require an authenticated admin session for views or API endpoints."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if not session.get("admin_user"):
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "error": "Unauthorized"}), 401
            return redirect(url_for("admin_login", next=request.path))
        return fn(*args, **kwargs)

    return wrapper


def _str_list(val: Any) -> list[str]:
    """Normalize a list or comma/newline-separated string into clean non-empty strings."""
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    if isinstance(val, str):
        sep = "\n" if "\n" in val else ","
        return [x.strip() for x in val.split(sep) if x.strip()]
    return []


def _bool_int(val: Any, default: int = 1) -> int:
    if val is None:
        return default
    if isinstance(val, bool):
        return 1 if val else 0
    if isinstance(val, (int, float)):
        return 1 if int(val) else 0
    return 1 if str(val).strip().lower() in {"1", "true", "yes", "on"} else 0


def _split_first_last(full_name: str) -> tuple[str, str]:
    parts = (full_name or "Pawan Budha").strip().split(" ", 1)
    return (parts[0], parts[1] if len(parts) > 1 else "")


@app.context_processor
def inject_globals() -> dict[str, Any]:
    """Expose profile basics and current year to all templates."""
    data = get_full_portfolio(include_hidden=False)
    profile = data["profile"]
    first_name, last_name = _split_first_last(profile.get("full_name", "Pawan Budha"))
    return {
        "site_profile": profile,
        "first_name": first_name,
        "last_name": last_name,
        "is_admin": bool(session.get("admin_user")),
    }


# ---------------------------------------------------------------------------
# Legacy Asset Routes (CV/, Profile Pic/, screenshots/)
# ---------------------------------------------------------------------------


@app.route("/CV/<path:filename>")
def serve_cv_legacy(filename: str) -> Any:
    return send_from_directory(BASE_DIR / "CV", filename)


@app.route("/Profile Pic/<path:filename>")
def serve_profile_legacy(filename: str) -> Any:
    return send_from_directory(BASE_DIR / "Profile Pic", filename)


@app.route("/screenshots/<path:filename>")
def serve_screenshots_legacy(filename: str) -> Any:
    return send_from_directory(BASE_DIR / "screenshots", filename)


@app.route("/static/uploads/<path:filename>")
def serve_uploaded_file(filename: str) -> Any:
    """Serve runtime-uploaded assets from UPLOAD_ROOT (e.g. /tmp on Vercel) or bundled static/uploads."""
    if (UPLOAD_ROOT / filename).is_file():
        return send_from_directory(UPLOAD_ROOT, filename)
    fallback_dir = BASE_DIR / "static" / "uploads"
    if (fallback_dir / filename).is_file():
        return send_from_directory(fallback_dir, filename)
    abort(404)


# ---------------------------------------------------------------------------
# Public Portfolio Pages
# ---------------------------------------------------------------------------


@app.route("/")
@app.route("/index.html")
def home_page() -> str:
    data = get_full_portfolio(include_hidden=False)
    featured_skills = [s for s in data["skills"] if s["featured_on_home"]] or data["skills"][:6]
    featured_projects = [p for p in data["projects"] if p["featured_on_home"]] or data["projects"][:4]
    featured_experiences = [e for e in data["experiences"] if e["featured_on_home"]] or data["experiences"][:4]
    stats = {
        "skills_count": len(data["skills"]),
        "tech_count": sum(len(s["tags"]) for s in data["skills"]),
        "projects_count": len(data["projects"]),
        "experiences_count": len(data["experiences"]),
    }
    return render_template(
        "index.html",
        active_page="home",
        profile=data["profile"],
        about_details=data["about_details"][:3],
        skills=featured_skills,
        projects=featured_projects,
        experiences=featured_experiences,
        stats=stats,
    )


@app.route("/about")
@app.route("/about.html")
def about_page() -> str:
    data = get_full_portfolio(include_hidden=False)
    return render_template(
        "about.html",
        active_page="about",
        profile=data["profile"],
        about_details=data["about_details"],
        interests=data["interests"],
    )


@app.route("/skills")
@app.route("/skills.html")
def skills_page() -> str:
    data = get_full_portfolio(include_hidden=False)
    categories = sorted({s["category"] for s in data["skills"] if s.get("category")})
    return render_template(
        "skills.html",
        active_page="skills",
        profile=data["profile"],
        skills=data["skills"],
        categories=categories,
    )


@app.route("/projects")
@app.route("/projects.html")
def projects_page() -> str:
    data = get_full_portfolio(include_hidden=False)
    return render_template(
        "projects.html",
        active_page="projects",
        profile=data["profile"],
        projects=data["projects"],
    )


@app.route("/experience")
@app.route("/experience.html")
def experience_page() -> str:
    data = get_full_portfolio(include_hidden=False)
    leadership = [e for e in data["experiences"] if e["section_type"] == "leadership"]
    workshops = [e for e in data["experiences"] if e["section_type"] == "workshop"]
    awards = [e for e in data["experiences"] if e["section_type"] == "award"]
    return render_template(
        "experience.html",
        active_page="experience",
        profile=data["profile"],
        leadership=leadership,
        workshops=workshops,
        awards=awards,
    )


@app.route("/contact")
@app.route("/contact.html")
def contact_page() -> str:
    data = get_full_portfolio(include_hidden=False)
    return render_template(
        "contact.html",
        active_page="contact",
        profile=data["profile"],
    )


# ---------------------------------------------------------------------------
# Public JSON API
# ---------------------------------------------------------------------------


@app.get("/api/portfolio")
def api_portfolio() -> Any:
    return jsonify({"ok": True, "data": get_full_portfolio(include_hidden=False)})


@app.post("/api/contact")
def api_contact() -> Any:
    payload = request.get_json(silent=True) or request.form.to_dict()
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    subject = str(payload.get("subject", "")).strip()
    message = str(payload.get("message", "")).strip()

    if not name or not email or not subject or not message:
        return jsonify({"ok": False, "error": "Please fill in all fields."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"ok": False, "error": "Please enter a valid email address."}), 400

    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
            (name[:120], email[:160], subject[:200], message[:4000]),
        )
        conn.commit()
        msg_id = cur.lastrowid
    finally:
        conn.close()

    return jsonify(
        {
            "ok": True,
            "id": msg_id,
            "message": "Message sent successfully! Thank you for reaching out. I'll get back to you soon.",
        }
    ), 201


# ---------------------------------------------------------------------------
# Admin Authentication & Dashboard Views
# ---------------------------------------------------------------------------


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login() -> Any:
    if session.get("admin_user"):
        return redirect(url_for("admin_dashboard"))

    error = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_connection()
        try:
            user = conn.execute(
                "SELECT username, password_hash FROM admin_users WHERE username = ?",
                (username,),
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["admin_user"] = user["username"]
            next_url = request.args.get("next") or url_for("admin_dashboard")
            if not next_url.startswith("/"):
                next_url = url_for("admin_dashboard")
            return redirect(next_url)
        error = "Invalid username or password. Please try again."

    return render_template("admin_login.html", error=error)


@app.route("/admin/logout", methods=["GET", "POST"])
def admin_logout() -> Any:
    session.pop("admin_user", None)
    return redirect(url_for("admin_login"))


@app.route("/admin")
@login_required
def admin_dashboard() -> str:
    data = get_full_portfolio(include_hidden=True)
    conn = get_connection()
    try:
        messages = [
            dict(r)
            for r in conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
        ]
    finally:
        conn.close()

    unread_count = sum(1 for m in messages if not m["is_read"])
    return render_template(
        "admin.html",
        portfolio=data,
        messages=messages,
        unread_count=unread_count,
        admin_username=session.get("admin_user", "admin"),
    )


# ---------------------------------------------------------------------------
# Admin REST APIs (No-code CMS operations)
# ---------------------------------------------------------------------------


@app.get("/api/admin/portfolio")
@login_required
def api_admin_portfolio() -> Any:
    data = get_full_portfolio(include_hidden=True)
    conn = get_connection()
    try:
        messages = [
            dict(r)
            for r in conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
        ]
    finally:
        conn.close()
    data["messages"] = messages
    return jsonify({"ok": True, "data": data})


@app.put("/api/admin/profile")
@login_required
def api_admin_update_profile() -> Any:
    p = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        current = dict(conn.execute("SELECT * FROM profile WHERE id = 1").fetchone())
        hero_tags = _str_list(p.get("hero_tags", json.loads(current["hero_tags_json"])))
        about_paragraphs = _str_list(
            p.get("about_paragraphs", json.loads(current["about_paragraphs_json"]))
        )
        if not about_paragraphs:
            about_paragraphs = json.loads(current["about_paragraphs_json"])

        conn.execute(
            """
            UPDATE profile SET
                brand_name = ?,
                full_name = ?,
                eyebrow = ?,
                role_title = ?,
                hero_description = ?,
                hero_tags_json = ?,
                location = ?,
                status_badge = ?,
                availability_title = ?,
                availability_subtitle = ?,
                open_to_opportunities = ?,
                about_heading = ?,
                about_paragraphs_json = ?,
                career_goal_title = ?,
                career_goal_text = ?,
                profile_image = ?,
                cv_file = ?,
                email = ?,
                github_url = ?,
                linkedin_url = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
            """,
            (
                str(p.get("brand_name", current["brand_name"])).strip() or current["brand_name"],
                str(p.get("full_name", current["full_name"])).strip() or current["full_name"],
                str(p.get("eyebrow", current["eyebrow"])).strip() or current["eyebrow"],
                str(p.get("role_title", current["role_title"])).strip() or current["role_title"],
                str(p.get("hero_description", current["hero_description"])).strip(),
                json.dumps(hero_tags),
                str(p.get("location", current["location"])).strip(),
                str(p.get("status_badge", current["status_badge"])).strip(),
                str(p.get("availability_title", current["availability_title"])).strip(),
                str(p.get("availability_subtitle", current["availability_subtitle"])).strip(),
                _bool_int(p.get("open_to_opportunities"), current["open_to_opportunities"]),
                str(p.get("about_heading", current["about_heading"])).strip(),
                json.dumps(about_paragraphs),
                str(p.get("career_goal_title", current["career_goal_title"])).strip(),
                str(p.get("career_goal_text", current["career_goal_text"])).strip(),
                str(p.get("profile_image", current["profile_image"])).strip() or current["profile_image"],
                str(p.get("cv_file", current["cv_file"])).strip() or current["cv_file"],
                str(p.get("email", current["email"])).strip(),
                str(p.get("github_url", current["github_url"])).strip(),
                str(p.get("linkedin_url", current["linkedin_url"])).strip(),
            ),
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({"ok": True, "data": get_full_portfolio(include_hidden=True)["profile"]})


@app.post("/api/admin/upload")
@login_required
def api_admin_upload() -> Any:
    """Upload profile image, CV PDF, or project screenshots safely."""
    file = request.files.get("file")
    kind = request.form.get("kind", "screenshots").strip().lower()
    if kind not in {"profile", "cv", "screenshots"}:
        return jsonify({"ok": False, "error": "Invalid upload category."}), 400
    if not file or not file.filename:
        return jsonify({"ok": False, "error": "No file selected."}), 400

    filename = secure_filename(file.filename)
    if "." not in filename:
        return jsonify({"ok": False, "error": "File must have an extension."}), 400

    ext = filename.rsplit(".", 1)[1].lower()
    allowed = ALLOWED_DOC_EXTS if kind == "cv" else ALLOWED_IMAGE_EXTS
    if ext not in allowed:
        return jsonify(
            {"ok": False, "error": f"Allowed formats for {kind}: {', '.join(sorted(allowed))}"}
        ), 400

    target_dir = UPLOAD_ROOT / kind
    target_dir.mkdir(parents=True, exist_ok=True)
    stamped_name = f"{int(time.time())}_{filename}"
    dest = target_dir / stamped_name
    file.save(dest)

    rel_url = f"static/uploads/{kind}/{stamped_name}"
    return jsonify({"ok": True, "path": rel_url, "filename": stamped_name}), 201


# --- About Details CRUD ---


@app.post("/api/admin/about-details")
@login_required
def api_admin_create_about_detail() -> Any:
    d = request.get_json(silent=True) or {}
    label = str(d.get("label", "")).strip()
    title = str(d.get("title", "")).strip()
    subtitle = str(d.get("subtitle", "")).strip()
    if not label or not title:
        return jsonify({"ok": False, "error": "Label and title are required."}), 400

    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO about_details (label, title, subtitle, sort_order, is_visible) VALUES (?, ?, ?, ?, ?)",
            (label, title, subtitle, int(d.get("sort_order") or 0), _bool_int(d.get("is_visible"), 1)),
        )
        conn.commit()
        row = dict(conn.execute("SELECT * FROM about_details WHERE id = ?", (cur.lastrowid,)).fetchone())
    finally:
        conn.close()
    return jsonify({"ok": True, "item": row}), 201


@app.put("/api/admin/about-details/<int:item_id>")
@login_required
def api_admin_update_about_detail(item_id: int) -> Any:
    d = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM about_details WHERE id = ?", (item_id,)).fetchone()
        if not existing:
            return jsonify({"ok": False, "error": "Item not found."}), 404
        conn.execute(
            "UPDATE about_details SET label=?, title=?, subtitle=?, sort_order=?, is_visible=? WHERE id=?",
            (
                str(d.get("label", existing["label"])).strip(),
                str(d.get("title", existing["title"])).strip(),
                str(d.get("subtitle", existing["subtitle"])).strip(),
                int(d.get("sort_order", existing["sort_order"])),
                _bool_int(d.get("is_visible"), existing["is_visible"]),
                item_id,
            ),
        )
        conn.commit()
        row = dict(conn.execute("SELECT * FROM about_details WHERE id = ?", (item_id,)).fetchone())
    finally:
        conn.close()
    return jsonify({"ok": True, "item": row})


@app.delete("/api/admin/about-details/<int:item_id>")
@login_required
def api_admin_delete_about_detail(item_id: int) -> Any:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM about_details WHERE id = ?", (item_id,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


# --- Interests CRUD ---


@app.post("/api/admin/interests")
@login_required
def api_admin_create_interest() -> Any:
    d = request.get_json(silent=True) or {}
    title = str(d.get("title", "")).strip()
    if not title:
        return jsonify({"ok": False, "error": "Title is required."}), 400
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO interests (icon, title, description, sort_order, is_visible) VALUES (?, ?, ?, ?, ?)",
            (
                str(d.get("icon", "✨")).strip() or "✨",
                title,
                str(d.get("description", "")).strip(),
                int(d.get("sort_order") or 0),
                _bool_int(d.get("is_visible"), 1),
            ),
        )
        conn.commit()
        row = dict(conn.execute("SELECT * FROM interests WHERE id = ?", (cur.lastrowid,)).fetchone())
    finally:
        conn.close()
    return jsonify({"ok": True, "item": row}), 201


@app.put("/api/admin/interests/<int:item_id>")
@login_required
def api_admin_update_interest(item_id: int) -> Any:
    d = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM interests WHERE id = ?", (item_id,)).fetchone()
        if not existing:
            return jsonify({"ok": False, "error": "Interest not found."}), 404
        conn.execute(
            "UPDATE interests SET icon=?, title=?, description=?, sort_order=?, is_visible=? WHERE id=?",
            (
                str(d.get("icon", existing["icon"])).strip() or "✨",
                str(d.get("title", existing["title"])).strip(),
                str(d.get("description", existing["description"])).strip(),
                int(d.get("sort_order", existing["sort_order"])),
                _bool_int(d.get("is_visible"), existing["is_visible"]),
                item_id,
            ),
        )
        conn.commit()
        row = dict(conn.execute("SELECT * FROM interests WHERE id = ?", (item_id,)).fetchone())
    finally:
        conn.close()
    return jsonify({"ok": True, "item": row})


@app.delete("/api/admin/interests/<int:item_id>")
@login_required
def api_admin_delete_interest(item_id: int) -> Any:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM interests WHERE id = ?", (item_id,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


# --- Skills CRUD ---


def _hydrate_skill(row: Any) -> dict[str, Any]:
    item = dict(row)
    item["tags"] = json.loads(item.get("tags_json") or "[]")
    item["featured_on_home"] = bool(item.get("featured_on_home", 1))
    item["is_visible"] = bool(item.get("is_visible", 1))
    return item


@app.post("/api/admin/skills")
@login_required
def api_admin_create_skill() -> Any:
    d = request.get_json(silent=True) or {}
    title = str(d.get("title", "")).strip()
    if not title:
        return jsonify({"ok": False, "error": "Skill group title is required."}), 400

    tags = _str_list(d.get("tags", []))
    proficiency = max(10, min(100, int(d.get("proficiency") or 80)))
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO skills (
                title, icon, description, category, proficiency, tags_json,
                featured_on_home, sort_order, is_visible
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                str(d.get("icon", "⚡")).strip() or "⚡",
                str(d.get("description", "")).strip(),
                str(d.get("category", "Core")).strip() or "Core",
                proficiency,
                json.dumps(tags),
                _bool_int(d.get("featured_on_home"), 1),
                int(d.get("sort_order") or 0),
                _bool_int(d.get("is_visible"), 1),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM skills WHERE id = ?", (cur.lastrowid,)).fetchone()
    finally:
        conn.close()
    return jsonify({"ok": True, "item": _hydrate_skill(row)}), 201


@app.put("/api/admin/skills/<int:skill_id>")
@login_required
def api_admin_update_skill(skill_id: int) -> Any:
    d = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM skills WHERE id = ?", (skill_id,)).fetchone()
        if not existing:
            return jsonify({"ok": False, "error": "Skill not found."}), 404

        tags = _str_list(d["tags"]) if "tags" in d else json.loads(existing["tags_json"])
        proficiency = max(10, min(100, int(d.get("proficiency", existing["proficiency"]))))
        conn.execute(
            """
            UPDATE skills SET
                title=?, icon=?, description=?, category=?, proficiency=?,
                tags_json=?, featured_on_home=?, sort_order=?, is_visible=?
            WHERE id=?
            """,
            (
                str(d.get("title", existing["title"])).strip(),
                str(d.get("icon", existing["icon"])).strip() or "⚡",
                str(d.get("description", existing["description"])).strip(),
                str(d.get("category", existing["category"])).strip() or "Core",
                proficiency,
                json.dumps(tags),
                _bool_int(d.get("featured_on_home"), existing["featured_on_home"]),
                int(d.get("sort_order", existing["sort_order"])),
                _bool_int(d.get("is_visible"), existing["is_visible"]),
                skill_id,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM skills WHERE id = ?", (skill_id,)).fetchone()
    finally:
        conn.close()
    return jsonify({"ok": True, "item": _hydrate_skill(row)})


@app.delete("/api/admin/skills/<int:skill_id>")
@login_required
def api_admin_delete_skill(skill_id: int) -> Any:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM skills WHERE id = ?", (skill_id,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


# --- Projects CRUD ---


def _hydrate_project(row: Any) -> dict[str, Any]:
    item = dict(row)
    item["features"] = json.loads(item.get("features_json") or "[]")
    item["tech_tags"] = json.loads(item.get("tech_tags_json") or "[]")
    item["screenshots"] = json.loads(item.get("screenshots_json") or "[]")
    item["featured_on_home"] = bool(item.get("featured_on_home", 1))
    item["is_visible"] = bool(item.get("is_visible", 1))
    return item


def _normalize_screenshots(raw: Any) -> list[dict[str, Any]]:
    if not isinstance(raw, list):
        return []
    cleaned = []
    for entry in raw:
        if isinstance(entry, dict) and str(entry.get("src", "")).strip():
            cleaned.append(
                {
                    "src": str(entry["src"]).strip(),
                    "caption": str(entry.get("caption", "")).strip(),
                    "portrait": bool(entry.get("portrait", False)),
                }
            )
    return cleaned


@app.post("/api/admin/projects")
@login_required
def api_admin_create_project() -> Any:
    d = request.get_json(silent=True) or {}
    title = str(d.get("title", "")).strip()
    if not title:
        return jsonify({"ok": False, "error": "Project title is required."}), 400

    status = str(d.get("status", "completed")).strip().lower()
    if status not in {"completed", "progress", "planned"}:
        status = "progress"
    default_label = {"completed": "Completed", "progress": "In Progress", "planned": "Planned"}[status]

    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO projects (
                title, category, status, status_label, overview, problem_statement,
                approach, features_json, contribution, result_metric, result_label,
                tech_tags_json, screenshots_json, github_url, demo_url, footer_note,
                featured_on_home, sort_order, is_visible
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                str(d.get("category", "DATA SCIENCE")).strip().upper() or "DATA SCIENCE",
                status,
                str(d.get("status_label", default_label)).strip() or default_label,
                str(d.get("overview", "")).strip(),
                str(d.get("problem_statement", "")).strip(),
                str(d.get("approach", "")).strip(),
                json.dumps(_str_list(d.get("features", []))),
                str(d.get("contribution", "")).strip(),
                str(d.get("result_metric", "")).strip(),
                str(d.get("result_label", "")).strip(),
                json.dumps(_str_list(d.get("tech_tags", []))),
                json.dumps(_normalize_screenshots(d.get("screenshots", []))),
                str(d.get("github_url", "")).strip(),
                str(d.get("demo_url", "")).strip(),
                str(d.get("footer_note", "")).strip(),
                _bool_int(d.get("featured_on_home"), 1),
                int(d.get("sort_order") or 0),
                _bool_int(d.get("is_visible"), 1),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (cur.lastrowid,)).fetchone()
    finally:
        conn.close()
    return jsonify({"ok": True, "item": _hydrate_project(row)}), 201


@app.put("/api/admin/projects/<int:project_id>")
@login_required
def api_admin_update_project(project_id: int) -> Any:
    d = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not existing:
            return jsonify({"ok": False, "error": "Project not found."}), 404

        status = str(d.get("status", existing["status"])).strip().lower()
        if status not in {"completed", "progress", "planned"}:
            status = existing["status"]

        features = _str_list(d["features"]) if "features" in d else json.loads(existing["features_json"])
        tech_tags = _str_list(d["tech_tags"]) if "tech_tags" in d else json.loads(existing["tech_tags_json"])
        screenshots = (
            _normalize_screenshots(d["screenshots"])
            if "screenshots" in d
            else json.loads(existing["screenshots_json"])
        )

        conn.execute(
            """
            UPDATE projects SET
                title=?, category=?, status=?, status_label=?, overview=?,
                problem_statement=?, approach=?, features_json=?, contribution=?,
                result_metric=?, result_label=?, tech_tags_json=?, screenshots_json=?,
                github_url=?, demo_url=?, footer_note=?, featured_on_home=?,
                sort_order=?, is_visible=?
            WHERE id=?
            """,
            (
                str(d.get("title", existing["title"])).strip(),
                str(d.get("category", existing["category"])).strip().upper(),
                status,
                str(d.get("status_label", existing["status_label"])).strip(),
                str(d.get("overview", existing["overview"])).strip(),
                str(d.get("problem_statement", existing["problem_statement"])).strip(),
                str(d.get("approach", existing["approach"])).strip(),
                json.dumps(features),
                str(d.get("contribution", existing["contribution"])).strip(),
                str(d.get("result_metric", existing["result_metric"])).strip(),
                str(d.get("result_label", existing["result_label"])).strip(),
                json.dumps(tech_tags),
                json.dumps(screenshots),
                str(d.get("github_url", existing["github_url"])).strip(),
                str(d.get("demo_url", existing["demo_url"])).strip(),
                str(d.get("footer_note", existing["footer_note"])).strip(),
                _bool_int(d.get("featured_on_home"), existing["featured_on_home"]),
                int(d.get("sort_order", existing["sort_order"])),
                _bool_int(d.get("is_visible"), existing["is_visible"]),
                project_id,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    finally:
        conn.close()
    return jsonify({"ok": True, "item": _hydrate_project(row)})


@app.delete("/api/admin/projects/<int:project_id>")
@login_required
def api_admin_delete_project(project_id: int) -> Any:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


# --- Experiences CRUD ---


def _hydrate_experience(row: Any) -> dict[str, Any]:
    item = dict(row)
    item["featured_on_home"] = bool(item.get("featured_on_home", 1))
    item["is_visible"] = bool(item.get("is_visible", 1))
    return item


@app.post("/api/admin/experiences")
@login_required
def api_admin_create_experience() -> Any:
    d = request.get_json(silent=True) or {}
    title = str(d.get("title", "")).strip()
    if not title:
        return jsonify({"ok": False, "error": "Experience title is required."}), 400

    section_type = str(d.get("section_type", "leadership")).strip().lower()
    if section_type not in {"leadership", "workshop", "award"}:
        section_type = "leadership"

    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO experiences (
                section_type, badge_label, title, organization, period,
                description, icon, featured_on_home, sort_order, is_visible
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                section_type,
                str(d.get("badge_label", "EXPERIENCE")).strip().upper() or "EXPERIENCE",
                title,
                str(d.get("organization", "")).strip(),
                str(d.get("period", "")).strip(),
                str(d.get("description", "")).strip(),
                str(d.get("icon", "🚀")).strip() or "🚀",
                _bool_int(d.get("featured_on_home"), 0),
                int(d.get("sort_order") or 0),
                _bool_int(d.get("is_visible"), 1),
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM experiences WHERE id = ?", (cur.lastrowid,)).fetchone()
    finally:
        conn.close()
    return jsonify({"ok": True, "item": _hydrate_experience(row)}), 201


@app.put("/api/admin/experiences/<int:exp_id>")
@login_required
def api_admin_update_experience(exp_id: int) -> Any:
    d = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM experiences WHERE id = ?", (exp_id,)).fetchone()
        if not existing:
            return jsonify({"ok": False, "error": "Experience not found."}), 404

        section_type = str(d.get("section_type", existing["section_type"])).strip().lower()
        if section_type not in {"leadership", "workshop", "award"}:
            section_type = existing["section_type"]

        conn.execute(
            """
            UPDATE experiences SET
                section_type=?, badge_label=?, title=?, organization=?, period=?,
                description=?, icon=?, featured_on_home=?, sort_order=?, is_visible=?
            WHERE id=?
            """,
            (
                section_type,
                str(d.get("badge_label", existing["badge_label"])).strip().upper(),
                str(d.get("title", existing["title"])).strip(),
                str(d.get("organization", existing["organization"])).strip(),
                str(d.get("period", existing["period"])).strip(),
                str(d.get("description", existing["description"])).strip(),
                str(d.get("icon", existing["icon"])).strip() or "🚀",
                _bool_int(d.get("featured_on_home"), existing["featured_on_home"]),
                int(d.get("sort_order", existing["sort_order"])),
                _bool_int(d.get("is_visible"), existing["is_visible"]),
                exp_id,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM experiences WHERE id = ?", (exp_id,)).fetchone()
    finally:
        conn.close()
    return jsonify({"ok": True, "item": _hydrate_experience(row)})


@app.delete("/api/admin/experiences/<int:exp_id>")
@login_required
def api_admin_delete_experience(exp_id: int) -> Any:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM experiences WHERE id = ?", (exp_id,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


# --- Messages & Account Settings ---


@app.patch("/api/admin/messages/<int:msg_id>")
@login_required
def api_admin_toggle_message(msg_id: int) -> Any:
    d = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
        if not existing:
            return jsonify({"ok": False, "error": "Message not found."}), 404
        is_read = _bool_int(d.get("is_read"), 0 if existing["is_read"] else 1)
        conn.execute("UPDATE messages SET is_read = ? WHERE id = ?", (is_read, msg_id))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True, "is_read": bool(is_read)})


@app.delete("/api/admin/messages/<int:msg_id>")
@login_required
def api_admin_delete_message(msg_id: int) -> Any:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"ok": True})


@app.post("/api/admin/password")
@login_required
def api_admin_change_password() -> Any:
    d = request.get_json(silent=True) or {}
    current_pw = str(d.get("current_password", ""))
    new_pw = str(d.get("new_password", ""))
    new_username = str(d.get("username", "")).strip()

    if len(new_pw) < 6:
        return jsonify({"ok": False, "error": "New password must be at least 6 characters."}), 400

    username = session.get("admin_user")
    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM admin_users WHERE username = ?", (username,)
        ).fetchone()
        if not user or not check_password_hash(user["password_hash"], current_pw):
            return jsonify({"ok": False, "error": "Current password is incorrect."}), 400

        target_username = new_username or username
        conn.execute(
            "UPDATE admin_users SET username = ?, password_hash = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (target_username, generate_password_hash(new_pw), user["id"]),
        )
        conn.commit()
        session["admin_user"] = target_username
    finally:
        conn.close()

    return jsonify({"ok": True, "username": target_username, "message": "Credentials updated successfully."})


@app.errorhandler(404)
def not_found(err: Any) -> Any:
    if request.path.startswith("/api/"):
        return jsonify({"ok": False, "error": "Endpoint not found"}), 404
    return redirect(url_for("home_page"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
