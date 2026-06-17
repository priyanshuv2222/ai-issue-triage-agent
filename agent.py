"""
agent.py

End-to-end GitHub issue triage agent.
"""

import sys
import sqlite3

from fetch_issue import fetch_issue
from classify_issue import classify_issue
from act_on_issue import act_on_issue
from log_action import initialize_database, log_issue_action
from slack_alert import send_slack_alert

DB_NAME = "agent_log.db"


def already_processed(issue_number: int) -> bool:
    """
    Check whether an issue has already been processed.
    """

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM issue_actions WHERE issue_number = ?",
        (issue_number,)
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count > 0


def run_agent(issue_number: int):
    """
    Run the complete issue triage workflow.
    """

    initialize_database()

    if already_processed(issue_number):
        print(f"Issue #{issue_number} has already been processed.")
        return

    print(f"Fetching Issue #{issue_number}...")

    issue = fetch_issue(issue_number)

    print("Classifying issue...")

    classification = classify_issue(
        issue["title"],
        issue["body"]
    )

    print("Applying labels and posting comment...")

    act_on_issue(
        issue_number=issue["number"],
        labels=classification["labels"],
        comment=classification["draft_reply"]
    )

    if classification["severity"].lower() == "high":
        print("Sending Slack notification...")

        send_slack_alert(
            issue_number=issue["number"],
            issue_title=issue["title"],
            issue_url=issue["url"],
            severity=classification["severity"],
            labels=classification["labels"]
        )

    print("Logging action...")

    log_issue_action(
        issue_number=issue["number"],
        issue_title=issue["title"],
        issue_type=classification["issue_type"],
        severity=classification["severity"],
        labels=classification["labels"]
    )

    print(f"Issue #{issue_number} processed successfully.")


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python agent.py <issue_number>")
        sys.exit(1)

    issue_number = int(sys.argv[1])

    run_agent(issue_number)