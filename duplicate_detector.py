"""
duplicate_detector.py

Uses ChromaDB and sentence-transformers
to find similar GitHub issues.
"""

import chromadb
from sentence_transformers import SentenceTransformer

client = chromadb.PersistentClient(path="./vector_store")

collection = client.get_or_create_collection(
    name="github_issues"
)

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def add_issue(issue_number: int, title: str, body: str):

    text = f"{title}\n\n{body}"

    embedding = model.encode(text).tolist()

    collection.add(
        ids=[str(issue_number)],
        embeddings=[embedding],
        documents=[text],
        metadatas=[{"issue_number": issue_number}]
    )


def find_duplicates(
    title: str,
    body: str,
    threshold: float = 0.85
):

    text = f"{title}\n\n{body}"

    embedding = model.encode(text).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=3
    )

    duplicates = []

    if not results["ids"][0]:
        return duplicates

    for issue_id, distance in zip(
        results["ids"][0],
        results["distances"][0]
    ):

        similarity = 1 - distance

        if similarity >= threshold:
            duplicates.append({
                "issue_number": int(issue_id),
                "similarity": round(similarity, 2)
            })

    return duplicates