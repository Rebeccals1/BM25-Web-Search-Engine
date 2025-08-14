# models/document_loader.py
# Load stemmed documents and parse metadata from filenames

import os

def parse_title_and_language(base_filename):
    """
    Parse a filename to reconstruct the correct URL and detect language.
    """
    base = base_filename.replace(".txt", "")
    if "$" in base:
        url_part, lang = base.split("$", 1)
    else:
        url_part, lang = base, "Unknown"

    # Handle protocol prefix
    if url_part.startswith("https_"):
        url_part = url_part.replace("https_", "https://", 1)
    elif url_part.startswith("http_"):
        url_part = url_part.replace("http_", "http://", 1)

    # Handle wikipedia URLs specially
    wiki_pos = url_part.find("_wiki_")
    if wiki_pos != -1:
        domain_part = url_part[:wiki_pos]
        page_part = url_part[wiki_pos + len("_wiki_"):]
        domain_part = domain_part.replace("_", "/")
        title = f"{domain_part}/wiki/{page_part}"
    else:
        title = url_part.replace("_", "/")

    return title, lang

def load_documents(directory):
    """
    Load tokenized and stemmed documents from a directory.
    """
    docs = []
    for filename in os.listdir(directory):
        if filename.endswith(".txt"):
            with open(os.path.join(directory, filename), "r", encoding="utf-8") as f:
                tokens = [t.lower() for t in f.read().strip().split()]

            title, lang = parse_title_and_language(filename)

            docs.append({
                "title": title,
                "url": title,
                "language": lang,
                "filename": filename,
                "tokens": tokens,
                "snippet": " ".join(tokens[:25])  # fallback snippet
            })
    return docs
