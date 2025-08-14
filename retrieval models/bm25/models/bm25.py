# models/bm25.py
# BM25 scoring model for ranking documents

import math
from collections import Counter, defaultdict

class BM25:
    def __init__(self, corpus, k1=1.5, b=0.75):
        """
        Initialize BM25 with corpus.
        corpus: List of tokenized documents
        """
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.N = len(corpus)  # Number of documents
        self.doc_avg = sum(len(doc) for doc in corpus) / self.N  # Average document length
        self.doc_frequency = []  # List of term frequencies per document
        self.term_doc_freq = defaultdict(int)  # Global term document frequency
        self._initialize()

    def _initialize(self):
        """
        Precompute term frequencies for each document and corpus.
        """
        for doc in self.corpus:
            freq = Counter(doc)
            self.doc_frequency.append(freq)
            for term in freq:
                self.term_doc_freq[term] += 1

    def idf(self, term):
        """
        Compute inverse document frequency for a term.
        """
        n = self.term_doc_freq.get(term, 0)
        return math.log((self.N - n + 0.5) / (n + 0.5) + 1)

    def score(self, query, index):
        """
        Compute BM25 score for a given query and document.
        """
        doc = self.corpus[index]
        freq = self.doc_frequency[index]
        doc_len = len(doc)
        score = 0
        for term in query:
            if term not in freq:
                continue
            f = freq[term]
            score += self.idf(term) * (f * (self.k1 + 1)) / (f + self.k1 * (1 - self.b + self.b * doc_len / self.doc_avg))
        return score

    def get_scores(self, query_tokens):
        """
        Compute BM25 scores for all documents.
        """
        return [self.score(query_tokens, i) for i in range(self.N)]
