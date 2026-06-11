import streamlit as st
from semantic import semantic_similarity
from scoring import calculate_scores
from database import save_analysis
import pdfplumber

st.title("AI-Powered Resume Analyzer (Data Analyst)")

uploaded_resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
job_desc = st.text_area("Paste Job Description")

if uploaded_resume and job_desc:
    with pdfplumber.open(uploaded_resume) as pdf:
        resume_text = " ".join([page.extract_text() for page in pdf.pages if page.extract_text()])

    semantic_score = semantic_similarity(resume_text, job_desc)
    scores = calculate_scores(resume_text, job_desc)

    st.write("### Results")
    st.write(f"Semantic Match Score: {semantic_score:.2f}")
    st.write(f"Keyword Coverage: {scores['keyword_score']}%")
    st.write(f"Readability (Flesch): {scores['readability']}")

    save_analysis(resume_text, job_desc, semantic_score, scores)
