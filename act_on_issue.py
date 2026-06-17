"""
act_on_issue.py

Applies labels and posts a comment on a GitHub issue.
This is the "act" step of the agent.
"""

import os
from dotenv import load_dotenv
from github import Github, Auth

# Load environment variables
load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

REPO_NAME = "priyanshuv2222/ai-issue-triage-agent"


def act_on_issue(issue_number: int, labels: list, comment: str):
    """
    Apply labels and post a comment on an issue.
    """

    g = Github(auth=Auth.Token(GITHUB_TOKEN))
    repo = g.get_repo(REPO_NAME)

    issue = repo.get_issue(number=issue_number)

    # Create labels if they don't already exist
    existing_labels = {label.name for label in repo.get_labels()}

    for label in labels:
        if label not in existing_labels:
            repo.create_label(
                name=label,
                color="0E8A16"
            )

    # Apply labels
    issue.set_labels(*labels)

    # Post comment
    issue.create_comment(comment)

    return {
        "issue_number": issue.number,
        "labels_applied": labels,
        "comment_posted": True
    }


if __name__ == "__main__":

    from fetch_issue import fetch_issue
    from classify_issue import classify_issue

    issue = fetch_issue(1)

    classification = classify_issue(
        issue["title"],
        issue["body"]
    )

    result = act_on_issue(
        issue_number=issue["number"],
        labels=classification["labels"],
        comment=classification["draft_reply"]
    )

    print("Success!")
    print("Issue number:", result["issue_number"])
    print("Labels applied:", result["labels_applied"])
    print("Comment posted:", result["comment_posted"])