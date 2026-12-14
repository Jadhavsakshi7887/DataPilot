
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env", override=True)

from backend.data_manager import DataManager
from backend.llm_manager import LLMManager
from backend.sql_validator import validate_sql, SQLValidationError
from backend.realtime_manager import RealtimeManager


st.set_page_config(
    page_title="DataPilot AI",
    page_icon="📊",
    layout="wide",
)

st.title("📊 DataPilot AI")
st.caption(
    "Your AI-powered data analyst. "
    "Upload datasets or monitor real-time business activity."
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "manager": None,
    "loaded_file_key": None,
    "temp_path": None,
    "messages": [],
    "last_result": None,
    "schema": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# RESET DATASET
# --------------------------------------------------

def reset_dataset():

    old_manager = st.session_state.manager

    if old_manager is not None:
        try:
            old_manager.close()
        except Exception:
            pass

    old_path = st.session_state.temp_path

    if old_path and os.path.exists(old_path):
        try:
            os.remove(old_path)
        except OSError:
            pass

    st.session_state.manager = None
    st.session_state.loaded_file_key = None
    st.session_state.temp_path = None
    st.session_state.messages = []
    st.session_state.last_result = None
    st.session_state.schema = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("📁 Dataset")

    uploaded_file = st.file_uploader(
        "Upload CSV, Excel or Parquet",
        type=["csv", "xlsx", "xls", "parquet"],
        key="dataset_uploader",
    )

    if st.button("Clear dataset", use_container_width=True):
        reset_dataset()
        st.rerun()


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

if uploaded_file is not None:

    file_key = (
        uploaded_file.name,
        uploaded_file.size,
    )

    if st.session_state.loaded_file_key != file_key:

        reset_dataset()

        suffix = Path(uploaded_file.name).suffix.lower()

        temp = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix,
        )

        temp.write(uploaded_file.getvalue())
        temp.close()

        manager = DataManager()

        try:

            with st.spinner("Loading your dataset..."):

                schema = manager.load_file(
                    temp.name,
                    uploaded_file.name,
                )

            st.session_state.manager = manager
            st.session_state.temp_path = temp.name
            st.session_state.loaded_file_key = file_key
            st.session_state.schema = schema

        except Exception as exc:

            manager.close()

            if os.path.exists(temp.name):
                os.remove(temp.name)

            st.error(f"Could not load your dataset: {exc}")

    dataset_manager = st.session_state.manager

else:
    dataset_manager = None


# --------------------------------------------------
# REAL-TIME DASHBOARD
# --------------------------------------------------

