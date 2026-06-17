"""
classify_issue.py
Sends an issue's title and body to the Groq API (Llama 3) and asks it
to classify the issue.

This is the "think" step of the agent: given raw issue data, produce
a structured classification (type, severity, labels, draft reply).
"""

import os
import json
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# The Groq model we'll use. If this stops working, check
# https://console.groq.com/docs/models for current model names.
MODEL_NAME = "llama-3.3-70b-versatile"


def classify_issue(title: str, body: str) -> dict:
    """
    Send the issue title/body to Groq and return a dict with:
    - issue_type: "bug", "feature", or "question"
    - severity: "low", "medium", or "high"
    - labels: list of suggested label strings
    - draft_reply: a short draft comment to post on the issue
    """
    client = Groq(api_key=GROQ_API_KEY)

    # This prompt tells the model exactly what to do and what format
    # to respond in. We ask for JSON only, so it's easy to parse.
    prompt = f"""You are an assistant that triages GitHub issues for a software project.

Given the issue title and body below, respond with ONLY a JSON object
(no extra text, no markdown formatting, no code fences) with these exact keys:

- "issue_type": one of "bug", "feature", or "question"
- "severity": one of "low", "medium", or "high"
- "labels": a list of 1-3 short label strings suitable for GitHub
  (e.g. ["bug", "mobile", "high-priority"])
- "draft_reply": a short, friendly comment (2-4 sentences) acknowledging
  the issue and suggesting next steps. Sound like a helpful maintainer.

Issue Title: {title}

Issue Body:
{body}

Respond with ONLY the JSON object."""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
    )

    raw_text = response.choices[0].message.content.strip()

    # The model should return pure JSON, but sometimes it wraps it in
    # ```json ... ``` code fences. We strip those off if present.
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError:
        print("WARNING: Could not parse JSON from model response.")
        print("Raw response was:")
        print(raw_text)
        raise

    return result


if __name__ == "__main__":
    # Quick manual test using the same issue we fetched before.
    from fetch_issue import fetch_issue

    issue = fetch_issue(1)
    print(f"Classifying Issue #{issue['number']}: {issue['title']}")
    print("---")

    classification = classify_issue(issue["title"], issue["body"])

    print("Issue type:", classification["issue_type"])
    print("Severity:", classification["severity"])
    print("Labels:", classification["labels"])
    print("Draft reply:", classification["draft_reply"])