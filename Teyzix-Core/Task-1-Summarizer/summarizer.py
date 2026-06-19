# ============================================
# AI-Powered Document Summarization System
# Module: Summarizer
# Author: Zaid Maqsood
# Internship: Teyzix Core - Task AI-INT-1
# ============================================

from preprocessor import get_sentences, preprocess, get_word_frequency
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

def frequency_based_summary(text, num_sentences=3):
    """Extractive summarization using word frequency scoring"""

    # Get original sentences
    sentences = get_sentences(text)

    if len(sentences) < num_sentences:
        num_sentences = len(sentences)

    # Get clean words and frequency
    clean_words = preprocess(text)
    frequency = get_word_frequency(clean_words)

    # Score each sentence
    sentence_scores = {}
    for sentence in sentences:
        words = sentence.lower().split()
        score = 0
        for word in words:
            if word in frequency:
                score += frequency[word]
        sentence_scores[sentence] = score

    # Rank and pick top N sentences
    ranked = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
    top_sentences = [s for s, score in ranked[:num_sentences]]

    # Return in original order
    summary = [s for s in sentences if s in top_sentences]
    return " ".join(summary)


def tfidf_based_summary(text, num_sentences=3):
    """Extractive summarization using TF-IDF scoring"""

    # Get original sentences
    sentences = get_sentences(text)

    if len(sentences) < num_sentences:
        num_sentences = len(sentences)

    # Apply TF-IDF
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(sentences)

    # Score each sentence by summing its TF-IDF values
    scores = np.array(tfidf_matrix.sum(axis=1)).flatten()

    # Rank and pick top N
    ranked_indices = np.argsort(scores)[::-1][:num_sentences]

    # Return in original order
    ranked_indices = sorted(ranked_indices)
    summary = [sentences[i] for i in ranked_indices]
    return " ".join(summary)