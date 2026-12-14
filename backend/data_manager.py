import os
import pandas as pd
import duckdb


class DataManager:
    """Loads one uploaded dataset and exposes it as uploaded_data."""

    def __init__(self):
        self.conn = duckdb.connect(database=":memory:")
        self.table_name = "uploaded_data"
        self.file_name = None

    def load_file(self, file_path: str, original_name: str):
        extension = os.path.splitext(original_name)[1].lower()
        self.file_name = original_name

        if extension == ".csv":
            self.conn.execute(
                "CREATE OR REPLACE VIEW uploaded_data AS "
                "SELECT * FROM read_csv_auto(?, header=true)",
                [file_path],
            )
        elif extension == ".parquet":
            self.conn.execute(
                "CREATE OR REPLACE VIEW uploaded_data AS "
                "SELECT * FROM read_parquet(?)",
                [file_path],
            )
        elif extension in (".xlsx", ".xls"):
            df = pd.read_excel(file_path)
            # DuckDB registers the dataframe for this connection.
            self.conn.register("uploaded_excel_df", df)
            self.conn.execute(
                "CREATE OR REPLACE VIEW uploaded_data AS "
                "SELECT * FROM uploaded_excel_df"
            )
        else:
            raise ValueError("Unsupported file format.")

        return self.get_schema()

    def get_schema(self):
        return self.conn.execute("DESCRIBE uploaded_data").df()

    def get_preview(self, limit=10):
        limit = max(1, min(int(limit), 100))
        return self.conn.execute(
            f"SELECT * FROM uploaded_data LIMIT {limit}"
        ).df()

    def get_row_count(self):
        return self.conn.execute(
            "SELECT COUNT(*) FROM uploaded_data"
        ).fetchone()[0]

    def get_missing_values(self):
        columns = self.get_schema()["column_name"].tolist()
        if not columns:
            return pd.DataFrame()
        expressions = [
            f'COUNT(*) FILTER (WHERE "{col.replace(chr(34), chr(34)*2)}" IS NULL) AS "{col.replace(chr(34), chr(34)*2)}"'
            for col in columns
        ]
        query = f"SELECT {', '.join(expressions)} FROM uploaded_data"
        return self.conn.execute(query).df()

    def run_query(self, sql: str):
        return self.conn.execute(sql).df()

    def close(self):
        if getattr(self, "conn", None) is not None:
            self.conn.close()
            self.conn = None
