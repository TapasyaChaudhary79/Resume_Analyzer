from pathlib import Path
from sqlalchemy import create_engine, Table, Column, Integer, String, Float, MetaData, inspect, text

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sql" / "resume_analyzer.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH}")
metadata = MetaData()

analysis = Table(
    "analysis", metadata,
    Column("id", Integer, primary_key=True),
    Column("resume", String),
    Column("job_desc", String),
    Column("semantic_score", Float),
    Column("keyword_score", Float),
    Column("readability", Float),
    Column("account_email", String)
)


def ensure_database():
    metadata.create_all(engine)
    existing_columns = {column["name"] for column in inspect(engine).get_columns("analysis")}
    if "account_email" not in existing_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE analysis ADD COLUMN account_email VARCHAR"))


ensure_database()


def save_analysis(resume, job_desc, semantic_score, scores, account_email):
    ensure_database()
    with engine.begin() as conn:
        conn.execute(analysis.insert().values(
            resume=resume[:500],
            job_desc=job_desc[:500],
            semantic_score=semantic_score,
            keyword_score=scores["keyword_score"],
            readability=scores["readability"],
            account_email=account_email
        ))
