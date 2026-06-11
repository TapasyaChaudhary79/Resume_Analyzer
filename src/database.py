from sqlalchemy import create_engine, Table, Column, Integer, String, Float, MetaData

engine = create_engine("sqlite:///sql/resume_analyzer.db")
metadata = MetaData()

analysis = Table(
    "analysis", metadata,
    Column("id", Integer, primary_key=True),
    Column("resume", String),
    Column("job_desc", String),
    Column("semantic_score", Float),
    Column("keyword_score", Float),
    Column("readability", Float)
)

metadata.create_all(engine)

def save_analysis(resume, job_desc, semantic_score, scores):
    with engine.connect() as conn:
        conn.execute(analysis.insert().values(
            resume=resume[:500],
            job_desc=job_desc[:500],
            semantic_score=semantic_score,
            keyword_score=scores["keyword_score"],
            readability=scores["readability"]
        ))
