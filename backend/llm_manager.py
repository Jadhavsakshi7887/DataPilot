
import json
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables from project root.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(PROJECT_ROOT, ".env"), override=True)


class LLMManager:

    def __init__(self):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Add it to your project root .env file."
            )

        self.client = genai.Client(api_key=api_key)

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

    # --------------------------------------------------
    # SQL GENERATION
    # --------------------------------------------------

    def generate_sql(self, question, schema_df):

        schema_text = schema_df.to_string(index=False)

        prompt = f"""
You are an expert DuckDB SQL analyst for DataPilot AI.

Your task is to convert the user's natural-language question
into a correct DuckDB SQL query.

AVAILABLE DATASET:

The only physical table available is:

uploaded_data

TABLE SCHEMA:

{schema_text}


USER QUESTION:

{question}


SQL GENERATION RULES:

1. Generate exactly ONE read-only SQL query.

2. Always use uploaded_data as the physical source table.

3. Use only columns that exist in the provided schema.

4. You MAY use:
   - WITH clauses
   - Common Table Expressions (CTEs)
   - Multiple CTEs
   - INNER JOIN
   - LEFT JOIN
   - RIGHT JOIN
   - FULL OUTER JOIN
   - GROUP BY
   - ORDER BY
   - HAVING
   - Subqueries
   - Aggregate functions such as SUM, AVG, COUNT, MIN, MAX
   - Window functions when appropriate

5. CTEs are temporary query results.
   They are not external database tables.

6. Never access another physical table or database.

7. Never use:
   INSERT, UPDATE, DELETE, DROP, ALTER, CREATE,
   COPY, ATTACH, DETACH, PRAGMA, INSTALL, LOAD.

8. Never use external file or network functions.

9. For row-level queries, use a reasonable LIMIT
   with a maximum of 200 rows.

10. For analytical questions, calculate the appropriate
    aggregations and order the results meaningfully.

11. Use clear column aliases.

12. Return SQL only.
    Do not include Markdown code fences.
    Do not include explanations.
    Do not use bold formatting.

IMPORTANT:

The output must be executable in DuckDB.

Return the SQL query now.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=2000,
            ),
        )

        generated_sql = response.text or ""

        return self._clean_sql(generated_sql)

    # --------------------------------------------------
    # RESULT EXPLANATION
    # --------------------------------------------------

    def explain_results(self, question, sql, result_df):

        # Send only query results, not the complete dataset.
        records = result_df.head(100).to_dict(
            orient="records"
        )

        compact = json.dumps(
            records,
            default=str,
            ensure_ascii=False,
        )

        prompt = f"""
You are DataPilot AI, an intelligent data analyst.

Answer the user's question using the SQL result provided below.

USER QUESTION:
{question}

SQL EXECUTED:
{sql}

RESULT COLUMNS:
{list(result_df.columns)}

RESULT DATA:
{compact}

INSTRUCTIONS:

1. Explain the result in simple language.
2. Highlight important numerical values.
3. Mention useful patterns and comparisons.
4. Use bullet points when helpful.
5. Do not invent information.
6. Do not claim causes that the data does not establish.
7. If the result is empty, explain that no matching records were found.
8. Keep the response concise and professional.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=1000,
            ),
        )

        return (
            response.text
            or "The query completed, but no explanation was returned."
        ).strip()

    # --------------------------------------------------
    # SQL CLEANING
    # --------------------------------------------------

    @staticmethod
    def _clean_sql(text):

        text = text.strip()

        # Remove Markdown SQL fences.
        text = re.sub(
            r"^```(?:sql)?\s*",
            "",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"\s*```$",
            "",
            text,
        )

        # Remove accidental bold formatting.
        text = text.replace("**", "")

        # Remove Markdown inline-code formatting.
        text = text.replace("`", "")

        return text.strip().rstrip(";")
