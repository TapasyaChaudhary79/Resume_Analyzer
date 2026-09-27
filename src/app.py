from pathlib import Path
import os
import re
from urllib.parse import urlparse
from flask import Flask, render_template, request, session
import pdfplumber
from io import BytesIO
from PyPDF2 import PdfReader
import pytesseract
import pandas as pd
from sqlalchemy import create_engine

# Dummy imports for scoring/semantic/database (replace with your own modules)
from semantic import semantic_similarity
from scoring import calculate_scores
from database import save_analysis, ensure_database

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sql" / "resume_analyzer.db"

app = Flask(__name__)
app.secret_key = "resume-analyzer-secret-key"
engine = create_engine(f"sqlite:///{DB_PATH}")
ensure_database()

skills_list = [
    "SQL", "Python", "Pandas", "NumPy", "Tableau", "Power BI", "Excel", "DAX",
    "Statistics", "Machine Learning", "R", "Looker", "Qlik Sense", "Power Query",
    "Data Visualization", "Data Cleaning", "ETL", "A/B Testing", "Business Intelligence",
    "PostgreSQL", "MySQL", "Snowflake", "BigQuery", "Java", "C++", "C#", "JavaScript",
    "TypeScript", "React", "HTML", "CSS", "Node.js", "Angular", "Vue.js", "PHP", "Ruby",
    "Rust", "Swift", "Kotlin", ".NET", "Spring Boot", "Django", "Flask", "Git", "Docker",
    "REST APIs", "Linux",
]


def text_contains_skill(text, skill):
    return re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", str(text), re.IGNORECASE) is not None


def required_skills_for_job(job_desc):
    job_text = str(job_desc)
    required = {skill for skill in skills_list if text_contains_skill(job_text, skill)}
    role_skill_map = {
        "data analyst": ("SQL", "Python", "Pandas", "Excel", "Tableau", "Power BI", "Statistics", "Data Visualization", "Data Cleaning", "ETL"),
        "business analyst": ("SQL", "Excel", "Statistics", "Data Visualization", "Data Cleaning"),
        "data scientist": ("Python", "Pandas", "NumPy", "SQL", "Statistics", "Machine Learning", "Data Visualization"),
        "java developer": ("Java", "Spring Boot", "SQL", "REST APIs", "Git", "Docker"),
        "software developer": ("Python", "Java", "SQL", "Git", "REST APIs"),
    }
    lowered_job_text = job_text.lower()
    for role, role_skills in role_skill_map.items():
        if role in lowered_job_text:
            required.update(role_skills)
    web_development_terms = r"\bweb development\b|\bweb developer\b|\bfront[- ]end\b|\bfrontend\b|\bfull[- ]stack\b"
    if re.search(web_development_terms, job_text, re.IGNORECASE):
        required.update(("HTML", "CSS", "JavaScript"))
    return required


# ---------------- Resume Text Extraction ----------------
def extract_resume_text(uploaded_file):
    try:
        resume_bytes = BytesIO(uploaded_file.read())
        with pdfplumber.open(resume_bytes) as pdf:
            text = " ".join([page.extract_text() for page in pdf.pages if page.extract_text()])
        if text.strip():
            return text
    except Exception:
        pass

    try:
        uploaded_file.seek(0)
        reader = PdfReader(uploaded_file)
        text = " ".join([page.extract_text() for page in reader.pages if page.extract_text()])
        if text.strip():
            return text
    except Exception:
        pass

    try:
        uploaded_file.seek(0)
        resume_bytes = BytesIO(uploaded_file.read())
        with pdfplumber.open(resume_bytes) as pdf:
            ocr_text = ""
            for page in pdf.pages:
                pil_img = page.to_image(resolution=300).original
                ocr_text += pytesseract.image_to_string(pil_img)
        return ocr_text
    except Exception:
        return ""

