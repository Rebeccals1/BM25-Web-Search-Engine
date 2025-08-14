# models/query_utils.py
# Utilities for processing queries and building highlighted snippets

import re
from nltk.stem import PorterStemmer

stemmer = PorterStemmer()

def preprocess_query(query):
    """
    Lowercase, strip, split, and stem the query tokens.
    """
    tokens = query.lower().strip().split()
    stemmed_tokens = [stemmer.stem(token) for token in tokens]
    return stemmed_tokens

def highlight_matches(snippet, query_tokens):
    """
    Highlights matched query tokens inside a snippet.
    """
    pattern = r'\b(?:' + '|'.join(re.escape(token) for token in set(query_tokens)) + r')\b'
    return re.sub(pattern, lambda m: f'<strong>{m.group(0)}</strong>', snippet, flags=re.IGNORECASE)

def build_context_snippet(doc_tokens, query_tokens, window_size=10):
    """
    Build a snippet around the first occurrence of a query token.
    Shows a window around the first match.
    """
    query_set = set(query_tokens)
    for idx, token in enumerate(doc_tokens):
        if token in query_set:
            start = max(0, idx - window_size)
            end = min(len(doc_tokens), idx + window_size + 1)
            snippet_tokens = doc_tokens[start:end]
            snippet = " ".join(snippet_tokens)
            return snippet
    return " ".join(doc_tokens[:2 * window_size])  # fallback if no match
