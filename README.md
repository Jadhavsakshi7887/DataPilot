# DataPilot AI

A starter conversational data analyst using Streamlit, Gemini, SQLGlot and DuckDB.

## Features

- Upload CSV, Excel (`.xlsx`, `.xls`) and Parquet files.
- Inspect row counts, columns, schema, preview and missing values.
- Ask natural-language questions in a chat interface.
- Gemini generates a SQL SELECT query.
- SQLGlot validates that the query reads only from `uploaded_data`.
- DuckDB executes the query.
- Gemini explains the returned result.
- Simple automatic bar chart for suitable result tables.

## Setup (Windows PowerShell)

Open PowerShell in the `DataPilot-AI` project folder:

```powershell
python -m venv venv
.env\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Gemini API key:

```text
GEMINI_API_KEY=your_actual_key
GEMINI_MODEL=gemini-2.5-flash
```

Get an API key from Google AI Studio. Do not commit `.env` to GitHub.

Run the application from the project root:

```powershell
streamlit run frontend/app.py
```

## Example questions

- Which city generated the highest revenue?
- What are the top 5 products by revenue?
- What is the average customer rating by category?
- Show monthly revenue.
- Which salesperson handled the most orders?

## Notes and limitations

- This MVP analyzes one uploaded structured dataset at a time.
- Excel files are read into Pandas; CSV and Parquet are queried by DuckDB from the temporary upload file.
- The DuckDB database is in memory. The uploaded source file is temporarily stored on disk while the Streamlit session is active.
- Gemini API usage is subject to the limits of the user's Google AI Studio account and selected model.
- The SQL validator is a starter safety layer, not a complete production security boundary. Before public deployment, add authentication, per-user isolation, resource/time limits, stricter function allowlists, upload limits, and stronger query sandboxing.
- RAG for PDF/DOCX/TXT documents is not included in this structured-data MVP; it can be added as a separate document retrieval pipeline.