def render_realtime_dashboard():

    st.subheader("📡 Real-Time Business Monitoring")

    st.caption(
        "Monitor incoming business transactions, revenue "
        "and order activity."
    )

    realtime = RealtimeManager()

    try:

        metrics = realtime.get_metrics()

        transactions = realtime.get_latest_transactions(
            limit=50
        )

    except Exception as exc:

        st.error(
            "Unable to connect to the real-time API. "
            "Check whether FastAPI and PostgreSQL are running."
        )

        st.caption(f"Technical details: {exc}")

        return

    # --------------------------------------------------
    # BUSINESS METRICS
    # --------------------------------------------------

    total_orders = metrics.get("total_orders", 0)

    total_revenue = metrics.get("total_revenue", 0)

    completed_orders = metrics.get("completed_orders", 0)

    pending_orders = metrics.get("pending_orders", 0)

    cancelled_orders = metrics.get("cancelled_orders", 0)

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Orders",
        f"{int(total_orders):,}",
    )

    col2.metric(
        "Total Revenue",
        f"₹{float(total_revenue):,.2f}",
    )

    col3.metric(
        "Completed",
        f"{int(completed_orders):,}",
    )

    col4.metric(
        "Pending",
        f"{int(pending_orders):,}",
    )

    col5.metric(
        "Cancelled",
        f"{int(cancelled_orders):,}",
    )

    st.divider()

    # --------------------------------------------------
    # TRANSACTION DATA
    # --------------------------------------------------

    if not transactions:

        st.info(
            "No transactions available yet. "
            "Start the real-time data generator."
        )

        return

    transaction_df = pd.DataFrame(transactions)

    if "timestamp" in transaction_df.columns:

        transaction_df["timestamp"] = pd.to_datetime(
            transaction_df["timestamp"],
            errors="coerce",
            utc=True,
        )

    # --------------------------------------------------
    # CHARTS
    # --------------------------------------------------

    left, right = st.columns(2)

    with left:

        st.markdown("### Orders by Status")

        if "status" in transaction_df.columns:

            status_data = (
                transaction_df["status"]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Orders")
            )

            fig_status = px.pie(
                status_data,
                names="Status",
                values="Orders",
                hole=0.45,
            )

            st.plotly_chart(
                fig_status,
                use_container_width=True,
            )

    with right:

        st.markdown("### Revenue by Product")

        required_columns = {
            "product",
            "total_amount",
            "status",
        }

        if required_columns.issubset(transaction_df.columns):

            completed_data = transaction_df[
                transaction_df["status"] == "Completed"
            ]

            product_revenue = (
                completed_data
                .groupby("product", as_index=False)["total_amount"]
                .sum()
                .sort_values(
                    "total_amount",
                    ascending=False,
                )
            )

            if not product_revenue.empty:

                fig_product = px.bar(
                    product_revenue,
                    x="product",
                    y="total_amount",
                    labels={
                        "product": "Product",
                        "total_amount": "Revenue (₹)",
                    },
                    title="Completed Revenue",
                )

                st.plotly_chart(
                    fig_product,
                    use_container_width=True,
                )

            else:
                st.info("No completed revenue available.")

    st.divider()

    # --------------------------------------------------
    # LATEST TRANSACTIONS
    # --------------------------------------------------

    st.markdown("### Latest Transactions")

    st.dataframe(
        transaction_df,
        use_container_width=True,
        hide_index=True,
    )

    if "timestamp" in transaction_df.columns:

        latest_timestamp = transaction_df["timestamp"].max()

        if pd.notna(latest_timestamp):

            st.caption(
                "Latest transaction timestamp (UTC): "
                f"{latest_timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
            )


# --------------------------------------------------
# AUTOMATIC REFRESH
# --------------------------------------------------

# Refresh only the monitoring section when supported by
# the installed Streamlit version.

if hasattr(st, "fragment"):

    render_realtime_dashboard = st.fragment(
        run_every="5s"
    )(render_realtime_dashboard)


# --------------------------------------------------
# MAIN APPLICATION TABS
# --------------------------------------------------

tab_overview, tab_chat, tab_realtime = st.tabs(
    [
        "📋 Data Overview",
        "💬 Chat with Your Data",
        "📡 Real-Time Monitoring",
    ]
)


# --------------------------------------------------
# DATA OVERVIEW
# --------------------------------------------------

with tab_overview:

    if dataset_manager is None:

        st.info(
            "Upload a dataset from the sidebar to begin."
        )

    else:

        try:

            schema = dataset_manager.get_schema()

            row_count = dataset_manager.get_row_count()

            st.success(
                f"Loaded: **{uploaded_file.name}**"
            )

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Total Rows",
                f"{row_count:,}",
            )

            metric2.metric(
                "Total Columns",
                len(schema),
            )

            metric3.metric(
                "File Type",
                Path(uploaded_file.name)
                .suffix.upper()
                .lstrip("."),
            )

            st.subheader("Dataset Preview")

            st.dataframe(
                dataset_manager.get_preview(10),
                use_container_width=True,
            )

            left, right = st.columns(2)

            with left:

                st.subheader("Dataset Schema")

                st.dataframe(
                    schema,
                    use_container_width=True,
                )

            with right:

                st.subheader("Missing Values")

                st.dataframe(
                    dataset_manager.get_missing_values(),
                    use_container_width=True,
                )

        except Exception as exc:

            st.error(
                f"Could not inspect your dataset: {exc}"
            )


