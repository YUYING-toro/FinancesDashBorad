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

def add_Category_column(df):
    # add Category column
    df["Category"] = "Uncategorized"
    for category, keywords in st.session_state.categories.items():
        if category == "Uncategorized" or not keywords:
            continue
        lower_keywords = [kw.lower().strip() for kw in keywords]
        for idx, row in df.iterrows():
            details = row.get("Details", "").lower().strip()
            if details in lower_keywords:
                df.at[idx, "Category"] = category
    return df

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
                # normalize amounts: remove commas, convert to numeric safely
                df["Amount"] = df["Amount"].astype(str).str.replace(",", "")
                df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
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


        return add_Category_column(df)
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None

def add_item_to_category(category, keyword):
    keyword = keyword.strip()
    if keyword and keyword not in st.session_state.categories[category]:
        st.session_state.categories[category].append(keyword)
        save_categories()
        return True
    
    return False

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
        st.dataframe(currentFile)

    # write 2nd section, display Tabs
    
    if uploaded_file is not None and currentFile is not None:
        payData=handle_payment(currentFile)
        if payData is not None:
            debitData, creditData = payData
            st.session_state.debits_df = debitData.copy() #copy debitData for display only few columns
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
                #DISPLAY FORM
                # st.write("### Debit Transactions")
                # st.dataframe(debitData)
                st.subheader("Your Expenses")
                edited_df = st.data_editor(
                    st.session_state.debits_df[["Date", "Details", "Amount", "Category"]],
                    column_config={
                        "Date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
                        "Amount": st.column_config.NumberColumn("Amount", format="%.2f CAD"),
                        "Category": st.column_config.SelectboxColumn(
                            "Category",
                            options=list(st.session_state.categories.keys())
                        )
                    },
                    hide_index=True,
                    use_container_width=True,
                    key="category_editor"
                )
                save_btn = st.button("Save Changes")
                if save_btn:
                    for idx, row in edited_df.iterrows():
                        new_category = row["Category"]
                        if new_category == st.session_state.debits_df.at[idx, "Category"]:
                            continue
                        
                        details = row["Details"]
                        st.session_state.debits_df.at[idx, "Category"] = new_category
                        add_item_to_category(new_category, details)
                        st.rerun()

                # CHART TO DISPLAY DEBIT DATA
                if not debitData.empty and "Amount" in debitData.columns:
                    fig_debit = px.histogram(debitData, x="Amount", nbins=30, title="Debit Amount Distribution")
                    st.plotly_chart(fig_debit)

                #CHART AND FORM TO DISPLAY CATEGORY DATA
                st.subheader("Expenses by Category")
                category_summary = debitData.groupby("Category")["Amount"].sum().reset_index()
                category_summary = category_summary.sort_values(by="Amount", ascending=False)
                st.dataframe(category_summary, column_config={
                     "Amount": st.column_config.NumberColumn("Amount", format="%.2f CAD")   
                    },
                    use_container_width=True,
                    hide_index=True
                    )
                fig = px.pie(
                    category_summary,
                    values="Amount",
                    names="Category",
                    title="Expenses by Category"
                )
                st.plotly_chart(fig, use_container_width=True)

            with tab2:
                st.write("### Credit Transactions")
                st.dataframe(creditData)

                if not creditData.empty and "Amount" in creditData.columns:
                    fig_credit = px.histogram(creditData, x="Amount", nbins=30, title="Credit Amount Distribution")
                    st.plotly_chart(fig_credit)
        else:
            st.dataframe(currentFile)

            
def handle_payment(file):
    # try to locate a column indicating Debit/Credit
    col = None
    candidates = ["Debit/Credit", "Debit / Credit", "Credit/Debit", "Type", "Transaction Type", "DebitCredit"]
    for c in candidates:
        if c in file.columns:
            col = c
            break

    # try normalized lookup (remove spaces and slashes)
    if col is None:
        norm_map = {c.lower().replace(' ', '').replace('/', '').replace('_', ''): c for c in file.columns}
        if 'debitcredit' in norm_map:
            col = norm_map['debitcredit']

    # If still missing, try to infer from Amount sign if numeric
    if col is None:
        if 'Amount' in file.columns and pd.api.types.is_numeric_dtype(file['Amount']):
            file['Debit/Credit'] = file['Amount'].apply(lambda x: 'Debit' if x < 0 else 'Credit')
            col = 'Debit/Credit'
        else:
            return None

    # create lowercase comparison to be resilient to casing/whitespace
    values = file[col].astype(str).str.strip().str.lower()
    debitData = file[values == 'debit'].copy()
    creditData = file[values == 'credit'].copy()

    return debitData, creditData

if __name__ == "__main__":
    main()
