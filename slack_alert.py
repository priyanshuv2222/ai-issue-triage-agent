"""
slack_alert.py

Sends notifications to Slack using an incoming webhook.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")


def send_slack_alert(
    issue_number: int,
    issue_title: str,
    issue_url: str,
    severity: str,
    labels: list
):
    """
    Send a Slack alert for high-priority issues.
    """

    if not SLACK_WEBHOOK_URL:
        print("Slack webhook URL not configured.")
        return

    message = {
        "text": (
            f"🚨 *High Priority Issue Detected*\n\n"
            f"*Issue:* #{issue_number} - {issue_title}\n"
            f"*Severity:* {severity.upper()}\n"
            f"*Labels:* {', '.join(labels)}\n"
            f"*URL:* {issue_url}"
        )
    }

    response = requests.post(
        SLACK_WEBHOOK_URL,
        json=message,
        timeout=10
    )

    response.raise_for_status()

    print("Slack notification sent successfully.")


if __name__ == "__main__":

    send_slack_alert(
        issue_number=1,
        issue_title="Login button not working on mobile",
        issue_url="https://github.com/priyanshuv2222/ai-issue-triage-agent/issues/1",
        severity="high",
        labels=["mobile", "login-issue", "high-priority"]
    )