import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_interview_questions(candidate_info: dict, jd_info: dict) -> str:
    prompt = f"""
You are an expert technical recruiter. Generate exactly 8 targeted interview questions for this candidate.

Include:
- 3 technical questions based on their specific skills
- 2 behavioral questions (use STAR format hints)
- 2 questions that probe experience gaps vs job requirements
- 1 role-specific scenario question

Candidate Name: {candidate_info.get('name')}
Candidate Skills: {', '.join(candidate_info.get('skills', []))}
Experience: {candidate_info.get('total_years_experience')} years
Projects: {', '.join([p.get('name','') for p in candidate_info.get('projects', [])])}

Job Title: {jd_info.get('job_title')}
Required Skills: {', '.join(jd_info.get('required_skills', []))}
Required Experience: {jd_info.get('required_experience_years')} years

Format each question as:
Q1. [Technical] Your question here
Q2. [Behavioral] Your question here
etc.
"""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6
    )
    return response.choices[0].message.content.strip()


def recruiter_chat(user_message: str, candidates: list, jd_info: dict, history: list) -> tuple:
    """Multi-turn AI chat — history is list of dicts {role, content}"""

    # Build candidate context
    candidate_context = ""
    for c in candidates:
        candidate_context += f"""
Candidate: {c.get('name')} | Rank #{c.get('rank')} | Final Score: {c['scores']['final']}%
  Skills: {', '.join(c.get('skills', [])[:8])}
  Experience: {c.get('total_years_experience')} years
  Scores — Keyword: {c['scores']['keyword']}% | Semantic: {c['scores']['semantic']}% | FAISS: {c['scores']['faiss']}%
  Summary: {c.get('summary', '')}
---"""

    system_prompt = f"""You are an expert AI recruiter assistant helping hire for: {jd_info.get('job_title', 'this role')}.

You have full data on {len(candidates)} ranked candidates:
{candidate_context}

Answer recruiter questions clearly. Compare candidates, recommend shortlists, explain scores.
"""

    # Build groq messages from history (dict format)
    groq_messages = [{"role": "system", "content": system_prompt}]
    for item in history:
        if isinstance(item, dict) and "role" in item and "content" in item:
            # Skip assistant messages that are just the current exchange
            groq_messages.append({"role": item["role"], "content": item["content"]})

    groq_messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=groq_messages,
        temperature=0.5
    )

    reply = response.choices[0].message.content.strip()

    # Append in dict format for Gradio 6.x
    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": reply})

    return history, ""