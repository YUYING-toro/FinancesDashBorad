## Overview

A lightweight dashboard to explore simple transaction data and visualize financial trends. The project demonstrates reading a local transaction file, using pandas for data handling, and Plotly for interactive charts inside a Streamlit app.

## Features

- Load and preview transaction data from `transaction_data.txt`.
- Basic interactive visualizations using Plotly (time series, category breakdowns).
- Simple, easy-to-extend Streamlit layout in `main.py`.

## Requirements

- Python 3.8 or newer
- The Python packages listed in `requirements.txt` (common packages: `streamlit`, `pandas`, `plotly`).

Install dependencies with:

pip install -r requirements.txt

## Run the app
streamlit run main.py

The app will open in your browser at the local Streamlit address shown in the terminal.

## Run venv
source .venv/Scripts/activate

if want to stop:
deactivate