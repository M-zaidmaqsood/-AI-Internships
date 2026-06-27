import gradio as gr
import os
import pandas as pd

from resume_parser import process_resume
from job_analyzer import analyze_job_description
from matching_engine import rank_candidates
from ai_features import generate_interview_questions, recruiter_chat
from utils import results_to_dataframe, export_to_csv, format_candidate_card

# ── Global State ──────────────────────────────────────────────────────────────
processed_candidates = []
jd_info_global       = {}
jd_text_global       = ""
ranked_results       = []

# ── Tab 1: Upload & Process Resumes ──────────────────────────────────────────
def process_uploaded_resumes(files):
    global processed_candidates
    processed_candidates = []
    log = []

    if not files:
        return "⚠️ No files uploaded."

    for file in files:
        try:
            candidate = process_resume(file.name)
            processed_candidates.append(candidate)
            name   = candidate.get("name", "Unknown")
            skills = len(candidate.get("skills", []))
            log.append(f"✅ **{name}** — {skills} skills extracted")
        except Exception as e:
            log.append(f"❌ Error: {os.path.basename(file.name)} — {str(e)}")

    summary = f"### {len(processed_candidates)} Resume(s) Processed\n\n" + "\n\n".join(log)
    return summary


# ── Tab 2: Analyze Job Description ───────────────────────────────────────────
def analyze_jd(jd_text):
    global jd_info_global, jd_text_global

    if not jd_text.strip():
        return "⚠️ Please paste a job description."

    jd_text_global = jd_text
    jd_info_global = analyze_job_description(jd_text)

    output = f"""### ✅ Job Description Analyzed

**Job Title:** {jd_info_global.get('job_title', 'N/A')}
**Required Experience:** {jd_info_global.get('required_experience_years', 0)} years
**Education:** {jd_info_global.get('education_requirement', 'N/A')}

**Required Skills:**
{', '.join(jd_info_global.get('required_skills', []))}

**Preferred Skills:**
{', '.join(jd_info_global.get('preferred_skills', []))}

**Keywords:**
{', '.join(jd_info_global.get('keywords', []))}
"""
    return output


# ── Tab 3: Rank Candidates ────────────────────────────────────────────────────
def run_ranking():
    global ranked_results

    if not processed_candidates:
        return "⚠️ No resumes processed. Go to Tab 1 first.", None, None

    if not jd_info_global:
        return "⚠️ No job description analyzed. Go to Tab 2 first.", None, None

    try:
        ranked_results = rank_candidates(processed_candidates, jd_info_global, jd_text_global)
        df             = results_to_dataframe(ranked_results)
        csv_path       = export_to_csv(df)
        cards          = "\n\n---\n\n".join([format_candidate_card(c) for c in ranked_results])
        return cards, df, csv_path

    except Exception as e:
        return f"❌ Error during ranking: {str(e)}", None, None


# ── Tab 4: Interview Questions ────────────────────────────────────────────────
def refresh_candidates():
    if not ranked_results:
        return gr.Dropdown(choices=[], value=None)
    names = [c.get("name", "Unknown") for c in ranked_results]
    return gr.Dropdown(choices=names, value=names[0] if names else None)


def get_interview_questions(candidate_name):
    if not ranked_results:
        return "⚠️ Run ranking first (Tab 3)."
    if not candidate_name:
        return "⚠️ Please select a candidate."
    candidate = next((c for c in ranked_results if c.get("name") == candidate_name), None)
    if not candidate:
        return "⚠️ Candidate not found."
    return generate_interview_questions(candidate, jd_info_global)


# ── Tab 5: AI Recruiter Chat ──────────────────────────────────────────────────
def chat_with_ai(user_message, history):
    if not user_message.strip():
        return history, ""

    # Always start with a list
    if history is None:
        history = []

    if not ranked_results:
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": "⚠️ Please process resumes and run ranking first."})
        return history, ""

    updated_history, _ = recruiter_chat(
        user_message, ranked_results, jd_info_global, history
    )
    return updated_history, ""


# ── Build Gradio App ──────────────────────────────────────────────────────────
with gr.Blocks(title="AI Resume Screener") as app:

    gr.Markdown("""
# 🤖 AI-Powered Resume Screening & Candidate Ranking System
### Teyzix Core Internship — Task AI-2
Built with Groq LLaMA 3.1 • Sentence Transformers • FAISS • Gradio
""")

    # ── Tab 1 ──
    with gr.Tab("📄 1. Upload Resumes"):
        gr.Markdown("### Upload PDF resumes to extract candidate information")
        resume_upload  = gr.File(
            file_types=[".pdf"],
            file_count="multiple",
            label="Upload PDF Resumes"
        )
        process_btn    = gr.Button("🔍 Process Resumes", variant="primary")
        process_output = gr.Markdown()
        process_btn.click(
            process_uploaded_resumes,
            inputs=resume_upload,
            outputs=process_output
        )

    # ── Tab 2 ──
    with gr.Tab("📋 2. Job Description"):
        gr.Markdown("### Paste the job description to extract requirements")
        jd_input    = gr.Textbox(
            lines=14,
            placeholder="Paste the full job description here...",
            label="Job Description"
        )
        analyze_btn = gr.Button("🧠 Analyze JD", variant="primary")
        jd_output   = gr.Markdown()
        analyze_btn.click(analyze_jd, inputs=jd_input, outputs=jd_output)

    # ── Tab 3 ──
    with gr.Tab("🏆 3. Rankings"):
        gr.Markdown("### Rank and score all candidates against the job description")
        rank_btn    = gr.Button("⚡ Run Ranking", variant="primary")
        rank_cards  = gr.Markdown(label="Candidate Cards")
        rank_table  = gr.Dataframe(label="Scores Table")
        export_file = gr.File(label="📥 Download CSV")
        rank_btn.click(
            run_ranking,
            outputs=[rank_cards, rank_table, export_file]
        )

    # ── Tab 4 ──
    with gr.Tab("❓ 4. Interview Questions"):
        gr.Markdown("### Generate tailored interview questions for any candidate")
        refresh_btn        = gr.Button("🔄 Load Candidates")
        candidate_dropdown = gr.Dropdown(label="Select Candidate", choices=[])
        questions_btn      = gr.Button("✨ Generate Questions", variant="primary")
        questions_output   = gr.Textbox(lines=18, label="Interview Questions")
        refresh_btn.click(refresh_candidates, outputs=candidate_dropdown)
        questions_btn.click(
            get_interview_questions,
            inputs=candidate_dropdown,
            outputs=questions_output
        )

    # ── Tab 5 ──
    # ── Tab 5 ──
    with gr.Tab("💬 5. AI Recruiter Chat"):
        gr.Markdown("### Ask the AI anything about your candidates")
        chatbot   = gr.Chatbot(height=420, label="AI Recruiter Assistant")
        msg_input = gr.Textbox(
            placeholder="e.g. Who is the best candidate? Who has the most NLP experience?",
            label="Your Question"
        )
        send_btn  = gr.Button("Send 💬", variant="primary")
        send_btn.click(
            chat_with_ai,
            inputs=[msg_input, chatbot],
            outputs=[chatbot, msg_input]
        )
        msg_input.submit(
            chat_with_ai,
            inputs=[msg_input, chatbot],
            outputs=[chatbot, msg_input]
        )

if __name__ == "__main__":
    app.launch(share=False)