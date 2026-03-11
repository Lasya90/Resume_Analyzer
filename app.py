import streamlit as st
import requests
import PyPDF2

# --- Groq API ---
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_TOKEN = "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"  # Replace with your actual Groq API key

HEADERS = {
    "Authorization": f"Bearer {GROQ_TOKEN}",
    "Content-Type": "application/json"
}

# --- PDF text extraction ---
def extract_text_from_pdf(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

# --- Resume analysis function ---
def analyze_resume(resume_text, job_description):
    system_prompt = (
        "You are a helpful assistant that analyzes resumes against job descriptions."
    )
    user_prompt = f"""
Please summarize the resume against the job description in a concise format with the following sections:
- Overall Impression
- Strengths
- Weaknesses
- Suggested Improvements

Resume:
{resume_text}

Job Description:
{job_description}
"""

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_completion_tokens": 1000
    }

    try:
        response = requests.post(GROQ_API_URL, headers=HEADERS, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        return f"Network/API error: {e}"
    except Exception as e:
        return f"Error processing response: {e}"

# --- Streamlit UI ---
st.set_page_config(page_title="Resume Analyzer (Groq)", layout="wide")
st.title("Resume Analyzer (Groq Version)")

resume_file = st.file_uploader("Upload Resume (PDF)", type="pdf")
job_description = st.text_area("Job Description")

if st.button("Analyze Resume"):
    if resume_file and job_description.strip() != "":
        with st.spinner("Analyzing..."):
            resume_text = extract_text_from_pdf(resume_file)
            output = analyze_resume(resume_text, job_description)
        st.success("Analysis Complete ✅")
        st.text_area("Feedback & Improvement Tips", output, height=300)
    else:
        st.error("Please upload a resume and enter the job description.")
