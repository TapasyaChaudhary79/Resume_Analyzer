import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("sqlite:///sql/resume_analyzer.db")

st.title("Resume Analyzer Dashboard")

df = pd.read_sql("SELECT * FROM analysis", engine)

st.dataframe(df)

st.bar_chart(df[["semantic_score", "keyword_score"]])
