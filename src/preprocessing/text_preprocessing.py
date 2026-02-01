import os
import re
import pandas as pd

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# download once
nltk.download("stopwords")
nltk.download("wordnet")
nltk.download("omw-1.4")


# ============================================================
# PATH CONFIG
# ============================================================

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "imdb_movies_2024_raw.csv")
CLEAN_PATH = os.path.join(BASE_DIR, "data", "processed", "imdb_movies_2024_clean.csv")


# ============================================================
# TEXT CLEANING FUNCTION
# ============================================================

stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


def clean_text(text):
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)  # remove punctuation & numbers
    words = text.split()

    words = [
        lemmatizer.lemmatize(word)
        for word in words
        if word not in stop_words and len(word) > 2
    ]

    return " ".join(words)


# ============================================================
# MAIN PREPROCESSING PIPELINE
# ============================================================

def preprocess_movies():
    df = pd.read_csv(RAW_PATH)

    print("📥 Raw data shape:", df.shape)

    df["clean_storyline"] = df["storyline"].apply(clean_text)

    # remove empty storylines
    df = df[df["clean_storyline"].str.strip() != ""]

    os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)

    print("✅ Clean data saved to:", CLEAN_PATH)
    print("📊 Clean data shape:", df.shape)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    preprocess_movies()
