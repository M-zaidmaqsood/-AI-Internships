import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def analyze_job_description(jd_text: str) -> dict:
    """Use Groq to extract structured requirements from a job description."""

    prompt = f"""
Analyze this job description and return ONLY valid JSON.
No explanation, no markdown, no code blocks. Just raw JSON.

Return exactly this structure:
{{
  "job_title": "string",
  "required_skills": ["skill1", "skill2"],
  "preferred_skills": ["skill1", "skill2"],
  "required_experience_years": 0,
  "education_requirement": "string",
  "key_responsibilities": ["resp1", "resp2"],
  "keywords": ["keyword1", "keyword2"]
}}

Job Description:
{jd_text}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    raw = response.choices[0].message.content.strip()

    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "job_title": "Unknown",
            "required_skills": [],
            "preferred_skills": [],
            "required_experience_years": 0,
            "education_requirement": "",
            "key_responsibilities": [],
            "keywords": [],
            "parse_error": raw
        }