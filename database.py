import sqlite3

DB_NAME = "messages.db"


def execute(sql, params=()):
    with sqlite3.connect(DB_NAME, timeout=10) as conn:
        cursor = conn.execute(sql, params)
        return cursor.fetchall()


def init_db():
    execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT,
            message TEXT,
            media TEXT,
            scheduled_time TEXT,
            status TEXT
        )
    """)

    execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL
        )
    """)

    execute("""
        UPDATE messages SET status='Unknown'
        WHERE status='Sending'
    """)


def add_message(phone, message, media, scheduled_time):
    execute("""
        INSERT INTO messages
        (phone, message, media, scheduled_time, status)
        VALUES (?, ?, ?, ?, 'Pending')
    """, (phone, message, media, scheduled_time))


def update_status(message_id, status):
    execute("""
        UPDATE messages SET status=?
        WHERE id=?
    """, (status, message_id))


def get_messages():
    return execute("""
        SELECT id, phone, message, scheduled_time, status
        FROM messages ORDER BY id DESC
    """)


def get_pending(now):
    return execute("""
        SELECT id, phone, message, media
        FROM messages
        WHERE status='Pending'
        AND scheduled_time <= ?
        ORDER BY scheduled_time, id
    """, (now,))