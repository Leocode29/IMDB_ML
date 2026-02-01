import os
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# PATH CONFIG
# ============================================================

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
DATA_PATH = os.path.join(
    BASE_DIR, "data", "processed", "imdb_movies_2024_clean.csv"
)


# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("📥 Loaded data shape:", df.shape)


# ============================================================
# TF-IDF VECTORIZATION (CLEAN STORYLINE)
# ============================================================

tfidf = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2)
)

tfidf_matrix = tfidf.fit_transform(df["clean_storyline"])

print("🧮 TF-IDF matrix shape:", tfidf_matrix.shape)


# ============================================================
# STORYLINE-BASED RECOMMENDATION
# ============================================================

def recommend_from_story(query: str, top_n: int = 5) -> pd.DataFrame:
    """
    Recommend movies based on semantic similarity
    between user query and cleaned storylines.
    """

    if not query or not query.strip():
        raise ValueError("Query text must not be empty")

    # Convert query text into TF-IDF vector
    query_vector = tfidf.transform([query])

    # Compute cosine similarity with all movies
    similarity_scores = cosine_similarity(
        query_vector, tfidf_matrix
    )[0]

    # Get top-N indices
    top_indices = similarity_scores.argsort()[::-1][:top_n]

    # Prepare result
    recommendations = df.iloc[top_indices][
        ["movie_name", "movie_url"]
    ].copy()

    recommendations["similarity_score"] = (
        similarity_scores[top_indices].round(3)
    )

    return recommendations.reset_index(drop=True)


# ============================================================
# TEST BLOCK (STORY QUERY — NOT MOVIE TITLE)
# ============================================================

if __name__ == "__main__":
    test_query = "emotional drama involving family relationships and loss"

    print(f"\n🔍 Query: {test_query}\n")
    print(recommend_from_story(test_query, top_n=5))