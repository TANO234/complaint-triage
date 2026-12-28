from datetime import datetime
from pathlib import Path
import sqlite3

DB = Path.home() / "complaint-data" / "reviews.db"


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY, created_at TEXT, complaint TEXT,
        ai_category TEXT, confidence REAL, urgent INTEGER, status TEXT,
        final_category TEXT, reply TEXT, reviewed_at TEXT)""")
    return db


def now():
    return datetime.now().isoformat(timespec="seconds")


def run(sql, values=()):
    db = connect()
    try:
        with db:
            return [dict(row) for row in db.execute(sql, values)]
    finally:
        db.close()


def add_review(r):
    run("""INSERT INTO reviews (created_at, complaint, ai_category, confidence, urgent, status)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (now(), r["complaint"], r["category"], r["confidence"], int(r["urgent"]), r["status"]))


def waiting():
    return run("SELECT * FROM reviews WHERE reviewed_at IS NULL ORDER BY urgent DESC, id")


def reviewed():
    return run("SELECT * FROM reviews WHERE reviewed_at IS NOT NULL ORDER BY reviewed_at DESC")


def save_decision(review_id, category, reply):
    run("""UPDATE reviews SET final_category = ?, reply = ?, reviewed_at = ?, status = 'Reviewed'
           WHERE id = ? AND reviewed_at IS NULL""", (category, reply, now(), review_id))
