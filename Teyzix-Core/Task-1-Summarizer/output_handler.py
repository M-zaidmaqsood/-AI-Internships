# ============================================
# AI-Powered Document Summarization System
# Module: Output Handler
# Author: Zaid Maqsood
# Internship: Teyzix Core - Task AI-INT-1
# ============================================

import os
from fpdf import FPDF

def print_summary(original_text, summary):
    """Display original vs summarized text"""
    original_words = len(original_text.split())
    summary_words = len(summary.split())
    reduction = round(((original_words - summary_words) / original_words) * 100, 2)

    print("\n" + "="*50)
    print("ORIGINAL TEXT")
    print("="*50)
    print(original_text)

    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)
    print(summary)

    print("\n" + "="*50)
    print(f"Original Word Count  : {original_words}")
    print(f"Summary Word Count   : {summary_words}")
    print(f"Reduction            : {reduction}%")
    print("="*50)


def export_to_txt(summary, filename="summary_output.txt"):
    """Export summary to a .txt file"""
    output_path = os.path.join("sample_docs", filename)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("AI-POWERED DOCUMENT SUMMARIZATION SYSTEM\n")
        f.write("Teyzix Core Internship - Task AI-INT-1\n")
        f.write("Author: Zaid Maqsood\n")
        f.write("="*50 + "\n\n")
        f.write("SUMMARY:\n\n")
        f.write(summary)
    print(f"\nSummary exported to: {output_path}")


def export_to_pdf(summary, filename="summary_output.pdf"):
    """Export summary to a .pdf file"""
    output_path = os.path.join("sample_docs", filename)
    pdf = FPDF()
    pdf.add_page()

    # Title
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, "AI-Powered Document Summarization System", ln=True, align="C")

    # Subtitle
    pdf.set_font("Arial", "I", 11)
    pdf.cell(200, 8, "Teyzix Core Internship - Task AI-INT-1", ln=True, align="C")
    pdf.cell(200, 8, "Author: Zaid Maqsood", ln=True, align="C")
    pdf.ln(5)

    # Divider
    pdf.set_font("Arial", "B", 12)
    pdf.cell(200, 8, "="*50, ln=True)
    pdf.ln(3)

    # Summary content
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 8, summary)

    pdf.output(output_path)
    print(f"\nSummary exported to: {output_path}")