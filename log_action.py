"""
log_action.py

Logs agent actions to a local SQLite database.
"""

import sqlite3
from datetime import datetime, UTC

DB_NAME = "agent_log.db"


def initialize_database():
    """
    Create the database table if it doesn't exist.
    """

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issue_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_number INTEGER NOT NULL,
            issue_title TEXT NOT NULL,
            issue_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            labels TEXT NOT NULL,
            action_time TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def log_issue_action(
    issue_number: int,
    issue_title: str,
    issue_type: str,
    severity: str,
    labels: list
):
    """
    Save issue processing details.
    """

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO issue_actions (
            issue_number,
            issue_title,
            issue_type,
            severity,
            labels,
            action_time
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        issue_number,
        issue_title,
        issue_type,
        severity,
        ",".join(labels),
        datetime.now(UTC).isoformat()
    ))

    conn.commit()
    conn.close()


if __name__ == "__main__":

    initialize_database()

    log_issue_action(
        issue_number=1,
        issue_title="Login button not working on mobile",
        issue_type="bug",
        severity="high",
        labels=["mobile", "login-issue", "high-priority"]
    )

    print("Action logged successfully.")