import requests
import streamlit as st
import pandas as pd
import time

API_URL = "https://api.coingecko.com/api/v3/simple/price"

def get_multiple_crypto_prices(cryptos, currency="usd"):
    try:
        ids = ",".join(cryptos)
        response = requests.get(API_URL, params={"ids": ids, "vs_currencies": currency})
        return response.json()
    except:
        return {}

# --- Streamlit UI ---
st.set_page_config(page_title="Crypto Price Tracker", page_icon="💹")
st.title("💹 Cryptocurrency Price Tracker")

# Initialize session state
if "tracking" not in st.session_state:
    st.session_state.tracking = False
if "price_history" not in st.session_state:
    st.session_state.price_history = pd.DataFrame()

# Dropdowns
crypto_list = ["bitcoin", "ethereum", "dogecoin", "solana", "cardano", "ripple", "litecoin", "polkadot"]
selected_cryptos = st.multiselect("Select cryptocurrencies to track:", crypto_list, default=["bitcoin", "ethereum"])
currency_list = ["usd", "php", "eur", "jpy", "gbp"]
currency = st.selectbox("Select a currency:", currency_list, index=0)
refresh_rate = st.slider("Refresh rate (seconds)", 5, 60, 10)

# Start/Stop Buttons
col1, col2 = st.columns(2)
with col1:
    if st.button("▶️ Start Tracking"):
        st.session_state.tracking = True
with col2:
    if st.button("⏹ Stop Tracking"):
        st.session_state.tracking = False

# --- Ensure DataFrame has all selected cryptos as columns ---
if not st.session_state.price_history.empty:
    for coin in selected_cryptos:
        if coin not in st.session_state.price_history.columns:
            st.session_state.price_history[coin] = None

# Price tracking logic
if st.session_state.tracking and selected_cryptos:
    prices = get_multiple_crypto_prices(selected_cryptos, currency)
    if prices:
        row = {"time": time.strftime("%H:%M:%S")}
        for coin in selected_cryptos:
            row[coin] = prices.get(coin, {}).get(currency, None)

        # Add missing columns to new row for older coins not currently tracked
        for existing_col in st.session_state.price_history.columns:
            if existing_col not in row and existing_col != "time":
                row[existing_col] = None

        df = pd.DataFrame([row])
        st.session_state.price_history = pd.concat([st.session_state.price_history, df], ignore_index=True)

# Display UI
placeholder = st.container()
with placeholder:
    if selected_cryptos:
        st.subheader("💰 Current Prices")
        if st.session_state.tracking and "prices" in locals():
            for coin in selected_cryptos:
                if coin in prices:
                    st.metric(label=f"{coin.capitalize()} ({currency.upper()})", value=prices[coin][currency])

        if not st.session_state.price_history.empty:
            chart_df = st.session_state.price_history.set_index("time")
            st.line_chart(chart_df)

# Auto-refresh only if tracking is ON
if st.session_state.tracking:
    time.sleep(refresh_rate)
    st.rerun()

