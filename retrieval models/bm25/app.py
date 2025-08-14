# app.py
# Controller: BM25-based search
import os
from flask import Flask, request, render_template
from models.bm25 import BM25
from models.document_loader import load_documents
from models.query_utils import preprocess_query, build_context_snippet, highlight_matches

app = Flask(__name__)

# Load documents once at startup
doc_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "tokenized_output")
doc_path = os.path.abspath(doc_path)

documents = load_documents(doc_path)
corpus = [doc["tokens"] for doc in documents]
bm25 = BM25(corpus)

@app.route("/", methods=["GET"])
def home():
    """
    Home page for BM25 search.
    Ranking is strictly based on BM25 scores.
    """
    query = request.args.get("q", "").strip()
    page = max(1, int(request.args.get("page", 1)))
    results = []
    per_page = 5
    total_matches = 0

    if query:
        query_tokens = preprocess_query(query)
        scores = bm25.get_scores(query_tokens)
        ranked = sorted(zip(scores, documents), key=lambda x: x[0], reverse=True)

        scored_docs = [
            {
                "title": doc["title"],
                "url": doc["url"],
                "context_snippet": highlight_matches(build_context_snippet(doc["tokens"], query_tokens), query_tokens),
                "score": round(score, 3)
            }
            for score, doc in ranked if score > 0
        ]

        total_matches = len(scored_docs)
        start = (page - 1) * per_page
        end = start + per_page
        results = scored_docs[start:end]

    return render_template(
        "index.html",
        results=results,
        query=query,
        page=page,
        per_page=per_page,
        total_matches=total_matches
    )

if __name__ == "__main__":
    app.run(debug=True)
