import streamlit as st
import json
import os
import requests
import random
import time
from datetime import datetime, date
import pandas as pd
import plotly.express as px

# Configuration
st.set_page_config(
    page_title="Aura Finance - Wealth & Portfolio Tracker",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling to override Streamlit defaults with glassmorphic design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
    }
    
    .stApp {
        background-color: #08090c;
        background-image: 
            radial-gradient(circle at 10% 20%, rgba(213, 0, 249, 0.04) 0%, transparent 40%),
            radial-gradient(circle at 90% 80%, rgba(0, 229, 255, 0.05) 0%, transparent 40%);
        background-attachment: fixed;
    }
    
    /* Premium Title styling */
    .main-title {
        font-size: 38px;
        background: linear-gradient(135deg, #00e5ff, #d500f9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        letter-spacing: -1px;
        margin-bottom: 2px;
    }
    
    .main-subtitle {
        color: #94a3b8;
        font-size: 16px;
        margin-bottom: 24px;
    }
    
    /* Custom Card container */
    .custom-card {
        background: rgba(17, 19, 24, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }
    
    /* Custom CSS components */
    .metric-value-large {
        font-family: 'Outfit', sans-serif;
        font-size: 32px;
        font-weight: 700;
        color: #f1f5f9;
        margin-top: 4px;
    }
    
    .metric-label-custom {
        color: #94a3b8;
        font-size: 13px;
        text-transform: uppercase;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    
    .alert-danger-custom {
        background-color: rgba(255, 23, 68, 0.1);
        border: 1px solid rgba(255, 23, 68, 0.2);
        color: #ff8a80;
        padding: 16px 20px;
        border-radius: 12px;
        margin-bottom: 24px;
    }
</style>
""", unsafe_allow_html=True)

# File Paths for data persistence
DATA_FILE = "finance_data.json"

# Seed Data definition
INITIAL_TRANSACTIONS = [
    { "id": 1, "type": "income", "category": "Salary", "amount": 3200.00, "date": "2026-07-01", "notes": "Monthly Tech Internship Stipend" },
    { "id": 2, "type": "expense", "category": "Rent/EMI", "amount": 950.00, "date": "2026-07-02", "notes": "Studio Apartment Rent" },
    { "id": 3, "type": "expense", "category": "Food/Groceries", "amount": 120.50, "date": "2026-07-05", "notes": "Organic Groceries & Produce" },
    { "id": 4, "type": "expense", "category": "Entertainment", "amount": 45.00, "date": "2026-07-06", "notes": "Netflix & Spotify Premium" },
    { "id": 5, "type": "investment", "category": "Crypto Purchases", "amount": 800.00, "date": "2026-07-08", "notes": "Invested into Bitcoin & Solana" }
]

INITIAL_HOLDINGS = [
    { "coinId": "bitcoin", "name": "Bitcoin", "symbol": "btc", "qty": 0.005, "avgBuyPrice": 70000.00 },
    { "coinId": "solana", "name": "Solana", "symbol": "sol", "qty": 2.5, "avgBuyPrice": 180.00 }
]

INITIAL_CRYPTO_RATES = {
    "bitcoin": { "id": "bitcoin", "name": "Bitcoin", "symbol": "btc", "price": 91420.00, "change24h": 3.42, "color": "#f7931a" },
    "ethereum": { "id": "ethereum", "name": "Ethereum", "symbol": "eth", "price": 3450.00, "change24h": 1.84, "color": "#627eea" },
    "solana": { "id": "solana", "name": "Solana", "symbol": "sol", "price": 184.20, "change24h": 8.12, "color": "#14f195" },
    "cardano": { "id": "cardano", "name": "Cardano", "symbol": "ada", "price": 0.462, "change24h": -1.25, "color": "#0033ad" },
    "polkadot": { "id": "polkadot", "name": "Polkadot", "symbol": "dot", "price": 6.42, "change24h": -2.31, "color": "#e6007a" },
    "dogecoin": { "id": "dogecoin", "name": "Dogecoin", "symbol": "doge", "price": 0.138, "change24h": 15.65, "color": "#c2a633" },
    "ripple": { "id": "ripple", "name": "Ripple", "symbol": "xrp", "price": 0.564, "change24h": 0.12, "color": "#23292f" },
    "binancecoin": { "id": "binancecoin", "name": "BNB", "symbol": "bnb", "price": 582.50, "change24h": 2.11, "color": "#f3ba2f" },
    "chainlink": { "id": "chainlink", "name": "Chainlink", "symbol": "link", "price": 14.85, "change24h": 4.56, "color": "#2a5ada" },
    "polygon": { "id": "polygon", "name": "Polygon", "symbol": "matic", "price": 0.628, "change24h": -0.45, "color": "#8247e5" }
}

# Helpers for loading/saving data
def load_data():
    if not os.path.exists(DATA_FILE):
        default_data = {
            "transactions": INITIAL_TRANSACTIONS,
            "holdings": INITIAL_HOLDINGS,
            "budget": 1500.00
        }
        with open(DATA_FILE, 'w') as f:
            json.dump(default_data, f, indent=4)
        return default_data
        
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"transactions": [], "holdings": [], "budget": 1500.00}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# Persistent State Initializer
if 'db' not in st.session_state:
    st.session_state.db = load_data()

if 'crypto_rates' not in st.session_state:
    st.session_state.crypto_rates = INITIAL_CRYPTO_RATES

if 'last_api_fetch' not in st.session_state:
    st.session_state.last_api_fetch = 0.0

# Fetch Live Prices from CoinGecko API with fallback simulation
def sync_market_prices():
    now = time.time()
    # Cache fetch result for 30s to avoid rate limiting
    if now - st.session_state.last_api_fetch < 30.0:
        return
        
    try:
        url = 'https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana,cardano,polkadot,dogecoin,ripple,binancecoin,chainlink,matic-network&vs_currencies=usd&include_24hr_change=true'
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            data = res.json()
            gecko_map = {
                "bitcoin": "bitcoin",
                "ethereum": "ethereum",
                "solana": "solana",
                "cardano": "cardano",
                "polkadot": "polkadot",
                "dogecoin": "dogecoin",
                "ripple": "ripple",
                "binancecoin": "binancecoin",
                "chainlink": "chainlink",
                "matic-network": "polygon"
            }
            
            rates = st.session_state.crypto_rates.copy()
            for gecko_id, our_id in gecko_map.items():
                if gecko_id in data:
                    rates[our_id]["price"] = float(data[gecko_id]["usd"])
                    rates[our_id]["change24h"] = float(data[gecko_id].get("usd_24h_change", 0.0))
            
            st.session_state.crypto_rates = rates
            st.session_state.last_api_fetch = now
            print("CoinGecko API sync successful.")
    except Exception as e:
        # Fallback simulator: fluctuate prices slightly
        rates = st.session_state.crypto_rates.copy()
        for coin_id in rates:
            change = random.uniform(-0.001, 0.001)
            rates[coin_id]["price"] = max(0.001, rates[coin_id]["price"] * (1 + change))
        st.session_state.crypto_rates = rates
        print("API failed, fell back to price simulation.", e)

# Run initial sync
sync_market_prices()

# Shared Valuation Math
transactions = st.session_state.db["transactions"]
holdings = st.session_state.db["holdings"]
budget = st.session_state.db["budget"]

total_income = sum(float(t["amount"]) for t in transactions if t["type"] == "income")
total_expense = sum(float(t["amount"]) for t in transactions if t["type"] == "expense")
total_invested_principal = sum(float(t["amount"]) for t in transactions if t["type"] == "investment")

cash_balance = total_income - total_expense - total_invested_principal

current_portfolio_value = 0.0
total_invested_cost = 0.0

for h in holdings:
    live_price = st.session_state.crypto_rates[h["coinId"]]["price"]
    current_portfolio_value += h["qty"] * live_price
    total_invested_cost += h["qty"] * h["avgBuyPrice"]

crypto_profit_loss = current_portfolio_value - total_invested_cost
crypto_profit_loss_pct = (crypto_profit_loss / total_invested_cost * 100) if total_invested_cost > 0 else 0.0

net_worth = cash_balance + current_portfolio_value

# Side navigation bar
st.sidebar.markdown("""
<div style='margin-bottom: 20px;'>
    <h2 style='font-family: Outfit; font-weight:800; font-size:20px; background: linear-gradient(135deg, #00e5ff, #d500f9); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>AURA.FINANCE</h2>
</div>
""", unsafe_allow_html=True)

nav_page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Ledger & Budget", "Live Markets", "Portfolio Hub"]
)

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Liquid Cash**: `${cash_balance:,.2f}`")
st.sidebar.markdown(f"**Crypto Portfolio**: `${current_portfolio_value:,.2f}`")

st.sidebar.markdown("""
<div style='background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 16px; margin-top: 40px;'>
    <div style='display: flex; align-items: center; gap: 8px; color: #00e5ff; font-size: 13px; font-weight: 600; margin-bottom: 8px;'>
        🎓 <span>Developer Portfolio</span>
    </div>
    <p style='font-size: 12px; color: #94a3b8; line-height: 1.4; margin: 0;'>
        Built by a B.Tech Graduate using Python, Streamlit, and Plotly to showcase professional data visualizations, system math, and REST API structures.
    </p>
</div>
""", unsafe_allow_html=True)

# ----------------- PAGE 1: DASHBOARD -----------------
if nav_page == "Dashboard":
    st.markdown("<h1 class='main-title'>Financial Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p class='main-subtitle'>Welcome back! Here is your real-time wealth overview.</p>", unsafe_allow_html=True)
    
    # Custom HTML metrics row
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        st.markdown(f"""
        <div class="custom-card">
            <div class="metric-label-custom">Net Worth 💰</div>
            <div class="metric-value-large">${net_worth:,.2f}</div>
            <div style="font-size: 12px; color:#94a3b8; margin-top:4px;">Cash + Crypto Assets</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col2:
        st.markdown(f"""
        <div class="custom-card">
            <div class="metric-label-custom">Liquid Cash 💵</div>
            <div class="metric-value-large">${cash_balance:,.2f}</div>
            <div style="font-size: 12px; color:{'#00e676' if cash_balance >= 0 else '#ff1744'}; margin-top:4px;">
                {'Solvent' if cash_balance >= 0 else 'Overdraft Danger'}
            </div>
        </div>
        """, unsafe_allow_html=True)
    with m_col3:
        trend_color = '#00e676' if crypto_profit_loss >= 0 else '#ff1744'
        arrow = '▲' if crypto_profit_loss >= 0 else '▼'
        st.markdown(f"""
        <div class="custom-card">
            <div class="metric-label-custom">Crypto Portfolio 💼</div>
            <div class="metric-value-large">${current_portfolio_value:,.2f}</div>
            <div style="font-size: 12px; color:{trend_color}; margin-top:4px;">
                {arrow} {crypto_profit_loss_pct:.2f}% (${abs(crypto_profit_loss):,.2f})
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    # Charts Section
    c_col1, c_col2 = st.columns([2, 1])
    with c_col1:
        st.subheader("7-Day Spending Flow")
        # Compile recent 7 days expenses
        dates = pd.date_range(end=datetime.today(), periods=7).date
        expense_flow = []
        for d in dates:
            day_sum = sum(float(t["amount"]) for t in transactions if t["type"] == "expense" and datetime.strptime(t["date"], "%Y-%m-%d").date() == d)
            expense_flow.append({"Date": d.strftime("%b %d"), "Expenses ($)": day_sum})
            
        df_flow = pd.DataFrame(expense_flow)
        
        fig_area = px.area(
            df_flow, x="Date", y="Expenses ($)",
            color_discrete_sequence=["#00e5ff"],
            template="plotly_dark"
        )
        fig_area.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            yaxis_title=None,
            xaxis_title=None,
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_area, use_container_width=True)
        
    with c_col2:
        st.subheader("Asset Allocation")
        if cash_balance <= 0 and current_portfolio_value <= 0:
            st.info("Add entries to visualize asset allocations.")
        else:
            allocation_list = []
            if cash_balance > 0:
                allocation_list.append({"Asset": "Cash Balance", "Value": cash_balance})
            if current_portfolio_value > 0:
                allocation_list.append({"Asset": "Crypto", "Value": current_portfolio_value})
                
            df_alloc = pd.DataFrame(allocation_list)
            fig_pie = px.pie(
                df_alloc, values="Value", names="Asset",
                color_discrete_sequence=["#00e5ff", "#d500f9"],
                hole=0.5, template="plotly_dark"
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
    # Tables Section
    t_col1, t_col2 = st.columns([2, 1])
    with t_col1:
        st.subheader("Recent Ledger Entries")
        if not transactions:
            st.info("No recorded ledger entries.")
        else:
            # Sort and format recent transactions
            df_tx = pd.DataFrame(transactions).sort_values(by="id", ascending=False).head(4)
            df_tx_display = df_tx[["date", "notes", "type", "category", "amount"]].copy()
            df_tx_display["amount"] = df_tx_display["amount"].apply(lambda x: f"${x:,.2f}")
            df_tx_display.columns = ["Date", "Description", "Type", "Category", "Amount"]
            st.dataframe(df_tx_display, use_container_width=True, hide_index=True)
            
    with t_col2:
        st.subheader("Top Crypto Assets")
        if not holdings:
            st.info("Portfolio is empty. Go to Live Markets to buy assets.")
        else:
            crypto_dist = []
            for h in holdings:
                live_price = st.session_state.crypto_rates[h["coinId"]]["price"]
                value = h["qty"] * live_price
                crypto_dist.append({"Coin": h["name"], "Value ($)": value})
            df_dist = pd.DataFrame(crypto_dist).sort_values(by="Value ($)", ascending=False).head(4)
            st.dataframe(df_dist, use_container_width=True, hide_index=True)

# ----------------- PAGE 2: LEDGER & BUDGET -----------------
elif nav_page == "Ledger & Budget":
    st.markdown("<h1 class='main-title'>Personal Ledger & Budgeting</h1>", unsafe_allow_html=True)
    st.markdown("<p class='main-subtitle'>Manage your income flow, review historical entries, and check budget limits.</p>", unsafe_allow_html=True)
    
    # Calculate current month's expenses
    curr_month = datetime.today().month
    curr_year = datetime.today().year
    monthly_expenses = sum(
        float(t["amount"]) for t in transactions 
        if t["type"] == "expense" 
        and datetime.strptime(t["date"], "%Y-%m-%d").month == curr_month
        and datetime.strptime(t["date"], "%Y-%m-%d").year == curr_year
    )
    
    if budget > 0 and monthly_expenses > budget:
        st.markdown(f"""
        <div class="alert-banner">
            ⚠️ <strong>Budget Exceeded!</strong> You spent <strong>${monthly_expenses:,.2f}</strong> this month, exceeding your monthly budget limit of <strong>${budget:,.2f}</strong>.
        </div>
        """, unsafe_allow_html=True)
        
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        st.subheader("Record Transaction")
        with st.form("tx_form", clear_on_submit=True):
            tx_type = st.selectbox("Transaction Type", ["expense", "income", "investment"])
            
            categories = {
                "income": ['Salary', 'Freelance', 'Investments', 'Other'],
                "expense": ['Food/Groceries', 'Rent/EMI', 'Utilities', 'Entertainment', 'Shopping', 'Travel', 'Medical', 'Other'],
                "investment": ['Crypto Purchases', 'Stocks/Mutual Funds', 'Gold', 'Other']
            }
            
            tx_cat = st.selectbox("Category", categories[tx_type])
            tx_amt = st.number_input("Amount ($)", min_value=0.01, step=10.00, format="%.2f")
            tx_date = st.date_input("Date", date.today())
            tx_notes = st.text_input("Notes / Description")
            
            submitted = st.form_submit_input("Submit Entry")
            if submitted:
                new_id = int(time.time() * 1000)
                new_tx = {
                    "id": new_id,
                    "type": tx_type,
                    "category": tx_cat,
                    "amount": float(tx_amt),
                    "date": tx_date.strftime("%Y-%m-%d"),
                    "notes": tx_notes.strip()
                }
                
                st.session_state.db["transactions"].insert(0, new_tx)
                save_data(st.session_state.db)
                st.success("Transaction recorded successfully!")
                st.rerun()
                
    with f_col2:
        st.subheader("Budget & Category Analytics")
        # Budget editor card
        st.markdown(f"**Monthly Target Threshold**: `${budget:,.2f}`")
        new_budget_limit = st.number_input("Update Target Limit ($)", min_value=0.0, value=float(budget), step=100.0)
        if st.button("Save Budget Limit"):
            st.session_state.db["budget"] = float(new_budget_limit)
            save_data(st.session_state.db)
            st.success("Target limit updated!")
            st.rerun()
            
        # Category breakdown bar chart
        expense_txs = [t for t in transactions if t["type"] == "expense"]
        if expense_txs:
            df_exp = pd.DataFrame(expense_txs)
            df_cat = df_exp.groupby("category")["amount"].sum().reset_index()
            fig_bar = px.bar(
                df_cat, x="amount", y="category",
                orientation='h', color="amount",
                color_continuous_scale="Viridis",
                template="plotly_dark"
            )
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Expenses ($)",
                yaxis_title=None,
                coloraxis_showscale=False,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Log expenses to view category breakdowns.")
            
    # Historical Ledger table
    st.subheader("Ledger History")
    search_q = st.text_input("🔍 Search ledger notes or category...")
    
    filtered_tx = transactions
    if search_q:
        filtered_tx = [
            t for t in transactions 
            if search_q.lower() in t["category"].lower() 
            or search_q.lower() in (t["notes"] or "").lower()
        ]
        
    if not filtered_tx:
        st.info("No records match your search query.")
    else:
        df_hist = pd.DataFrame(filtered_tx)
        df_hist_display = df_hist[["date", "notes", "type", "category", "amount", "id"]].copy()
        df_hist_display["amount"] = df_hist_display["amount"].apply(lambda x: f"${x:,.2f}")
        df_hist_display.columns = ["Date", "Description", "Type", "Category", "Amount", "Ledger ID"]
        
        # Display table
        st.dataframe(df_hist_display, use_container_width=True, hide_index=True)
        
        # Delete row utility
        to_del_id = st.selectbox("Select Ledger ID to delete:", df_hist["id"].tolist())
        if st.button("Delete Selected Entry", type="primary"):
            st.session_state.db["transactions"] = [t for t in transactions if t["id"] != to_del_id]
            save_data(st.session_state.db)
            st.success("Entry removed from ledger.")
            st.rerun()

# ----------------- PAGE 3: LIVE MARKETS -----------------
elif nav_page == "Live Markets":
    st.markdown("<h1 class='main-title'>Cryptocurrency Markets</h1>", unsafe_allow_html=True)
    st.markdown("<p class='main-subtitle'>Track live cryptocurrency rates from CoinGecko API and execute instant acquisitions.</p>", unsafe_allow_html=True)
    
    st.markdown(f"Liquid Cash available: **`${cash_balance:,.2f}`**")
    
    # Display prices in a clean custom grid
    rates = st.session_state.crypto_rates
    
    coins_data = []
    for cid, c in rates.items():
        coins_data.append({
            "Name": c["name"],
            "Symbol": c["symbol"].upper(),
            "Price ($)": f"${c['price']:,.2f}",
            "24H Change (%)": f"{c['change24h']:.2f}%",
            "ChangeRaw": c['change24h'],
            "PriceRaw": c['price'],
            "id": c["id"]
        })
        
    df_coins = pd.DataFrame(coins_data)
    
    # Styled Grid
    st.subheader("Market Inventory")
    
    # Format and present grid
    display_grid = df_coins[["Name", "Symbol", "Price ($)", "24H Change (%)"]]
    st.dataframe(display_grid, use_container_width=True, hide_index=True)
    
    # Buy modal block
    st.subheader("Buy Crypto Position")
    coin_to_buy = st.selectbox("Select Coin", df_coins["Name"].tolist())
    buy_quantity = st.number_input("Quantity", min_value=0.0001, step=0.1, value=1.0)
    
    # Find active coin metadata
    coin_meta = df_coins[df_coins["Name"] == coin_to_buy].iloc[0]
    total_cost = buy_quantity * coin_meta["PriceRaw"]
    
    st.write(f"Estimated Cost: **`${total_cost:,.2f}`**")
    
    if st.button("Confirm Purchase", type="primary"):
        if total_cost > cash_balance:
            st.error("Insufficient cash balance to complete transaction.")
        else:
            # 1. Deduct cash
            new_tx = {
                "id": int(time.time() * 1000),
                "type": "investment",
                "category": "Crypto Purchases",
                "amount": float(total_cost),
                "date": date.today().strftime("%Y-%m-%d"),
                "notes": f"Bought {buy_quantity} {coin_meta['Symbol']} at ${coin_meta['PriceRaw']:,.2f}/coin"
            }
            st.session_state.db["transactions"].insert(0, new_tx)
            
            # 2. Update holdings
            holdings_list = st.session_state.db["holdings"]
            existing = next((h for h in holdings_list if h["coinId"] == coin_meta["id"]), None)
            
            if existing:
                total_qty = existing["qty"] + buy_quantity
                avg_price = ((existing["qty"] * existing["avgBuyPrice"]) + total_cost) / total_qty
                existing["qty"] = total_qty
                existing["avgBuyPrice"] = avg_price
            else:
                new_holding = {
                    "coinId": coin_meta["id"],
                    "name": coin_meta["Name"],
                    "symbol": coin_meta["Symbol"].lower(),
                    "qty": buy_quantity,
                    "avgBuyPrice": coin_meta["PriceRaw"]
                }
                holdings_list.append(new_holding)
                
            save_data(st.session_state.db)
            st.success(f"Acquired {buy_quantity} {coin_meta['Symbol']}!")
            st.rerun()

# ----------------- PAGE 4: PORTFOLIO HUB -----------------
elif nav_page == "Portfolio Hub":
    st.markdown("<h1 class='main-title'>Portfolio Manager</h1>", unsafe_allow_html=True)
    st.markdown("<p class='main-subtitle'>Monitor asset ROI yields, analyze average cost structures, and execute sales positions.</p>", unsafe_allow_html=True)
    
    # Portfolio overview metrics row
    p_col1, p_col2, p_col3 = st.columns(3)
    with p_col1:
        st.markdown(f"""
        <div class="custom-card">
            <div class="metric-label-custom">Portfolio Value 💼</div>
            <div class="metric-value-large">${current_portfolio_value:,.2f}</div>
            <div style="font-size: 12px; color:#94a3b8; margin-top:4px;">Live market valuation</div>
        </div>
        """, unsafe_allow_html=True)
    with p_col2:
        st.markdown(f"""
        <div class="custom-card">
            <div class="metric-label-custom">Invested Capital 💵</div>
            <div class="metric-value-large">${total_invested_cost:,.2f}</div>
            <div style="font-size: 12px; color:#94a3b8; margin-top:4px;">Total cash input cost</div>
        </div>
        """, unsafe_allow_html=True)
    with p_col3:
        p_color = '#00e676' if crypto_profit_loss >= 0 else '#ff1744'
        p_arrow = '▲' if crypto_profit_loss >= 0 else '▼'
        st.markdown(f"""
        <div class="custom-card">
            <div class="metric-label-custom">Net Yield / ROI 📈</div>
            <div class="metric-value-large" style="color: {p_color} !important;">${crypto_profit_loss:,.2f}</div>
            <div style="font-size: 12px; color:{p_color}; margin-top:4px;">
                {p_arrow} {crypto_profit_loss_pct:.2f}% ROI
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    # Holdings table
    st.subheader("Your Asset Inventory")
    if not holdings:
        st.info("No active cryptocurrency holdings to display.")
    else:
        holdings_data = []
        for h in holdings:
            live_price = st.session_state.crypto_rates[h["coinId"]]["price"]
            value = h["qty"] * live_price
            cost = h["qty"] * h["avgBuyPrice"]
            pnl = value - cost
            pnl_pct = (pnl / cost * 100) if cost > 0 else 0.0
            
            holdings_data.append({
                "Asset": h["name"],
                "Symbol": h["symbol"].upper(),
                "Quantity": h["qty"],
                "Avg Buy Price ($)": f"${h['avgBuyPrice']:,.2f}",
                "Live Price ($)": f"${live_price:,.2f}",
                "Current Value ($)": f"${value:,.2f}",
                "P&L ($)": f"{'+' if pnl >= 0 else ''}${pnl:,.2f} ({'+' if pnl >= 0 else ''}{pnl_pct:.2f}%)",
                "raw_qty": h["qty"],
                "raw_coin_id": h["coinId"]
            })
            
        df_holdings = pd.DataFrame(holdings_data)
        st.dataframe(df_holdings[["Asset", "Symbol", "Quantity", "Avg Buy Price ($)", "Live Price ($)", "Current Value ($)", "P&L ($)"]], use_container_width=True, hide_index=True)
        
        # Sell section
        st.subheader("Sell Crypto Position")
        coin_to_sell = st.selectbox("Select Asset to Sell", df_holdings["Asset"].tolist())
        
        meta_to_sell = df_holdings[df_holdings["Asset"] == coin_to_sell].iloc[0]
        max_sell = meta_to_sell["raw_qty"]
        
        sell_quantity = st.number_input("Quantity to Sell", min_value=0.0001, max_value=max_sell, step=0.1, value=min(1.0, max_sell))
        
        live_rate = st.session_state.crypto_rates[meta_to_sell["raw_coin_id"]]["price"]
        revenue = sell_quantity * live_rate
        
        st.write(f"Estimated Revenue: **`${revenue:,.2f}`**")
        
        if st.button("Confirm Sell", type="primary"):
            # 1. Add revenue to cash balance (as income transaction)
            new_tx = {
                "id": int(time.time() * 1000),
                "type": "income",
                "category": "Investments",
                "amount": float(revenue),
                "date": date.today().strftime("%Y-%m-%d"),
                "notes": f"Sold {sell_quantity} {meta_to_sell['Symbol']} at ${live_rate:,.2f}/coin"
            }
            st.session_state.db["transactions"].insert(0, new_tx)
            
            # 2. Subtract from holdings list
            holdings_list = st.session_state.db["holdings"]
            target_h = next((h for h in holdings_list if h["coinId"] == meta_to_sell["raw_coin_id"]), None)
            
            if target_h:
                rem_qty = target_h["qty"] - sell_quantity
                if rem_qty <= 0.0001:
                    holdings_list.remove(target_h)
                else:
                    target_h["qty"] = rem_qty
                    
            save_data(st.session_state.db)
            st.success(f"Sold {sell_quantity} {meta_to_sell['Symbol']} for ${revenue:,.2f}!")
            st.rerun()
