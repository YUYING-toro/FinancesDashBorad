import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os

category_file = "categories.json"

if "categories" not in st.session_state:
    st.session_state.categories = {
        "Uncategorized": [],
    }
    
if os.path.exists(category_file):
    with open(category_file, "r") as f:
        st.session_state.categories = json.load(f)

def save_categories():
    # be called whenever categories are updated
    with open(category_file, "w") as f:
        json.dump(st.session_state.categories, f)


def add_category_callback():
    new_category = st.session_state.new_category_input

    if new_category and new_category not in st.session_state.categories:
        st.session_state.categories[new_category] = []
        save_categories()

    st.session_state.new_category_input = ""



def load_transactions(file):
    try:
        df = None
        if hasattr(file, "read"):
            try:
                name = getattr(file, "name", "") or ""
                file.seek(0)
                if name.lower().endswith('.csv'):
                    df = pd.read_csv(file)
                elif name.lower().endswith('.json'):
                    df = pd.read_json(file)
                else:
                    st.error("Only CSV and JSON formats are supported.")
                    return None
            except Exception as e:
                st.error(f"Error loading uploaded file: {e}")
                return None
        else:
            try:
                path = str(file)
                if path.lower().endswith('.csv'):
                    df = pd.read_csv(path)
                elif path.lower().endswith('.json'):
                    df = pd.read_json(path)
                else:
                    st.error("Only CSV and JSON formats are supported.")
                    return None
            except Exception as e:
                st.error(f"Error loading file from path: {e}")
                return None

        if df is None:
            st.error("Failed to load data.")
            return None

        # Normalize column names
        df.columns = [col.strip() for col in df.columns]

        if "Amount" in df.columns:
            try:
                df["Amount"] = df["Amount"].str.replace(",", "").astype(float)
            except Exception as e:
                st.warning(f"Could not convert 'Amount' column to numeric: {e}")

        # Convert Date column if present
        if "Date" in df.columns:
            try:
                df["Date"] = df["Date"].astype(str).str.strip()
                try:
                    df["Date"] = pd.to_datetime(df["Date"], format="%d %b %Y", errors="raise")
        
                except Exception:
                    df["Date"] = pd.to_datetime(df["Date"], infer_datetime_format=True, errors="coerce")
            except Exception as e:
                st.warning(f"Could not parse 'Date' column: {e}")

        return df
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None

def main():
    st.title("Data Visualization App")

    uploaded_file = st.file_uploader("Upload your CSV or JSON file", type=["csv", "json"])
    
    # write one, display data preview
    if uploaded_file is not None:
        currentFile = load_transactions(uploaded_file)
        if currentFile is not None:
            handle_payment(currentFile)
        st.write("### Data Preview")
    else:
        # sample csv
        currentFile = pd.read_csv("transaction_data.csv")        
        st.write("### Sample Data Preview")
    if currentFile is None:
        st.write("No data to display. Check uploaded file format or view error messages above.")
    else:
        st.dataframe(currentFile)

    # write 2nd section, display Tabs
    if uploaded_file is not None and currentFile is not None:
        payData=handle_payment(currentFile)
        if payData is not None:
            debitData, creditData = payData
            tab1, tab2 = st.tabs(["Debit Transactions", "Credit Transactions"])

            with tab1:
                st.text_input(
                    "Add New Category?",
                    key="new_category_input"
                )

                st.button(
                    "Add",
                    on_click=add_category_callback
                )

                st.write("### Debit Transactions")
                st.dataframe(debitData)

                if not debitData.empty and "Amount" in debitData.columns:
                    fig_debit = px.histogram(debitData, x="Amount", nbins=30, title="Debit Amount Distribution")
                    st.plotly_chart(fig_debit)

            with tab2:
                st.write("### Credit Transactions")
                st.dataframe(creditData)

                if not creditData.empty and "Amount" in creditData.columns:
                    fig_credit = px.histogram(creditData, x="Amount", nbins=30, title="Credit Amount Distribution")
                    st.plotly_chart(fig_credit)

def handle_payment(file):
    debitData = file[file["Debit/Credit"] == "Debit"].copy()
    creditData = file[file["Debit/Credit"] == "Credit"].copy()

    return debitData, creditData

if __name__ == "__main__":
    main()
