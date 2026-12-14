
from flask import Flask, render_template, request, jsonify
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("campusconnect.db")


# Initial sample events: inserted only when the database is empty.
SAMPLE_EVENTS = [
    {
        "title": "Python Study Jam",
        "category": "Workshop",
        "date": "2027-01-18",
        "time": "10:00 AM",
        "venue": "Computer Lab 2",
        "description": "A beginner-friendly, hands-on Python session."
    },
    {
        "title": "Build with AI",
        "category": "Workshop",
        "date": "2027-01-24",
        "time": "11:00 AM",
        "venue": "Seminar Hall",
        "description": "Explore practical AI tools and build a small demo."
    },
    {
        "title": "Campus Hack Night",
        "category": "Hackathon",
        "date": "2027-02-02",
        "time": "09:00 AM",
        "venue": "Innovation Lab",
        "description": "Team up, solve a problem, and present your prototype."
    },
    {
        "title": "Tech Community Meetup",
        "category": "Meetup",
        "date": "2027-02-10",
        "time": "02:00 PM",
        "venue": "Auditorium",
        "description": "Meet fellow developers and share what you're learning."
    }
]


RESOURCES = [
    {
        "title": "Python",
        "description": "Start with Python fundamentals and practice.",
        "url": "https://docs.python.org/3/tutorial/"
    },
    {
        "title": "Git & GitHub",
        "description": "Learn version control and collaboration.",
        "url": "https://docs.github.com/en/get-started"
    },
    {
        "title": "Web Development",
        "description": "Explore HTML, CSS and JavaScript.",
        "url": "https://developer.mozilla.org/en-US/docs/Learn"
    },
    {
        "title": "Google for Developers",
        "description": "Explore developer tools, guides and learning paths.",
        "url": "https://developers.google.com/"
    }
]


# DATABASE CONNECTION
def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# DATABASE INITIALIZATION
def init_db():
    with get_db() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                venue TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (event_id) REFERENCES events(id)
            )
        """)

        count = db.execute(
            "SELECT COUNT(*) FROM events"
        ).fetchone()[0]

        # Insert sample events only once.
        if count == 0:
            db.executemany("""
                INSERT INTO events
                (title, category, date, time, venue, description)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                (
                    event["title"],
                    event["category"],
                    event["date"],
                    event["time"],
                    event["venue"],
                    event["description"]
                )
                for event in SAMPLE_EVENTS
            ])


# GET ALL EVENTS FROM DATABASE
def get_events():
    with get_db() as db:
        rows = db.execute("""
            SELECT id, title, category, date, time, venue, description
            FROM events
            ORDER BY date ASC, id ASC
        """).fetchall()

        return [dict(row) for row in rows]


# GET ONE EVENT
def get_event(event_id):
    with get_db() as db:
        row = db.execute("""
            SELECT id, title, category, date, time, venue, description
            FROM events
            WHERE id = ?
        """, (event_id,)).fetchone()

        return dict(row) if row else None


# HOME PAGE
@app.route("/")
def home():
    return render_template(
        "index.html",
        events=get_events(),
        resources=RESOURCES
    )


# EVENT REGISTRATION
@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    event_id = data.get("event_id")
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()

    if not event_id or not name or not email or "@" not in email:
        return jsonify({
            "ok": False,
            "message": "Please enter your name and a valid email."
        }), 400

    try:
        event_id = int(event_id)
    except (TypeError, ValueError):
        return jsonify({
            "ok": False,
            "message": "Invalid event selection."
        }), 400

    if not get_event(event_id):
        return jsonify({
            "ok": False,
            "message": "That event could not be found."
        }), 404

    with get_db() as db:
        db.execute("""
            INSERT INTO registrations (event_id, name, email)
            VALUES (?, ?, ?)
        """, (event_id, name, email))

    return jsonify({
        "ok": True,
        "message": "Registration saved successfully. Thank you!"
    })


# CHATBOT EVENT LOOKUP
def find_event(question):
    for event in get_events():
        if event["title"].lower() in question:
            return event
    return None


