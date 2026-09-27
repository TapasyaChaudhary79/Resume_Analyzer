CREATE TABLE analysis (
    id INTEGER PRIMARY KEY,
    resume TEXT,
    job_desc TEXT,
    semantic_score REAL,
    keyword_score REAL,
    readability REAL,
    account_email TEXT
);
