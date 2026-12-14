
import re

import sqlglot
from sqlglot import exp


class SQLValidationError(ValueError):
    pass


BLOCKED_FUNCTIONS = {
    "read_csv",
    "read_csv_auto",
    "read_parquet",
    "read_json",
    "glob",
    "query",
    "query_table",
    "parquet_scan",
    "csv_scan",
    "httpfs",
    "read_blob",
    "read_text",
    "read_text_auto",
    "read_blob",
    "read_ndjson",
}


def clean_sql(sql: str) -> str:
    """Remove Markdown formatting and extract SQL."""

    if not sql or not sql.strip():
        raise SQLValidationError("The generated SQL was empty.")

    sql = sql.strip()

    # Remove Markdown code fences.
    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)

    # Remove accidental Markdown bold formatting.
    sql = sql.replace("**", "")

    # Remove inline code markers.
    sql = sql.replace("`", "")

    return sql.strip()


def validate_sql(sql: str) -> str:
    """
    Allow one read-only SELECT query.

    Physical table access is restricted to uploaded_data.
    CTEs and their references are allowed.
    """

    sql = clean_sql(sql)

    try:
        statements = sqlglot.parse(sql, read="duckdb")

    except Exception as exc:
        raise SQLValidationError(
            f"Could not parse generated SQL: {exc}"
        ) from exc

    statements = [
        statement
        for statement in statements
        if statement is not None
    ]

    if len(statements) != 1:
        raise SQLValidationError(
            "Only one SQL statement is allowed."
        )

    tree = statements[0]

    # Only SELECT queries are allowed.
    if not isinstance(tree, exp.Query):
        raise SQLValidationError(
            "Only read-only SELECT queries are allowed."
        )

    # Reject SELECT INTO.
    if tree.find(exp.Into):
        raise SQLValidationError(
            "SELECT INTO operations are not allowed."
        )

    # Collect CTE names.
    cte_names = set()

    for cte in tree.find_all(exp.CTE):
        cte_name = cte.alias_or_name.lower()

        if cte_name:
            cte_names.add(cte_name)

    # Reject dangerous functions.
    for node in tree.walk():

        if isinstance(node, exp.Func):
            func_name = node.sql_name().lower()

            if func_name in BLOCKED_FUNCTIONS:
                raise SQLValidationError(
                    f"Use of function '{func_name}' is not allowed."
                )

        # Reject table-valued functions and other non-table sources.
        if isinstance(node, exp.Table):
            if node.this is not None and not isinstance(
                node.this, exp.Identifier
            ):
                raise SQLValidationError(
                    "Table functions and dynamic table sources are not allowed."
                )

            if node.args.get("catalog") or node.args.get("db"):
                raise SQLValidationError(
                    "Qualified external table references are not allowed."
                )

    # Validate physical table references.
    physical_tables = []

    for table in tree.find_all(exp.Table):

        table_name = table.name.lower()

        # CTE references are allowed.
        if table_name in cte_names:
            continue

        physical_tables.append(table_name)

    if not physical_tables:
        raise SQLValidationError(
            "The query must read from uploaded_data."
        )

    if any(name != "uploaded_data" for name in physical_tables):
        raise SQLValidationError(
            "Queries may access only the uploaded_data table."
        )

    return tree.sql(dialect="duckdb")
