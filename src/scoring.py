import textstat
from sklearn.feature_extraction.text import CountVectorizer

def calculate_scores(resume_text, job_desc):
    vectorizer = CountVectorizer()
    vectors = vectorizer.fit_transform([resume_text, job_desc])
    resume_vec, jd_vec = vectors.toarray()
    keyword_score = (resume_vec & jd_vec).sum() / jd_vec.sum() * 100

    readability = textstat.flesch_reading_ease(resume_text)

    return {
        "keyword_score": round(keyword_score, 2),
        "readability": readability
    }