# --------------------------------------------------
# CHAT INTERFACE
# --------------------------------------------------

with tab_chat:

    if dataset_manager is None:

        st.info(
            "Upload a dataset from the sidebar to start chatting."
        )

    else:

        schema = dataset_manager.get_schema()

        st.subheader("Ask Questions About Your Data")

        st.caption(
            "Ask questions about revenue, products, cities, "
            "trends, averages and more."
        )

        # Display conversation history

        for msg in st.session_state.messages:

            with st.chat_message(msg["role"]):

                st.markdown(msg["content"])

                if msg.get("result") is not None:

                    st.dataframe(
                        msg["result"],
                        use_container_width=True,
                    )

        question = st.chat_input(
            "Ask something about your dataset...",
            key="data_question",
        )

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question,
            })

            with st.chat_message("user"):

                st.markdown(question)

            with st.chat_message("assistant"):

                try:

                    if not os.getenv("GEMINI_API_KEY"):

                        raise ValueError(
                            "Gemini API key is missing. "
                            "Please check your .env configuration."
                        )

                    llm = LLMManager()

                    # STEP 1: GENERATE SQL

                    with st.spinner(
                        "Analyzing your question..."
                    ):

                        generated_sql = llm.generate_sql(
                            question,
                            schema,
                        )

                    # STEP 2: VALIDATE SQL

                    safe_sql = validate_sql(
                        generated_sql
                    )

                    # STEP 3: EXECUTE SQL

                    with st.spinner(
                        "Analyzing your dataset..."
                    ):

                        result = dataset_manager.run_query(
                            safe_sql
                        )

                    # STEP 4: AI EXPLANATION

                    with st.spinner(
                        "Preparing your analysis..."
                    ):

                        answer = llm.explain_results(
                            question,
                            safe_sql,
                            result,
                        )

                    st.markdown("### AI Analysis")

                    st.markdown(answer)

                    # STEP 5: DISPLAY RESULTS

                    st.markdown("### Query Results")

                    st.dataframe(
                        result,
                        use_container_width=True,
                    )

                    # STEP 6: AUTOMATIC VISUALIZATION

                    if (
                        len(result.columns) >= 2
                        and 0 < len(result) <= 100
                    ):

                        numeric_cols = (
                            result
                            .select_dtypes(include="number")
                            .columns
                            .tolist()
                        )

                        non_numeric_cols = [
                            col
                            for col in result.columns
                            if col not in numeric_cols
                        ]

                        if numeric_cols and non_numeric_cols:

                            try:

                                fig = px.bar(
                                    result,
                                    x=non_numeric_cols[0],
                                    y=numeric_cols[0],
                                    title=(
                                        f"{numeric_cols[0]} "
                                        f"by {non_numeric_cols[0]}"
                                    ),
                                )

                                st.markdown("### Visualization")

                                st.plotly_chart(
                                    fig,
                                    use_container_width=True,
                                )

                            except Exception:
                                pass

                    # STEP 7: SAVE RESPONSE

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "result": result,
                    })

                    st.session_state.last_result = result

                except SQLValidationError:

                    error_text = (
                        "I couldn't process that question safely. "
                        "Please try rephrasing your question."
                    )

                    st.error(error_text)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_text,
                    })

                except Exception as exc:

                    error_text = (
                        "Something went wrong while analyzing your data. "
                        "Please try again."
                    )

                    st.error(error_text)

                    print(
                        f"DataPilot internal error: {exc}"
                    )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_text,
                    })


# --------------------------------------------------
# REAL-TIME MONITORING TAB
# --------------------------------------------------

with tab_realtime:

    render_realtime_dashboard()
