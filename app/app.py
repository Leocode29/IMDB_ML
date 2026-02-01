import os
import pandas as pd
import streamlit as st
import requests

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="IMDb Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 IMDb Movie Recommendation System")
st.caption("Describe a story • Get instant recommendations")


# ============================================================
# PATH CONFIG
# ============================================================

BASE_DIR = os.getcwd()  # Run streamlit from IMDB_ML root
DATA_PATH = os.path.join(
    BASE_DIR, "data", "processed", "imdb_movies_2024_clean.csv"
)


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

df = load_data()


# ============================================================
# TF-IDF MODEL
# ============================================================

@st.cache_resource
def build_model(text_data):
    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2)
    )
    matrix = vectorizer.fit_transform(text_data)
    return vectorizer, matrix

tfidf, tfidf_matrix = build_model(df["clean_storyline"])


# ============================================================
# OMDb POSTER SUPPORT
# ============================================================

OMDB_API_KEY = "7e6003e7"  # free key with limited usage

def extract_imdb_id(url):
    return url.split("/title/")[1].split("/")[0]

@st.cache_data
def fetch_poster(imdb_id):
    url = f"http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_API_KEY}"
    data = requests.get(url).json()
    return data.get("Poster")


# ============================================================
# STORYLINE → RECOMMENDATIONS
# ============================================================

def recommend_from_query(query, top_n=5):
    query_vec = tfidf.transform([query])
    scores = cosine_similarity(query_vec, tfidf_matrix)[0]

    top_indices = scores.argsort()[::-1][:top_n]

    result = df.iloc[top_indices][
        ["movie_name", "movie_url"]
    ].reset_index(drop=True)

    result["similarity_score"] = scores[top_indices].round(3)
    return result


# ============================================================
# UI
# ============================================================

st.subheader("🔍 Describe the story you want")

query = st.text_input(label="Your Storyline Description",
                      placeholder="eg: haunted house with family drama, time travel romance",
                      label_visibility="collapsed"
                      )

get_recs = st.button("🎬 Get Recommendations")

# ============================================================
# DISPLAY RESULTS
# ============================================================

def render_movie_row(recommendations, movies_per_row=5):
    cols = st.columns(movies_per_row)

    for idx, row in recommendations.iterrows():
        with cols[idx]:
            imdb_id = extract_imdb_id(row["movie_url"])
            poster = fetch_poster(imdb_id)

            if poster and poster != "N/A":
                st.image(poster, width=180)
            else:
                st.write("🎞️ No poster")

            st.markdown(f"**{row['movie_name']}**")

            # ✅ SHOW SCORE
            st.caption(f"⭐ Similarity: {row['similarity_score']}")
            st.caption(f"Match score: {int(row['similarity_score']*100)}%")
            st.markdown(f"[▶ Watch Trailer]({row['movie_url']})")

if get_recs and query.strip():
    st.markdown("## 🔥 Recommended for You")

    with st.spinner("Finding the best movies for you..."):
        recs = recommend_from_query(query, top_n=5)

    render_movie_row(recs, movies_per_row=5)