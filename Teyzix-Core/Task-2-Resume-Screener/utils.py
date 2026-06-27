import pandas as pd
import os


def results_to_dataframe(ranked_candidates: list) -> pd.DataFrame:
    """Convert ranked candidate results into a clean DataFrame for display."""
    rows = []
    for c in ranked_candidates:
        rows.append({
            "Rank":              c.get("rank"),
            "Name":              c.get("name", "N/A"),
            "Email":             c.get("email", "N/A"),
            "Phone":             c.get("phone", "N/A"),
            "Top Skills":        ", ".join(c.get("skills", [])[:5]),
            "Experience (yrs)":  c.get("total_years_experience", 0),
            "Keyword Score":     c["scores"]["keyword"],
            "Semantic Score":    c["scores"]["semantic"],
            "FAISS Score":       c["scores"]["faiss"],
            "Experience Score":  c["scores"]["experience"],
            "Final Score":       c["scores"]["final"],
            "Summary":           c.get("summary", "")
        })
    return pd.DataFrame(rows)


def export_to_csv(df: pd.DataFrame, path: str = "results/ranked_candidates.csv") -> str:
    """Export results DataFrame to CSV and return file path."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    return path


def format_candidate_card(candidate: dict) -> str:
    """Format a single candidate as a readable text card for display."""
    scores = candidate.get("scores", {})
    skills = ", ".join(candidate.get("skills", [])[:8])
    certs  = ", ".join(candidate.get("certifications", [])) or "None"

    return f"""
👤 **{candidate.get('name', 'Unknown')}** — Rank #{candidate.get('rank')}
📧 {candidate.get('email', 'N/A')} | 📞 {candidate.get('phone', 'N/A')}

🎯 Final Score:     {scores.get('final', 0)}%
   ├─ Keyword:      {scores.get('keyword', 0)}%
   ├─ Semantic:     {scores.get('semantic', 0)}%
   ├─ FAISS:        {scores.get('faiss', 0)}%
   └─ Experience:   {scores.get('experience', 0)}%

🛠️ Skills: {skills}
📜 Certifications: {certs}
🕐 Experience: {candidate.get('total_years_experience', 0)} years

📝 Summary:
{candidate.get('summary', 'N/A')}
"""