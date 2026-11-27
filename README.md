# Pawan Budha — Dynamic Portfolio & No-Code CMS

A full-stack dynamic portfolio built with **Python (Flask)**, **SQLite**, and a modern **Data Science & AI UI/UX** — featuring a password-protected **Admin Studio (`/admin`)** so you can add, edit, upload, and manage skills, projects, experience, awards, CV, and inbox messages without touching code.

## Quick Start (Windows)

Double-click **`start_portfolio.bat`**, or run in terminal:

```powershell
python app.py
```

If `python` is not on your PATH:

```powershell
& "C:\Users\LENOVO\AppData\Local\Python\bin\python.exe" app.py
```

Then open:
- **Portfolio:** http://127.0.0.1:5000
- **Admin Studio (No-Code CMS):** http://127.0.0.1:5000/admin

## Default Admin Login

- **Username:** `admin`
- **Password:** `pawan@admin123`

> Change your username and password anytime inside **Admin Studio → Account Settings**.

## Features

- **SQLite Backend (`instance/portfolio.db`)**: Automatically created and seeded with your existing profile, skills, projects, experiences, awards, and interests on first run.
- **No-Code Admin Studio (`/admin`)**:
  - Edit Hero & About info, upload Profile Photo & CV PDF
  - Add / Edit / Delete **Skills** (tags chip editor, icon picker, proficiency bar)
  - Add / Edit / Delete **Projects** (metrics, features list, tech tags, screenshot upload)
  - Add / Edit / Delete **Leadership, Workshops & Awards**
  - View, mark read/unread, and delete **Contact Form Inbox** messages
- **Upgraded UI/UX**: Dark & Light themes, top scroll progress bar, animated regression scatter plot motif, interactive filters & search, screenshot lightbox, one-click email copy, and responsive mobile navigation.
