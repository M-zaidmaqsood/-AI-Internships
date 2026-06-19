# ============================================
# AI-Powered Document Summarization System
# Module: Input Handler
# Author: Zaid Maqsood
# Internship: Teyzix Core - Task AI-INT-1
# ============================================

import fitz  # PyMuPDF
import os

def load_from_input():
    """Accept direct text input from user"""
    print("\nEnter your text below (press Enter twice when done):")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    text = " ".join(lines)
    if len(text.strip()) == 0:
        raise ValueError("No text entered. Please try again.")
    return text


def load_from_txt(filepath):
    """Load text from a .txt file"""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    if not filepath.endswith(".txt"):
        raise ValueError("Only .txt files are supported here.")
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    if len(text.strip()) == 0:
        raise ValueError("The text file is empty.")
    return text


def load_from_pdf(filepath):
    """Load text from a .pdf file"""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    if not filepath.endswith(".pdf"):
        raise ValueError("Only .pdf files are supported here.")
    doc = fitz.open(filepath)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    if len(text.strip()) == 0:
        raise ValueError("Could not extract text from PDF.")
    return text