# ---------------- Single URL Routing ----------------
@app.route("/", methods=["GET", "POST"])
def main():
    # Default page set to login
    page = request.args.get("page", "login")  
    results = None

    # Login Page
    if page == "login":
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not email or not password:
                return render_template("login.html", error="Email and password are required.")
            # TODO: validate user from DB
            session["account_email"] = email
            return render_template("index.html")
        return render_template("login.html")

    # Signup Page
    elif page == "signup":
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or not email or not password:
                return render_template("signup.html", error="Name, email, and password are required.")
            # TODO: save user in DB
            return render_template("login.html")
        return render_template("signup.html")

    # Forgot Password Page
    elif page == "forgot":
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            if not email:
                return render_template("forgot-password.html", error="Email is required.")
            # TODO: send reset email
            return render_template("login.html")
        return render_template("forgot-password.html")

    # Home (Resume Analyzer)
    elif page == "home":
        if request.method == "POST":
            resume_file = request.files["resume"]
            job_desc = request.form["jd"]
            resume_text = extract_resume_text(resume_file)

            if resume_text:
                semantic_score = semantic_similarity(resume_text, job_desc)
                scores = calculate_scores(resume_text, job_desc)

                results = {
                    "semantic_score": round(semantic_score * 100, 2),
                    "keyword_score": scores["keyword_score"],
                    "readability": scores["readability"]
                }
                session["latest_result"] = {
                    "semantic_score": results["semantic_score"],
                    "keyword_score": results["keyword_score"],
                    "readability": results["readability"],
                    "job_desc": job_desc[:500]
                }
                account_email = session.get("account_email", "guest")
                save_analysis(resume_text, job_desc, semantic_score, scores, account_email)

        return render_template("index.html", results=results)

    # Dashboard Page
    elif page == "dashboard":
        ensure_database()
        candidate_embed_url = os.getenv("POWERBI_EMBED_URL", "").strip()
        parsed_embed_url = urlparse(candidate_embed_url)
        allowed_powerbi_hosts = {"app.powerbi.com", "app.powerbi.cn", "app.powerbigov.us"}
        powerbi_embed_url = (
            candidate_embed_url
            if parsed_embed_url.scheme == "https" and parsed_embed_url.hostname in allowed_powerbi_hosts
            else None
        )
        try:
            account_email = session.get("account_email")
            if account_email:
                df = pd.read_sql(
                    "SELECT * FROM analysis WHERE account_email = ? ORDER BY id DESC",
                    engine,
                    params=(account_email,)
                )
            else:
                df = pd.DataFrame()
        except Exception:
            df = pd.DataFrame(columns=["id", "resume", "job_desc", "semantic_score", "keyword_score", "readability"])

        latest_result = session.get("latest_result")
        if latest_result is None and not df.empty:
            latest_result = df.iloc[0].to_dict()
            if latest_result.get("semantic_score") is not None:
                latest_result["semantic_score"] = round(float(latest_result["semantic_score"]) * 100, 2)

        missing_counts = {skill: 0 for skill in skills_list}
        required_skill_count = 0
        for _, row in df.iterrows():
            resume_text = row.get("resume", "")
            job_desc = row.get("job_desc", "")
            required_skills = required_skills_for_job(job_desc)
            required_skill_count += len(required_skills)
            for skill in required_skills:
                if not text_contains_skill(resume_text, skill):
                    missing_counts[skill] += 1

        sorted_missing = sorted(
            ((skill, count) for skill, count in missing_counts.items() if count > 0),
            key=lambda item: item[1],
            reverse=True,
        )
        return render_template(
            "dashboard.html",
            tables=df.to_html(classes="data"),
            missing=sorted_missing,
            has_analysis=not df.empty,
            required_skill_count=required_skill_count,
            latest_result=latest_result,
            powerbi_embed_url=powerbi_embed_url,
            account_email=account_email,
        )

    # Default fallback
    return render_template("login.html") 
              

# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=True)
