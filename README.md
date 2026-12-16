# DataPilot AI – Conversational Data Analyst

**An AI-powered data analytics platform that lets you explore datasets and ask questions in natural language.**

DataPilot AI transforms structured data into meaningful insights using **Google Gemini, SQLGlot, DuckDB, Streamlit, and FastAPI**. Instead of manually writing SQL queries, users can upload datasets, ask questions in plain English, and receive data-driven answers with explanations and visualizations.


## Application Screenshots

### AI-Powered Data Analysis
![AI-Powered Data Analysis](frontend/WhatsApp%20Image%202026-12-16%20at%203.03.44%20PM.jpeg)

## Dataset Preview

![Dataset Preview 1](frontend/WhatsApp%20Image%202026-12-16%20at%203.17.59%20PM.jpeg)

![Dataset Preview 2](frontend/WhatsApp%20Image%202026-12-16%20at%203.17.15%20PM.jpeg)


### Docker
![Docker](frontend/WhatsApp%20Image%202026-12-16%20at%202.57.43%20PM%20(1).jpeg)

### Real-Time Transaction Monitoring
![Real-Time Transaction Monitoring](frontend/WhatsApp%20Image%202026-12-16%20at%202.57.43%20PM.jpeg)



## Live Application

| Component | URL |
|---|---|
| **Frontend – Streamlit** | https://datapilot-frontend-scsh.onrender.com |
| **Backend – FastAPI** | `ADD_YOUR_FASTAPI_RENDER_URL_HERE` |
| **Backend API Documentation** | `ADD_YOUR_FASTAPI_RENDER_URL_HERE/docs` |

> The frontend is deployed on Render. Replace the backend placeholders with your actual FastAPI Render URL.

## Features

### 1. Conversational Data Analysis
- Ask questions about datasets using natural language.
- Get insights without manually writing SQL.
- Gemini interprets questions and generates SQL queries.
- Receive AI-generated explanations of query results.

### 2. Multiple File Format Support
Upload and analyze:
- CSV (`.csv`)
- Excel (`.xlsx`, `.xls`)
- Parquet (`.parquet`)

### 3. Dataset Exploration
- View dataset previews.
- Inspect rows and columns.
- Understand column names and data types.
- Identify missing values.
- Explore dataset structure before analysis.

### 4. AI-Powered SQL Generation
- Gemini converts natural-language questions into SQL.
- SQLGlot validates generated queries.
- Queries are restricted to the `uploaded_data` table.
- DuckDB executes validated queries.

### 5. Data Visualization
- Automatically generates bar charts for suitable query results.
- Presents analytical results in an easy-to-understand format.

### 6. Real-Time Transaction Monitoring
- FastAPI backend receives transaction data.
- PostgreSQL stores incoming transactions.
- A separate Python data generator produces simulated transactions.
- Streamlit frontend connects to the backend to display real-time transaction information.

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI, Python |
| AI Model | Google Gemini 2.5 Flash |
| SQL Validation | SQLGlot |
| Query Engine | DuckDB |
| Data Processing | Pandas |
| Database | PostgreSQL |
| API Communication | REST API, Requests |
| Deployment | Render |
| Version Control | Git, GitHub |

## Project Structure

```text
DataPilot-AI/
│
├── backend/
│   ├── realtime_api.py
│   ├── realtime_data_generator.py
│   └── database.py
│
├── frontend/
│   └── app.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Run Locally – Windows

### Prerequisites

Install the following:
- Python 3.10 or later
- Git
- Google Gemini API key
- PostgreSQL (for real-time transaction monitoring)

### Step 1: Clone the repository

```bash
git clone https://github.com/Jadhavsakshi7887/DataPilot.git
```

Navigate into the project:

```bash
cd DataPilot
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root.

Add your configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

API_URL=http://127.0.0.1:8000

DATABASE_URL=postgresql://username:password@localhost:5432/datapilot
```

Replace the database credentials with your local PostgreSQL configuration.

Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

**Important:** Never upload your `.env` file or API keys to GitHub.

### Step 5: Start the application

Run the components in separate PowerShell terminals, from the project root. Activate the virtual environment in each terminal.

**Terminal 1 – FastAPI Backend**

```bash
uvicorn backend.realtime_api:app --host 127.0.0.1 --port 8000 --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

**Terminal 2 – Streamlit Frontend**

```bash
streamlit run frontend/app.py
```

Frontend URL:

http://localhost:8501

**Terminal 3 – Real-Time Data Generator**

```bash
python -m backend.realtime_data_generator
```

The generator sends simulated transactions to the FastAPI backend using the configured `API_URL`.

## Local URLs Reference

| Component | Local URL |
|---|---|
| Streamlit Frontend | http://localhost:8501 |
| FastAPI Backend | http://127.0.0.1:8000 |
| FastAPI Swagger Documentation | http://127.0.0.1:8000/docs |
| FastAPI OpenAPI Schema | http://127.0.0.1:8000/openapi.json |

## Deployment

DataPilot AI is deployed using Render with separate services for the frontend and backend.

### Frontend – Streamlit

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
streamlit run frontend/app.py --server.address 0.0.0.0 --server.port $PORT
```

Configure these environment variables in Render:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
API_URL=https://YOUR-FASTAPI-BACKEND.onrender.com
```

### Backend – FastAPI

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
uvicorn backend.realtime_api:app --host 0.0.0.0 --port $PORT
```

Configure the PostgreSQL `DATABASE_URL` in the backend service's environment variables.

### Real-Time Data Generator

The generator can run as a separate background worker.

Start command:

```bash
python -m backend.realtime_data_generator
```

Configure:

```env
API_URL=https://YOUR-FASTAPI-BACKEND.onrender.com
```

The generator sends transaction data to the deployed backend. A continuously running background worker may require a paid Render instance.

## Example Questions

Try asking DataPilot AI:

- Which city generated the highest revenue?
- What are the top 5 products by revenue?
- What is the average customer rating by category?
- Show monthly revenue.
- Which salesperson handled the most orders?
- Which products have the highest sales volume?

## Current Scope and Limitations

- The current analytical MVP focuses on one uploaded structured dataset at a time.
- Excel files are processed using Pandas.
- CSV and Parquet files are queried using DuckDB.
- DuckDB analytical storage is in memory.
- Uploaded source files are temporarily stored while the Streamlit session is active.
- Gemini API usage depends on the limits of the configured Google AI Studio account.
- The SQL validation layer is a starter safety mechanism, not a complete production security boundary.
- PDF, DOCX, and TXT document RAG is not currently included.

## Future Improvements

- Multi-file and multi-sheet analysis.
- Advanced data profiling and visualizations.
- Downloadable analytical reports.
- Real-time monitoring enhancements.
- User authentication and session isolation.
- Stronger SQL security and resource limits.
- Support for additional data sources.

## Author

**Sakshi Jadhav**

GitHub: https://github.com/Jadhavsakshi7887

Project Repository: https://github.com/Jadhavsakshi7887/DataPilot
