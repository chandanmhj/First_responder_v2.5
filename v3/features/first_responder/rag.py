"""In-memory handbook index for serverless cold starts."""
from functools import lru_cache
from sklearn.feature_extraction.text import TfidfVectorizer
from .knowledge_base import BCLS_KNOWLEDGE_BASE as entries


@lru_cache(maxsize=1)
def ensure_ready():
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words='english', sublinear_tf=True)
    matrix = vectorizer.fit_transform(
        ' '.join([e['scenario'].replace('_',' '), e['title'], *e['keywords'], e['content']])
        for e in entries)
    return vectorizer, matrix


def query_knowledge_base(user_message, n_results=5):
    vectorizer, matrix = ensure_ready()
    scores = (matrix @ vectorizer.transform([user_message]).T).toarray().ravel()
    selected = [entries[i] for i in scores.argsort()[::-1][:n_results] if scores[i] > 0]
    return '\n\n'.join(f"[Scenario: {e['scenario']} | Step {e['step']}: {e['title']}]\n{e['content']}"
                       for e in selected)
