import os
from sentence_transformers import SentenceTransformer, util
from groq import Groq
from dotenv import load_dotenv
from faiss_index import build_index, get_faiss_score

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Load once at module level
model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_keyword_score(candidate_skills: list, required_skills: list) -> float:
    """Keyword overlap: how many required skills does candidate have."""
    if not required_skills:
        return 0.0
    candidate_lower = [s.lower() for s in candidate_skills]
    matched = sum(1 for skill in required_skills if skill.lower() in candidate_lower)
    return round((matched / len(required_skills)) * 100, 2)


def calculate_semantic_score(resume_text: str, jd_text: str) -> float:
    """Semantic similarity between resume and JD using Sentence Transformers."""
    embeddings = model.encode([resume_text, jd_text], convert_to_tensor=True)
    score = util.cos_sim(embeddings[0], embeddings[1]).item()
    return round(score * 100, 2)


def calculate_experience_score(candidate_years: float, required_years: float) -> float:
    """Score based on years of experience match."""
    if required_years == 0:
        return 100.0
    if candidate_years >= required_years:
        return 100.0
    return round((candidate_years / required_years) * 100, 2)


def calculate_final_score(keyword: float, semantic: float, experience: float, faiss: float) -> float:
    """
    Weighted final score:
    - Semantic similarity: 35%
    - FAISS vector search: 25%
    - Keyword match:       25%
    - Experience:          15%
    """
    return round(
        (semantic   * 0.35) +
        (faiss      * 0.25) +
        (keyword    * 0.25) +
        (experience * 0.15),
        2
    )


def generate_candidate_summary(candidate: dict, jd_info: dict, scores: dict) -> str:
    """Groq generates a short recruiter-friendly candidate summary."""
    prompt = f"""
You are an AI recruiter assistant. Write a concise 3-sentence candidate summary.
Mention: overall suitability, top matching strengths, and one key gap if any.
Be specific and professional.

Candidate Name: {candidate.get('name')}
Candidate Skills: {', '.join(candidate.get('skills', []))}
Experience: {candidate.get('total_years_experience')} years
Keyword Score: {scores['keyword']}%
Semantic Score: {scores['semantic']}%
FAISS Score: {scores['faiss']}%
Final Score: {scores['final']}%

Job Title: {jd_info.get('job_title')}
Required Skills: {', '.join(jd_info.get('required_skills', []))}
"""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )
    return response.choices[0].message.content.strip()


def rank_candidates(candidates: list, jd_info: dict, jd_text: str) -> list:
    """
    Main ranking function:
    1. Builds FAISS index from all resumes
    2. Scores each candidate on 4 dimensions
    3. Generates AI summary per candidate
    4. Returns sorted ranked list
    """

    # Step 1: Build FAISS index from all resumes
    build_index(candidates)

    results = []

    for candidate in candidates:
        # Step 2: Calculate all scores
        keyword_score = calculate_keyword_score(
            candidate.get("skills", []),
            jd_info.get("required_skills", [])
        )
        semantic_score = calculate_semantic_score(
            candidate.get("raw_text", ""),
            jd_text
        )
        experience_score = calculate_experience_score(
            float(candidate.get("total_years_experience", 0)),
            float(jd_info.get("required_experience_years", 0))
        )
        faiss_score = get_faiss_score(
            candidate.get("name", ""),
            jd_text,
            candidates
        )
        final_score = calculate_final_score(
            keyword_score, semantic_score, experience_score, faiss_score
        )

        scores = {
            "keyword":    keyword_score,
            "semantic":   semantic_score,
            "experience": experience_score,
            "faiss":      faiss_score,
            "final":      final_score
        }

        # Step 3: Generate AI summary
        summary = generate_candidate_summary(candidate, jd_info, scores)

        results.append({
            **candidate,
            "scores": scores,
            "summary": summary
        })

    # Step 4: Sort by final score
    results.sort(key=lambda x: x["scores"]["final"], reverse=True)

    # Step 5: Assign ranks
    for i, r in enumerate(results):
        r["rank"] = i + 1

    return results