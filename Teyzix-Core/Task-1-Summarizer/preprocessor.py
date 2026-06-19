# ============================================
# AI-Powered Document Summarization System
# Module: Preprocessor
# Author: Zaid Maqsood
# Internship: Teyzix Core - Task AI-INT-1
# ============================================

import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
import string

def get_sentences(text):
    """Split text into original sentences"""
    sentences = sent_tokenize(text)
    return sentences


def preprocess(text):
    """Clean and tokenize text for scoring"""
    # Lowercase
    text_lower = text.lower()

    # Tokenize into words
    words = word_tokenize(text_lower)

    # Remove stopwords and punctuation
    stop_words = set(stopwords.words("english"))
    clean_words = [
        word for word in words
        if word not in stop_words
        and word not in string.punctuation
        and word.isalpha()
    ]

    return clean_words


def get_word_frequency(clean_words):
    """Count frequency of each word"""
    frequency = {}
    for word in clean_words:
        if word in frequency:
            frequency[word] += 1
        else:
            frequency[word] = 1

    # Normalize by dividing by max frequency
    max_freq = max(frequency.values())
    for word in frequency:
        frequency[word] = frequency[word] / max_freq

    return frequency