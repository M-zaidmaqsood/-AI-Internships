import fitz  # PyMuPDF
import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract raw text from a PDF file using PyMuPDF."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text.strip()


def extract_candidate_info(resume_text: str) -> dict:
    """Use Groq LLM to extract structured candidate information."""
    
    prompt = f"""
Extract information from this resume and return ONLY valid JSON.
No explanation, no markdown, no code blocks. Just raw JSON.

Return exactly this structure:
{{
  "name": "string",
  "email": "string",
  "phone": "string",
  "skills": ["skill1", "skill2"],
  "education": [
    {{"degree": "string", "institution": "string", "year": "string"}}
  ],
  "experience": [
    {{"title": "string", "company": "string", "duration": "string", "description": "string"}}
  ],
  "certifications": ["cert1", "cert2"],
  "projects": [
    {{"name": "string", "description": "string", "technologies": ["tech1"]}}
  ],
  "total_years_experience": 0
}}

Resume Text:
{resume_text}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    raw = response.choices[0].message.content.strip()

    # Clean markdown fences if model adds them
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Return safe fallback if parsing fails
        return {
            "name": "Unknown",
            "email": "",
            "phone": "",
            "skills": [],
            "education": [],
            "experience": [],
            "certifications": [],
            "projects": [],
            "total_years_experience": 0,
            "parse_error": raw
        }


def process_resume(pdf_path: str) -> dict:
    """Full pipeline: PDF file → raw text → structured candidate info."""
    
    # Step 1: Extract text
    raw_text = extract_text_from_pdf(pdf_path)
    
    # Step 2: Extract structured info via Groq
    candidate_info = extract_candidate_info(raw_text)
    
    # Step 3: Attach metadata
    candidate_info["raw_text"] = raw_text
    candidate_info["filename"] = os.path.basename(pdf_path)
    
    return candidate_info