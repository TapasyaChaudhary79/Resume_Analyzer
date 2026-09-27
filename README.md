# AI-Powered Resume Analyzer (Data Analyst)

This project analyzes resumes against job descriptions, focusing on **data analyst skills** (SQL, Power BI, Python, Tableau, Excel).

## Features
- Extract text from resumes
- Keyword & semantic similarity scoring
- Readability analysis
- Store results in SQLite
- Flask dashboard with charts and optional Power BI report embedding

## Run
```bash
pip install -r requirements.txt
python src/app.py
```





Open `http://127.0.0.1:5000` in your browser.

## Power BI Dashboard

The Dashboard link embeds a Power BI report when `POWERBI_EMBED_URL` is set to an HTTPS embed URL hosted by Power BI. In PowerShell, set the URL before starting Flask:

```powershell
$env:POWERBI_EMBED_URL = "https://app.powerbi.com/reportEmbed?reportId=...&groupId=..."
python src/app.py
```

The report must be published for embedding or otherwise accessible to the signed-in viewer. Without a valid embed URL, the app displays its existing SQLite-based analysis dashboard.