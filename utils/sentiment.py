"""
sentiment.py
------------
Helper functions for running TextBlob sentiment analysis on
supplier feedback text within the Inventory Management Dashboard.
"""

from textblob import TextBlob
import pandas as pd


def get_polarity(text: str) -> float:
    """Return polarity score (-1 to 1) for a piece of text."""
    if not isinstance(text, str) or text.strip() == "":
        return 0.0
    return TextBlob(text).sentiment.polarity


def get_subjectivity(text: str) -> float:
    """Return subjectivity score (0 to 1) for a piece of text."""
    if not isinstance(text, str) or text.strip() == "":
        return 0.0
    return TextBlob(text).sentiment.subjectivity


def classify_sentiment(polarity: float) -> str:
    """Convert a polarity score into a human-readable label."""
    if polarity > 0.1:
        return "Positive"
    elif polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"


def analyze_feedback(df: pd.DataFrame, text_column: str = "supplier_feedback") -> pd.DataFrame:
    """
    Take a DataFrame containing a text column of supplier feedback and
    append polarity, subjectivity, and sentiment label columns.
    """
    df = df.copy()
    df["polarity"] = df[text_column].apply(get_polarity)
    df["subjectivity"] = df[text_column].apply(get_subjectivity)
    df["sentiment"] = df["polarity"].apply(classify_sentiment)
    return df
