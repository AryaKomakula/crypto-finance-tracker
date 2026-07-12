# Aura Finance - Wealth & Portfolio Tracker (Python Edition)

A premium, interactive web application to track personal expenses, manage budgets, and monitor live cryptocurrency portfolios. Built entirely in **Python** using Streamlit, Plotly, and pandas.

## Tech Stack
*   **Language**: Python 3.13+
*   **UI Framework**: Streamlit (with custom dark-themed configuration)
*   **Data Processing**: pandas
*   **Visualizations**: Plotly Express (Area & Pie charts)
*   **API Integrations**: requests (fetching real-world crypto rates from the public CoinGecko API)

## Key Features
1.  **Financial Dashboard**: Displays Net Worth, Cash Balance, and Crypto Valuation with interactive spending and asset allocation charts.
2.  **Ledger & Budget Manager**: Income and expense tracking with transaction search, deletion, and monthly budget limits with warning banner triggers.
3.  **Live Market Feed**: Real-time crypto rates fetched directly from CoinGecko API with visual delta changes.
4.  **Portfolio Hub**: Displays current holdings with weighted average cost basis, valuation, ROI percentage, and interactive purchase/sale execution forms.
5.  **Robust Fallbacks**: Automatically falls back to local price simulation in-between API cycles or if the CoinGecko rate-limits are exceeded.
6.  **Persistence**: Automatically saves and loads your transaction history and holdings to a local `finance_data.json` database.

---

## How to Run Locally

### 1. Setup Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate      # On Windows
source venv/bin/activate   # On macOS/Linux
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch Dashboard Server
```bash
streamlit run app.py
```
The application will launch on your default web browser at **`http://localhost:8501`**.
