"""
fetch_issue.py
Fetches a GitHub issue's title and body using PyGithub.

This is the "perceive" step of the agent: given an issue number,
retrieve its details from the repo.
"""

import os
from dotenv import load_dotenv
from github import Github, Auth

# Load environment variables from .env
load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
REPO_NAME = "priyanshuv2222/ai-issue-triage-agent"  # change if needed


def fetch_issue(issue_number: int):
    """
    Fetch an issue by number and return its title and body.
    """
    g = Github(auth=Auth.Token(GITHUB_TOKEN))
    repo = g.get_repo(REPO_NAME)
    issue = repo.get_issue(number=issue_number)

    return {
        "number": issue.number,
        "title": issue.title,
        "body": issue.body or "",
        "url": issue.html_url,
    }


if __name__ == "__main__":
    # Quick manual test: change this number to an issue you've created
    issue_number = 1
    result = fetch_issue(issue_number)

    print(f"Issue #{result['number']}: {result['title']}")
    print(f"URL: {result['url']}")
    print("---")
    print(result["body"])