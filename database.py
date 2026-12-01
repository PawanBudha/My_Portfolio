"""SQLite database initialization, seeding, and data-access helpers for the dynamic portfolio."""

from __future__ import annotations

import json
import os
import sqlite3
import tempfile
from pathlib import Path
from typing import Any
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))
if os.environ.get("PORTFOLIO_DATA_DIR"):
    INSTANCE_DIR = Path(os.environ["PORTFOLIO_DATA_DIR"])
elif IS_VERCEL:
    INSTANCE_DIR = Path(tempfile.gettempdir()) / "portfolio_instance"
else:
    INSTANCE_DIR = BASE_DIR / "instance"
DB_PATH = INSTANCE_DIR / "portfolio.db"


def _open_connection() -> sqlite3.Connection:
    """Open a raw SQLite connection without triggering auto-initialization."""
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with Row factory and foreign keys enabled."""
    if not DB_PATH.exists():
        init_db()
    return _open_connection()


def _parse_json(raw: str | None, default: Any) -> Any:
    if not raw:
        return default
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return default


def init_db() -> None:
    """Create tables if they do not exist and seed initial portfolio content once."""
    conn = _open_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                brand_name TEXT NOT NULL,
                full_name TEXT NOT NULL,
                eyebrow TEXT NOT NULL,
                role_title TEXT NOT NULL,
                hero_description TEXT NOT NULL,
                hero_tags_json TEXT NOT NULL,
                location TEXT NOT NULL,
                status_badge TEXT NOT NULL,
                availability_title TEXT NOT NULL,
                availability_subtitle TEXT NOT NULL,
                open_to_opportunities INTEGER NOT NULL DEFAULT 1,
                about_heading TEXT NOT NULL,
                about_paragraphs_json TEXT NOT NULL,
                career_goal_title TEXT NOT NULL,
                career_goal_text TEXT NOT NULL,
                profile_image TEXT NOT NULL,
                cv_file TEXT NOT NULL,
                email TEXT NOT NULL,
                github_url TEXT NOT NULL,
                linkedin_url TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS about_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                sort_order INTEGER NOT NULL DEFAULT 0,
                is_visible INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS interests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                icon TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                sort_order INTEGER NOT NULL DEFAULT 0,
                is_visible INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                icon TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'Core',
                proficiency INTEGER NOT NULL DEFAULT 80,
                tags_json TEXT NOT NULL,
                featured_on_home INTEGER NOT NULL DEFAULT 1,
                sort_order INTEGER NOT NULL DEFAULT 0,
                is_visible INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'completed',
                status_label TEXT NOT NULL DEFAULT 'Completed',
                overview TEXT NOT NULL,
                problem_statement TEXT NOT NULL DEFAULT '',
                approach TEXT NOT NULL DEFAULT '',
                features_json TEXT NOT NULL DEFAULT '[]',
                contribution TEXT NOT NULL DEFAULT '',
                result_metric TEXT NOT NULL DEFAULT '',
                result_label TEXT NOT NULL DEFAULT '',
                tech_tags_json TEXT NOT NULL DEFAULT '[]',
                screenshots_json TEXT NOT NULL DEFAULT '[]',
                github_url TEXT NOT NULL DEFAULT '',
                demo_url TEXT NOT NULL DEFAULT '',
                footer_note TEXT NOT NULL DEFAULT '',
                featured_on_home INTEGER NOT NULL DEFAULT 1,
                sort_order INTEGER NOT NULL DEFAULT 0,
                is_visible INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS experiences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section_type TEXT NOT NULL DEFAULT 'leadership',
                badge_label TEXT NOT NULL,
                title TEXT NOT NULL,
                organization TEXT NOT NULL DEFAULT '',
                period TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL,
                icon TEXT NOT NULL DEFAULT '🚀',
                featured_on_home INTEGER NOT NULL DEFAULT 1,
                sort_order INTEGER NOT NULL DEFAULT 0,
                is_visible INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                is_read INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # Seed admin user if none exists
        existing_admin = conn.execute("SELECT id FROM admin_users LIMIT 1").fetchone()
        if not existing_admin:
            default_user = os.environ.get("PORTFOLIO_ADMIN_USERNAME", "admin").strip() or "admin"
            default_pass = os.environ.get("PORTFOLIO_ADMIN_PASSWORD", "pawan@admin123")
            conn.execute(
                "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
                (default_user, generate_password_hash(default_pass)),
            )

        # Seed profile if none exists
        existing_profile = conn.execute("SELECT id FROM profile WHERE id = 1").fetchone()
        if not existing_profile:
            _seed_initial_data(conn)

        conn.commit()
    finally:
        conn.close()


def _seed_initial_data(conn: sqlite3.Connection) -> None:
    """Populate database with Pawan Budha's existing portfolio data."""
    conn.execute(
        """
        INSERT INTO profile (
            id, brand_name, full_name, eyebrow, role_title, hero_description,
            hero_tags_json, location, status_badge, availability_title,
            availability_subtitle, open_to_opportunities, about_heading,
            about_paragraphs_json, career_goal_title, career_goal_text,
            profile_image, cv_file, email, github_url, linkedin_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            1,
            "PAWAN.",
            "Pawan Budha",
            "WELCOME TO MY PORTFOLIO",
            "Aspiring Data Scientist | Machine Learning & AI Enthusiast",
            (
                "I am a BIT student passionate about Python, Data Analysis, "
                "Machine Learning, and Artificial Intelligence. I enjoy exploring data, "
                "solving problems, and building practical projects while continuously "
                "developing my technical skills."
            ),
            json.dumps(["Python", "Data Analysis", "Machine Learning", "Flask"]),
            "BASED IN NEPAL",
            "BIT STUDENT · ASPIRING DATA SCIENTIST",
            "Currently open to learning & collaboration",
            "Data Science · Machine Learning · Python Backend · Technology",
            1,
            "Learning, building, and exploring the world of data.",
            json.dumps(
                [
                    (
                        "I am a Bachelor of Information Technology (BIT) student at "
                        "Himalayan Whitehouse International College, Nepal. I have a "
                        "strong interest in Data Science, Artificial Intelligence, and Machine Learning."
                    ),
                    (
                        "My learning journey includes Python programming, data analysis, "
                        "and machine learning. I use libraries such as NumPy and Pandas to "
                        "work with data, explore patterns, and develop practical projects."
                    ),
                    (
                        "I enjoy turning ideas into practical solutions. Through personal "
                        "and academic projects, I am continuously improving my problem-solving, "
                        "programming, and analytical skills."
                    ),
                    (
                        "I also explore AI-assisted development tools to understand new "
                        "concepts, experiment with ideas, and improve my development workflow."
                    ),
                    (
                        "My long-term goal is to become a Data Scientist and use technology "
                        "and data to solve meaningful real-world problems."
                    ),
                ]
            ),
            "Building Practical AI & Data Solutions",
            (
                "My long-term goal is to become a Data Scientist who bridges strong "
                "analytical thinking with clean engineering—turning raw datasets into "
                "accurate models and accessible web applications."
            ),
            "Profile Pic/profile.jpg",
            "CV/Pawan-Budha-CV.pdf",
            "budhapawan775@gmail.com",
            "https://github.com/PawanBudha",
            "https://www.linkedin.com/in/pawan-budha-971491420/",
        ),
    )

    about_details = [
        ("EDUCATION", "Bachelor of Information Technology", "Himalayan Whitehouse International College", 1),
        ("CAREER INTEREST", "Data Science & AI", "Data Analysis · Machine Learning · Artificial Intelligence", 2),
        ("CURRENT FOCUS", "Learning by Building", "Python · NumPy · Pandas · Data Science Projects", 3),
        ("LEARNING APPROACH", "Practical Learning", "Self-Learning · Experimenting · Problem Solving", 4),
    ]
    conn.executemany(
        "INSERT INTO about_details (label, title, subtitle, sort_order) VALUES (?, ?, ?, ?)",
        about_details,
    )

    interests = [
        ("💡", "Exploring Technology", "Discovering new technologies, AI tools, and creative ideas.", 1),
        ("📸", "Photography", "Capturing interesting moments and perspectives.", 2),
        ("🌍", "Travel & Exploration", "Exploring new places, people, and experiences.", 3),
        ("⚽", "Sports & Fitness", "Staying active and maintaining a healthy routine.", 4),
        ("🚀", "Building New Ideas", "Experimenting with ideas and creating useful projects.", 5),
        ("📚", "Continuous Learning", "Learning new skills and improving myself every day.", 6),
    ]
    conn.executemany(
        "INSERT INTO interests (icon, title, description, sort_order) VALUES (?, ?, ?, ?)",
        interests,
    )

    skills = [
        (
            "Programming",
            "⌘",
            "Writing clean code, understanding core programming concepts, and solving problems through logical thinking.",
            "Programming",
            88,
            json.dumps(["Python", "SQL", "Java"]),
            1,
            1,
        ),
        (
            "Data Science & Analysis",
            "📊",
            "Working with datasets, cleaning data, performing exploratory analysis, and creating meaningful visualizations.",
            "Data Science",
            85,
            json.dumps(["NumPy", "Pandas", "Matplotlib", "Seaborn"]),
            1,
            2,
        ),
        (
            "Machine Learning",
            "◈",
            "Developing predictive models, training supervised algorithms, and evaluating model performance through projects.",
            "Machine Learning",
            82,
            json.dumps(["Scikit-learn", "Linear Regression", "Random Forest", "Model Evaluation"]),
            1,
            3,
        ),
        (
            "Web Development",
            "🌐",
            "Building responsive web interfaces and connecting dynamic Python & Flask applications with databases.",
            "Web & Backend",
            80,
            json.dumps(["HTML", "CSS", "JavaScript", "Flask", "SQLite"]),
            1,
            4,
        ),
        (
            "Tools & Databases",
            "🛠️",
            "Using development environments, interactive notebooks, version control, and relational databases.",
            "Tools & Data",
            84,
            json.dumps(["Jupyter Notebook", "VS Code", "GitHub", "MySQL", "SQLite"]),
            1,
            5,
        ),
        (
            "AI-Assisted Development",
            "✳",
            "Using modern AI tools to explore ideas, understand concepts, generate code, debug errors, and accelerate builds.",
            "AI Workflow",
            86,
            json.dumps(["AI Coding Tools", "Prompt Engineering", "Vibe Coding", "AI-Assisted Debugging"]),
            1,
            6,
        ),
    ]
    conn.executemany(
        """
        INSERT INTO skills (
            title, icon, description, category, proficiency, tags_json, featured_on_home, sort_order
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        skills,
    )

    projects = [
        (
            "Employee Salary Prediction System",
            "MACHINE LEARNING",
            "completed",
            "Completed",
            (
                "A machine learning-based web application designed to predict employee "
                "salaries using relevant employment, educational, and personal attributes."
            ),
            (
                "Estimating employee salaries can be challenging because multiple factors "
                "influence compensation, including experience, education, and department."
            ),
            (
                "Prepared and analyzed the dataset, trained machine learning models, "
                "evaluated their performance, and integrated the selected model into a Flask web application."
            ),
            json.dumps(
                [
                    "Employee salary prediction using a trained machine learning model",
                    "Input validation (age 18–65, experience must not exceed age − 18)",
                    "Admin login and registration with an admin key",
                    "Prediction history and analytics dashboard with department, location and job-title charts",
                    "Account settings with account deletion and light/dark mode",
                    "MySQL database integration",
                ]
            ),
            (
                "Worked on data preparation, model development, application implementation, "
                "database integration, and project presentation as part of a college group project."
            ),
            "0.97644",
            "R² score of the selected Linear Regression model",
            json.dumps(["Python", "NumPy", "Pandas", "Scikit-learn", "Linear Regression", "Random Forest", "Flask", "MySQL"]),
            json.dumps(
                [
                    {"src": "screenshots/salary-predict.png", "caption": "Prediction form and result", "portrait": False},
                    {"src": "screenshots/salary-dashboard.png", "caption": "Analytics dashboard", "portrait": False},
                    {"src": "screenshots/salary-login.png", "caption": "Admin login", "portrait": True},
                ]
            ),
            "https://github.com/PawanBudha",
            "",
            "Machine Learning · Web Application",
            1,
            1,
        ),
        (
            "Smart Shopping Nepal",
            "DATA SCIENCE",
            "progress",
            "In Progress",
            (
                "A multi-platform product comparison and recommendation system focused on "
                "helping users explore product prices across online shopping platforms in Nepal."
            ),
            (
                "Comparing product prices across different online shopping platforms can take time. "
                "Users need a simpler way to explore available products and compare their prices."
            ),
            (
                "Developing a system that collects product information, organizes data, compares prices, "
                "and explores recommendation techniques to help users make informed shopping decisions."
            ),
            json.dumps(
                [
                    "Product information collection",
                    "Price comparison across platforms",
                    "Product search and filtering",
                    "Product recommendation",
                ]
            ),
            (
                "Working on project structure, sample product datasets, data organization, "
                "and the initial comparison workflow."
            ),
            "Active",
            "Currently developing the project foundation and product dataset",
            json.dumps(["Python", "Pandas", "Jupyter Notebook", "Data Analysis", "Web Scraping", "Recommendation System"]),
            json.dumps([]),
            "",
            "",
            "Product Comparison · Recommendation",
            1,
            2,
        ),
    ]
    conn.executemany(
        """
        INSERT INTO projects (
            title, category, status, status_label, overview, problem_statement,
            approach, features_json, contribution, result_metric, result_label,
            tech_tags_json, screenshots_json, github_url, demo_url, footer_note,
            featured_on_home, sort_order
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        projects,
    )

    experiences = [
        # Leadership
        (
            "leadership",
            "LEADERSHIP ROLE",
            "Executive Member – Treasurer",
            "IT Club · Himalayan Whitehouse International College",
            "3rd – 7th Semester",
            (
                "Served as an Executive Member and Treasurer of the IT Club from the 3rd to the 7th semester, "
                "contributing to club activities, budgeting, and organizational responsibilities."
            ),
            "🚀",
            1,
            1,
        ),
        (
            "leadership",
            "EVENT ORGANIZING",
            "Frontend Design Fest",
            "IT Club · Himalayan Whitehouse International College",
            "College Event",
            (
                "Worked as an organizer for the IT Club's first program, Frontend Design Fest, "
                "helping coordinate and support the event's execution."
            ),
            "🎨",
            1,
            2,
        ),
        (
            "leadership",
            "EVENT ORGANIZING",
            "Hackathon",
            "IT Club",
            "College Event",
            (
                "Contributed to organizing a hackathon, supporting an event that encouraged "
                "creativity, collaboration, and problem-solving."
            ),
            "⚡",
            0,
            3,
        ),
        (
            "leadership",
            "EVENT MANAGEMENT",
            "Sports Week – Carrom Board",
            "Himalayan Whitehouse International College",
            "2025 & 2026",
            (
                "Served as Event Manager for the Carrom Board tournaments during the college "
                "Sports Week in both 2025 and 2026."
            ),
            "🎯",
            0,
            4,
        ),
        # Workshops & Participation
        (
            "workshop",
            "WORKSHOP",
            "12-Hour Quadcopter Drone Workshop",
            "IT Club",
            "Workshop",
            "Participated in a 12-hour Quadcopter Drone Workshop and also contributed to organizing the program.",
            "🛸",
            0,
            5,
        ),
        (
            "workshop",
            "COLLEGE EVENT",
            "IT Fest 2081",
            "Himalayan Whitehouse International College",
            "2081 BS",
            "Participated in IT Fest 2081 and received a Certificate of Appreciation.",
            "💻",
            0,
            6,
        ),
        (
            "workshop",
            "COMPETITION",
            "Hult Prize On-Campus Program",
            "Himalayan Whitehouse International College",
            "2023–2024",
            "Participated in the on-campus Hult Prize program and received a certificate.",
            "🌍",
            0,
            7,
        ),
        (
            "workshop",
            "WORKSHOP",
            "Communication & Leadership Workshop",
            "Liberty College",
            "Workshop",
            "Participated in a workshop focused on communication and leadership development.",
            "🎤",
            0,
            8,
        ),
        (
            "workshop",
            "MODELLING",
            "Modelling Category Participation",
            "Nepal Students Union · College Event",
            "College Event",
            "Participated in the modelling category of an event organized by Nepal Students Union at college.",
            "✨",
            0,
            9,
        ),
        # Awards & Achievements
        (
            "award",
            "GOLD MEDAL · 2025",
            "Carrom Board Tournament",
            "College Sports Week",
            "2025",
            "Won the Gold Medal in the college Sports Week Carrom Board Tournament in 2025.",
            "🥇",
            1,
            10,
        ),
        (
            "award",
            "GOLD MEDAL · 2026",
            "Carrom Board Tournament",
            "College Sports Week",
            "2026",
            "Secured the Gold Medal again in the college Sports Week Carrom Board Tournament in 2026.",
            "🥇",
            1,
            11,
        ),
        (
            "award",
            "CERTIFICATE",
            "Certificate of Appreciation",
            "IT Fest 2081",
            "2081 BS",
            "Received a Certificate of Appreciation for active participation in IT Fest 2081.",
            "🏅",
            0,
            12,
        ),
    ]
    conn.executemany(
        """
        INSERT INTO experiences (
            section_type, badge_label, title, organization, period, description, icon, featured_on_home, sort_order
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        experiences,
    )


def get_full_portfolio(include_hidden: bool = False) -> dict[str, Any]:
    """Return structured portfolio dictionary for templates and API consumers."""
    conn = get_connection()
    try:
        prof_row = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
        profile = dict(prof_row) if prof_row else {}
        profile["hero_tags"] = _parse_json(profile.get("hero_tags_json"), [])
        profile["about_paragraphs"] = _parse_json(profile.get("about_paragraphs_json"), [])
        profile["open_to_opportunities"] = bool(profile.get("open_to_opportunities", 1))

        vis_filter = "" if include_hidden else "WHERE is_visible = 1"

        about_details = [
            dict(r)
            for r in conn.execute(
                f"SELECT * FROM about_details {vis_filter} ORDER BY sort_order ASC, id ASC"
            ).fetchall()
        ]
        interests = [
            dict(r)
            for r in conn.execute(
                f"SELECT * FROM interests {vis_filter} ORDER BY sort_order ASC, id ASC"
            ).fetchall()
        ]

        skills = []
        for r in conn.execute(
            f"SELECT * FROM skills {vis_filter} ORDER BY sort_order ASC, id ASC"
        ).fetchall():
            item = dict(r)
            item["tags"] = _parse_json(item.get("tags_json"), [])
            item["featured_on_home"] = bool(item.get("featured_on_home", 1))
            item["is_visible"] = bool(item.get("is_visible", 1))
            skills.append(item)

        projects = []
        for r in conn.execute(
            f"SELECT * FROM projects {vis_filter} ORDER BY sort_order ASC, id ASC"
        ).fetchall():
            item = dict(r)
            item["features"] = _parse_json(item.get("features_json"), [])
            item["tech_tags"] = _parse_json(item.get("tech_tags_json"), [])
            item["screenshots"] = _parse_json(item.get("screenshots_json"), [])
            item["featured_on_home"] = bool(item.get("featured_on_home", 1))
            item["is_visible"] = bool(item.get("is_visible", 1))
            projects.append(item)

        experiences = []
        for r in conn.execute(
            f"SELECT * FROM experiences {vis_filter} ORDER BY sort_order ASC, id ASC"
        ).fetchall():
            item = dict(r)
            item["featured_on_home"] = bool(item.get("featured_on_home", 1))
            item["is_visible"] = bool(item.get("is_visible", 1))
            experiences.append(item)

        return {
            "profile": profile,
            "about_details": about_details,
            "interests": interests,
            "skills": skills,
            "projects": projects,
            "experiences": experiences,
        }
    finally:
        conn.close()
