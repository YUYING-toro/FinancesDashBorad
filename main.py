import streamlit as st
import pandas as pd

def load_data(file):
    pass

def main():
    st.title("Data Visualization App")

    uploaded_file = st.file_uploader("Upload your CSV or JSON file", type=["csv", "json"])

    if uploaded_file is not None:
        df = load_data(uploaded_file)
        st.write("### Data Preview")
        st.dataframe(df)

if __name__ == "__main__":
    main()
