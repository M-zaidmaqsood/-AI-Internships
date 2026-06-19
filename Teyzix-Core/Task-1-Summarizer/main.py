# ============================================
# AI-Powered Document Summarization System
# Main Entry Point
# Author: Zaid Maqsood
# Internship: Teyzix Core - Task AI-INT-1
# ============================================

from input_handler import load_from_input, load_from_txt, load_from_pdf
from summarizer import frequency_based_summary, tfidf_based_summary
from analytics import get_top_keywords, plot_word_frequency, show_sentence_scores
from output_handler import print_summary, export_to_txt, export_to_pdf


def get_input():
    print("\n" + "="*50)
    print("   AI DOCUMENT SUMMARIZATION SYSTEM")
    print("   Teyzix Core Internship - Zaid Maqsood")
    print("="*50)
    print("\nSelect Input Method:")
    print("1. Type text manually")
    print("2. Load from .txt file")
    print("3. Load from .pdf file")
    choice = input("\nEnter choice (1/2/3): ").strip()

    if choice == "1":
        return load_from_input()
    elif choice == "2":
        path = input("Enter .txt file path: ").strip()
        return load_from_txt(path)
    elif choice == "3":
        path = input("Enter .pdf file path: ").strip()
        return load_from_pdf(path)
    else:
        print("Invalid choice. Defaulting to manual input.")
        return load_from_input()


def get_method():
    print("\nSelect Summarization Method:")
    print("1. Frequency Based")
    print("2. TF-IDF Based")
    choice = input("\nEnter choice (1/2): ").strip()
    return choice


def get_num_sentences():
    try:
        n = int(input("\nHow many sentences in summary? (e.g. 3): ").strip())
        if n < 1:
            raise ValueError
        return n
    except ValueError:
        print("Invalid input. Defaulting to 3 sentences.")
        return 3


def get_export_choice():
    print("\nExport Summary?")
    print("1. Save as .txt")
    print("2. Save as .pdf")
    print("3. No export")
    return input("\nEnter choice (1/2/3): ").strip()


def main():
    # Step 1 - Get input
    text = get_input()

    # Step 2 - Choose method
    method = get_method()

    # Step 3 - Choose summary length
    num_sentences = get_num_sentences()

    # Step 4 - Generate summary
    if method == "1":
        summary = frequency_based_summary(text, num_sentences)
    else:
        summary = tfidf_based_summary(text, num_sentences)

    # Step 5 - Show results
    print_summary(text, summary)

    # Step 6 - Analytics
    print("\nShowing Analytics...")
    get_top_keywords(text)
    show_sentence_scores(text)
    plot_word_frequency(text)

    # Step 7 - Export
    export_choice = get_export_choice()
    if export_choice == "1":
        export_to_txt(summary)
    elif export_choice == "2":
        export_to_pdf(summary)
    else:
        print("\nNo export selected.")

    print("\n✅ Done! Thank you for using AI Summarizer.")


if __name__ == "__main__":
    main()