# CAMPUS GUIDE CHATBOT
@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}
    question = str(data.get("message", "")).strip().lower()

    if not question:
        return jsonify({
            "reply": "Hi! I'm your CampusConnect Guide. Ask me about events, registration or learning resources."
        })

    events = get_events()

    # 1. Registration enquiries
    if any(word in question for word in [
        "register", "registration", "sign up",
        "signup", "enroll", "enrol", "book a spot"
    ]):
        reply = (
            "🎟️ EVENT REGISTRATION GUIDE\n\n"
            "1. Open the Upcoming Events section.\n"
            "2. Choose an event.\n"
            "3. Click Register.\n"
            "4. Enter your name and email address.\n"
            "5. Submit your registration.\n\n"
            "Your registration will be saved in the SQLite database. "
            "This prototype does not send email confirmations."
        )

    # 2. Particular event enquiries
    elif find_event(question):
        event = find_event(question)

        reply = (
            f"📌 {event['title']}\n\n"
            f"Category: {event['category']}\n"
            f"Date: {event['date']}\n"
            f"Time: {event['time']}\n"
            f"Venue: {event['venue']}\n\n"
            f"About this event:\n{event['description']}\n\n"
            "Find this event on the website and click Register."
        )

    # 3. General event enquiries
    elif any(word in question for word in [
        "event", "workshop", "hackathon",
        "meetup", "upcoming", "schedule"
    ]):
        if events:
            details = "\n\n".join([
                f"• {event['title']}\n"
                f"Category: {event['category']}\n"
                f"Date: {event['date']} | Time: {event['time']}\n"
                f"Venue: {event['venue']}"
                for event in events
            ])

            reply = (
                "📅 UPCOMING CAMPUS EVENTS\n\n"
                f"{details}\n\n"
                "Choose an event on the website to register."
            )
        else:
            reply = "There are currently no events listed."

    # 4. Learning resources
    elif any(word in question for word in [
        "learn", "learning", "resource",
        "roadmap", "tutorial", "study"
    ]):
        details = "\n\n".join([
            f"📚 {item['title']}\n"
            f"{item['description']}\n"
            f"Explore: {item['url']}"
            for item in RESOURCES
        ])

        reply = (
            "🚀 CAMPUSCONNECT LEARNING HUB\n\n"
            f"{details}\n\n"
            "Choose a topic and start practising!"
        )

    # 5. Community
    elif any(word in question for word in [
        "community", "connect", "collaborate",
        "students", "developer", "team"
    ]):
        reply = (
            "🌐 WELCOME TO CAMPUSCONNECT!\n\n"
            "Discover technology events, learn new skills, "
            "connect with students and collaborate on projects."
        )

    # 6. About
    elif any(word in question for word in [
        "about", "campusconnect", "platform",
        "purpose", "features"
    ]):
        reply = (
            "💜 ABOUT CAMPUSCONNECT\n\n"
            "CampusConnect is a student-focused platform "
            "for discovering technology events, exploring "
            "learning resources and connecting with a campus "
            "tech community.\n\n"
            "Built using Python, Flask, SQLite, HTML, CSS and JavaScript."
        )

    # 7. Greetings
    elif any(word in question.split() for word in [
        "hi", "hello", "hey"
    ]):
        reply = (
            "Hello! 👋 Welcome to CampusConnect!\n\n"
            "Ask me about upcoming events, registration, "
            "learning resources or our community."
        )

    # 8. Help and fallback
    elif any(word in question for word in [
        "help", "support", "contact", "organizer"
    ]):
        reply = (
            "🤝 HOW CAN I HELP?\n\n"
            "I can help you find events, understand event details, "
            "register for events and explore learning resources.\n\n"
            "For official event information, contact your campus organizers."
        )

    else:
        reply = (
            "I'm not sure I understood that. 😊\n\n"
            "Try asking about:\n"
            "📅 Events and workshops\n"
            "🎟️ Event registration\n"
            "📚 Learning resources\n"
            "🌐 Student community"
        )

    return jsonify({"reply": reply})


# Initialize database when the application starts
init_db()


# START APPLICATION
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
