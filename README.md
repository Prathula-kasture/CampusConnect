# CampusConnect

A responsive student tech-community web app prototype built with **Python, Flask, SQLite, HTML, CSS and JavaScript**.

## Features

- Browse sample student tech events.
- Filter events by category.
- Register for an event; registrations are stored in a local SQLite database.
- Explore curated links for Python, GitHub, web development and Google developer resources.
- Ask the Campus Guide demo FAQ assistant common questions.
- Responsive layout for desktop and mobile screens.

## 🌐 Live Demo

**Explore CampusConnect:** https://campusconnect-npl7.onrender.com/

## Run locally

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt:
   ```bat
   .venv\Scripts\activate.bat
   ```

4. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open http://127.0.0.1:5000 in your browser.

The database `campusconnect.db` is created locally when the app starts. Do not upload it to GitHub.

## Important project notes

- Event entries are **sample/demo data**, not confirmed campus events. Replace them with verified information before presenting the site as an active campus service.
- The Campus Guide is a **rule-based FAQ demo**, not a generative AI chatbot. It works without an API key.
- Registrations are stored only in the local SQLite database on the computer running Flask. This is a learning prototype, not a production registration service.
- Before real deployment, add appropriate privacy notices, secure data handling, spam protection, database hosting/backups, and verified organizer contact information.

## Tech stack

Python · Flask · SQLite · HTML5 · CSS3 · JavaScript · Git/GitHub

## Future improvements

- Admin dashboard to create and manage events.
- Student authentication.
- Cloud database and deployment.
- Real AI-powered campus FAQ assistant.
- Email confirmations and event reminders.

## Author

Prathula-Kasture-Student project prototype — built to explore full-stack web development and developer-community tools.
