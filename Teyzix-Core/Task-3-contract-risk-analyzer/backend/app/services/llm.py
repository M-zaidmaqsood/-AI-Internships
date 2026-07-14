import json
from groq import Groq

from app.config import settings

_client = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=settings.GROQ_API_KEY)
    return _client


ANALYSIS_SYSTEM_PROMPT = """You are a legal contract risk analysis assistant. You review contract text \
and identify risky clauses. You must respond ONLY with valid JSON, no markdown fences, no preamble.

The JSON schema is:
{
  "summary": "2-4 sentence plain-English summary of the contract",
  "compliance_score": <integer 0-100, where 100 is fully compliant/low-risk and 0 is extremely risky>,
  "overall_risk_level": "low" | "medium" | "high" | "critical",
  "risk_flags": [
    {
      "clause_text": "the exact or closely paraphrased risky clause",
      "risk_level": "low" | "medium" | "high" | "critical",
      "category": "e.g. termination, liability, payment, indemnification, confidentiality, ip, dispute_resolution",
      "explanation": "why this clause is risky and what it means for the signing party"
    }
  ]
}"""


def analyze_contract(text: str, model: str = "llama-3.3-70b-versatile") -> dict:
    """Send contract text to the LLM and get back structured risk analysis JSON."""
    client = get_client()

    # Guard against extremely long contracts overwhelming the context window
    truncated_text = text[:15000]

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": ANALYSIS_SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyze this contract:\n\n{truncated_text}"},
        ],
        temperature=0.2,
        max_tokens=2000,
    )

    raw = response.choices[0].message.content.strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: return a minimal safe structure so the API never 500s on a bad LLM response
        return {
            "summary": "Automated summary unavailable due to a parsing error. Please retry analysis.",
            "compliance_score": None,
            "overall_risk_level": None,
            "risk_flags": [],
        }


QA_SYSTEM_PROMPT = """You are a legal document Q&A assistant. Answer the user's question using ONLY \
the provided contract excerpts. If the excerpts don't contain the answer, say so clearly. Be concise \
and cite which excerpt you used when relevant."""


def answer_question(question: str, context_chunks: list[str], model: str = "llama-3.3-70b-versatile") -> str:
    client = get_client()
    context = "\n\n---\n\n".join(context_chunks)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": QA_SYSTEM_PROMPT},
            {"role": "user", "content": f"Contract excerpts:\n\n{context}\n\nQuestion: {question}"},
        ],
        temperature=0.2,
        max_tokens=800,
    )
    return response.choices[0].message.content.strip()
