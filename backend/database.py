"""SQLite persistence layer for AI Chat Studio."""

import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent / "chat.db"


def init_db() -> None:
    """Initialize SQLite messages table if it does not exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def load_messages() -> list[dict]:
    """Load all persisted chat messages ordered chronologically."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, role, content FROM messages ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()

    return [{"id": row[0], "role": row[1], "content": row[2]} for row in rows]


def save_message(role: str, content: str) -> None:
    """Persist a single user or assistant message."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (role, content) VALUES (?, ?)",
        (role, content),
    )
    conn.commit()
    conn.close()


def clear_messages() -> None:
    """Delete all stored chat history."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages")
    conn.commit()
    conn.close()
