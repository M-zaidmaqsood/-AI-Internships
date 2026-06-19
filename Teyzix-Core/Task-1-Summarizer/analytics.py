# ============================================
# AI-Powered Document Summarization System
# Module: Analytics
# Author: Zaid Maqsood
# Internship: Teyzix Core - Task AI-INT-1
# ============================================

import matplotlib.pyplot as plt
from preprocessor import preprocess, get_word_frequency, get_sentences

def get_top_keywords(text, top_n=10):
    """Extract top N most important keywords"""
    clean_words = preprocess(text)
    frequency = get_word_frequency(clean_words)

    # Sort by frequency score
    sorted_words = sorted(frequency.items(), key=lambda x: x[1], reverse=True)
    top_keywords = sorted_words[:top_n]

    print("\n--- Top Keywords ---")
    for i, (word, score) in enumerate(top_keywords):
        print(f"{i+1}. {word} → {score:.2f}")

    return top_keywords


def plot_word_frequency(text, top_n=10):
    """Plot bar chart of top N word frequencies"""
    clean_words = preprocess(text)
    frequency = get_word_frequency(clean_words)

    # Get top N words
    sorted_words = sorted(frequency.items(), key=lambda x: x[1], reverse=True)
    top_words = sorted_words[:top_n]

    words = [w[0] for w in top_words]
    scores = [w[1] for w in top_words]

    # Plot
    plt.figure(figsize=(10, 5))
    plt.bar(words, scores, color="steelblue")
    plt.title("Top Word Frequencies")
    plt.xlabel("Words")
    plt.ylabel("Normalized Frequency")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def show_sentence_scores(text):
    """Show importance score of each sentence"""
    sentences = get_sentences(text)
    clean_words = preprocess(text)
    frequency = get_word_frequency(clean_words)

    print("\n--- Sentence Importance Scores ---")
    for i, sentence in enumerate(sentences):
        words = sentence.lower().split()
        score = sum(frequency.get(word, 0) for word in words)
        print(f"{i+1}. Score: {score:.2f} → {sentence}")