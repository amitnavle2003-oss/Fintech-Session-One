
import streamlit as st
import pandas as pd
import yfinance as yf
import requests
import numpy as np

from io import StringIO
from datetime import date, timedelta
from uuid import uuid4


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Indian Market Paper Trading",
    page_icon="📈",
    layout="wide"
)


# ============================================================
# 2. WHITE + GOLD DESIGN
# ============================================================

st.markdown("""
<style>
.stApp {
    background-color: #FAFAF7;
    color: #17243A;
}

[data-testid="stSidebar"] {
    background-color: #F0F2F5;
}

h1, h2, h3 {
    color: #17243A !important;
}

p, label, span {
    color: #26364D;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #D9B75B;
    padding: 15px;
    border-radius: 12px;
}

.stButton > button {
    background-color: #D6AE45;
    color: #17243A;
    border: none;
    border-radius: 8px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #E8C96F;
    color: #17243A;
}

div[data-baseweb="select"] {
    background-color: #FFFFFF;
}

.stTabs [aria-selected="true"] {
    color: #A77B13 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E1D7BC;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. SESSION STATE
# ============================================================

defaults = {
    "trades": [],
    "starting_capital": 1000000.0,
    "chain_data": {},
    "last_quotes": {},
    "strategies": [
        "Long Call",
        "Bull Call Spread",
        "Short Put",
        "Long Put",
        "Bear Put Spread",
        "Short Call",
        "Long Straddle",
        "Long Strangle",
        "Short Straddle",
        "Short Strangle",
        "Iron Condor",
        "Long Futures",
        "Short Futures",
        "Cash Equity"
    ]
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 4. NSE STOCK DIRECTORY
# ============================================================

@st.cache_data(ttl=86400)
def load_nse_stocks():

    urls = [
        "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv",
        "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
    ]

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "*/*",
        "Referer": "https://www.nseindia.com/"
    }

    for url in urls:

        try:
            session = requests.Session()

            session.get(
                "https://www.nseindia.com/",
                headers=headers,
                timeout=10
            )

            response = session.get(
                url,
                headers=headers,
                timeout=15
            )

            response.raise_for_status()

            stocks = pd.read_csv(StringIO(response.text))

            stocks.columns = (
                stocks.columns.str.strip().str.upper()
            )

            stocks["SERIES"] = (
                stocks["SERIES"].astype(str).str.strip()
            )

            stocks = stocks[
                stocks["SERIES"] == "EQ"
            ]

            stocks = stocks[
                ["SYMBOL", "NAME OF COMPANY"]
            ].dropna()

            stocks["SYMBOL"] = (
                stocks["SYMBOL"].astype(str).str.strip()
            )

            stocks["NAME OF COMPANY"] = (
                stocks["NAME OF COMPANY"].astype(str).str.strip()
            )

            return stocks.drop_duplicates(
                subset="SYMBOL"
            ).sort_values("SYMBOL")

        except Exception:
            continue

    return pd.DataFrame(
        columns=["SYMBOL", "NAME OF COMPANY"]
    )


# ============================================================
# 5. FETCH CASH MARKET PRICE
# ============================================================

@st.cache_data(ttl=60)
def get_cash_price(symbol):

    ticker = symbol + ".NS"

    data = yf.download(
        ticker,
        period="5d",
        interval="1d",
        auto_adjust=True,
        progress=False,
        threads=False
    )

    if data.empty:
        return None

    close = data["Close"]

    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]

    close = pd.to_numeric(
        close,
        errors="coerce"
    ).dropna()

    if close.empty:
        return None

    return float(close.iloc[-1])


# ============================================================
# 6. P&L CALCULATION
# ============================================================

def calculate_trade_pnl(trade):

    quantity = (
        float(trade["Lots"]) *
        float(trade["Lot Size"])
    )

    entry = float(trade["Entry Price"])

    if trade["Status"] == "CLOSED":
        current = float(trade["Exit Price"])
    else:
        current = float(trade["Mark Price"])

    if trade["Side"] == "BUY":
        pnl = (current - entry) * quantity
    else:
        pnl = (entry - current) * quantity

    return pnl - float(trade["Charges"])


def get_trade_dataframe():

    if not st.session_state.trades:
        return pd.DataFrame()

    df = pd.DataFrame(st.session_state.trades)

    df["Quantity"] = (
        df["Lots"] * df["Lot Size"]
    )

    df["P&L"] = df.apply(
        calculate_trade_pnl,
        axis=1
    )

    df["Exposure"] = (
        df["Mark Price"] * df["Quantity"]
    ).abs()

    return df


def money(value):
    return f"₹{value:,.2f}"


# ============================================================
# 7. SIDEBAR
# ============================================================

st.sidebar.title("📈 PAPER TRADING")

st.sidebar.caption("Indian equity and derivatives terminal")

st.sidebar.divider()

st.sidebar.subheader("Portfolio Settings")

st.session_state.starting_capital = st.sidebar.number_input(
    "Starting Capital (₹)",
    min_value=10000.0,
    value=float(st.session_state.starting_capital),
    step=50000.0
)

st.sidebar.divider()

st.sidebar.info(
    "Paper trading only. No real orders are placed."
)

st.sidebar.caption(
    "Cash prices use Yahoo Finance. "
    "Futures and options prices are manually maintained."
)


# ============================================================
# 8. DASHBOARD HEADER
# ============================================================

st.title("INDIAN MARKET PAPER TRADING TERMINAL")

st.caption(
    "Cash | Futures | Options | Portfolio Analytics"
)

st.divider()


# ============================================================
# 9. PORTFOLIO OVERVIEW
# ============================================================

df = get_trade_dataframe()

if not df.empty:

    open_df = df[df["Status"] == "OPEN"].copy()

    closed_df = df[df["Status"] == "CLOSED"].copy()

    realised = closed_df["P&L"].sum()

    unrealised = open_df["P&L"].sum()

    total_pnl = realised + unrealised

    exposure = open_df["Exposure"].sum()

else:

    open_df = pd.DataFrame()
    closed_df = pd.DataFrame()

    realised = 0.0
    unrealised = 0.0
    total_pnl = 0.0
    exposure = 0.0

portfolio_value = (
    st.session_state.starting_capital + total_pnl
)

win_rate = (
    len(closed_df[closed_df["P&L"] > 0]) /
    len(closed_df) * 100
    if not closed_df.empty else 0
)

st.subheader("Portfolio Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Starting Capital",
    money(st.session_state.starting_capital)
)

c2.metric(
    "Portfolio Value",
    money(portfolio_value)
)

c3.metric(
    "Total P&L",
    money(total_pnl),
    f"{total_pnl / st.session_state.starting_capital * 100:.2f}%"
)

c4.metric(
    "Open Exposure",
    money(exposure)
)

c5, c6, c7, c8 = st.columns(4)

c5.metric("Realised P&L", money(realised))
c6.metric("Unrealised P&L", money(unrealised))
c7.metric("Open Positions", len(open_df))
c8.metric("Win Rate", f"{win_rate:.2f}%")

st.divider()


# ============================================================
# 10. MAIN TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "New Trade",
    "Market Watch",
    "Option Chain",
    "Open Positions",
    "Portfolio Analysis",
    "Trade History"
])


# ============================================================
# TAB 1: NEW TRADE
# ============================================================

with tab1:

    st.subheader("Create Paper Trade")

    stocks = load_nse_stocks()

    if stocks.empty:

        st.warning(
            "NSE directory could not be loaded. "
            "Enter the stock symbol manually."
        )

        symbol = st.text_input(
            "NSE Symbol",
            placeholder="RELIANCE, TCS, INFY..."
        ).strip().upper()

    else:

        stock_options = {
            f"{r['SYMBOL']} | {r['NAME OF COMPANY']}":
            r["SYMBOL"]
            for _, r in stocks.iterrows()
        }

        selected_stock = st.selectbox(
            "Search NSE Stock",
            options=list(stock_options.keys()),
            index=None,
            placeholder="Type first letters of company or symbol..."
        )

        symbol = (
            stock_options[selected_stock]
            if selected_stock else ""
        )

    segment = st.radio(
        "Choose Market Segment",
        ["CASH", "FUTURES", "OPTIONS"],
        horizontal=True
    )

    if symbol:

        st.markdown(f"### Selected Underlying: {symbol}")

        spot = get_cash_price(symbol)

        if spot is not None:

            st.metric(
                "Latest Available Cash Price",
                money(spot)
            )

        else:

            st.warning(
                "Cash price unavailable. Enter the price manually."
            )

        st.divider()

        # ------------------------------------------
        # CASH CONTRACT
        # ------------------------------------------

        if segment == "CASH":

            with st.form("cash_trade"):

                col1, col2, col3 = st.columns(3)

                with col1:
                    side = st.selectbox(
                        "Transaction",
                        ["BUY", "SELL"]
                    )

                    quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        value=1
                    )

                with col2:

                    entry = st.number_input(
                        "Execution Price",
                        min_value=0.01,
                        value=float(spot or 100),
                        step=1.0
                    )

                with col3:

                    mark = st.number_input(
                        "Current Market Price",
                        min_value=0.0,
                        value=float(spot or 100),
                        step=1.0
                    )

                charges = st.number_input(
                    "Estimated Charges",
                    min_value=0.0,
                    value=0.0
                )

                notes = st.text_area("Trade Notes")

                submit = st.form_submit_button(
                    "ADD CASH TRADE",
                    use_container_width=True
                )

                if submit:

                    trade = {
                        "Trade ID": str(uuid4())[:8].upper(),
                        "Date": date.today(),
                        "Underlying": symbol,
                        "Segment": "CASH",
                        "Instrument": "EQUITY",
                        "Contract": symbol,
                        "Strategy": "Cash Equity",
                        "Side": side,
                        "Lots": int(quantity),
                        "Lot Size": 1,
                        "Expiry": None,
                        "Strike": 0.0,
                        "Entry Price": float(entry),
                        "Mark Price": float(mark),
                        "Exit Price": 0.0,
                        "Charges": float(charges),
                        "Status": "OPEN",
                        "Notes": notes
                    }

                    st.session_state.trades.append(trade)

                    st.success("Cash trade added.")

                    st.rerun()

        # ------------------------------------------
        # FUTURES CONTRACT
        # ------------------------------------------

        elif segment == "FUTURES":

            with st.form("futures_trade"):

                col1, col2, col3 = st.columns(3)

                with col1:

                    side = st.selectbox(
                        "Position",
                        ["BUY", "SELL"]
                    )

                    expiry = st.date_input(
                        "Futures Expiry",
                        value=date.today() + timedelta(days=30)
                    )

                with col2:

                    lots = st.number_input(
                        "Lots",
                        min_value=1,
                        value=1
                    )

                    lot_size = st.number_input(
                        "Contract Lot Size",
                        min_value=1,
                        value=1
                    )

                with col3:

                    entry = st.number_input(
                        "Entry Price",
                        min_value=0.01,
                        value=float(spot or 100)
                    )

                    mark = st.number_input(
                        "Current Futures LTP",
                        min_value=0.0,
                        value=float(spot or 100)
                    )

                charges = st.number_input(
                    "Estimated Charges",
                    min_value=0.0,
                    value=0.0
                )

                notes = st.text_area("Trade Notes")

                submit = st.form_submit_button(
                    "ADD FUTURES POSITION",
                    use_container_width=True
                )

                if submit:

                    trade = {
                        "Trade ID": str(uuid4())[:8].upper(),
                        "Date": date.today(),
                        "Underlying": symbol,
                        "Segment": "FUTURES",
                        "Instrument": "FUTURES",
                        "Contract": symbol + " FUT",
                        "Strategy": "Long Futures" if side == "BUY" else "Short Futures",
                        "Side": side,
                        "Lots": int(lots),
                        "Lot Size": int(lot_size),
                        "Expiry": expiry,
                        "Strike": 0.0,
                        "Entry Price": float(entry),
                        "Mark Price": float(mark),
                        "Exit Price": 0.0,
                        "Charges": float(charges),
                        "Status": "OPEN",
                        "Notes": notes
                    }

                    st.session_state.trades.append(trade)

                    st.success("Futures position added.")

                    st.rerun()

        # ------------------------------------------
        # OPTIONS CONTRACT
        # ------------------------------------------

        elif segment == "OPTIONS":

            st.markdown("### Select Option Contract")

            expiry = st.date_input(
                "Option Expiry",
                value=date.today() + timedelta(days=30),
                key="option_expiry"
            )

            option_type = st.selectbox(
                "Option Type",
                ["CE - Call", "PE - Put"]
            )

            option_side = st.selectbox(
                "Position Side",
                ["BUY", "SELL"]
            )

            # Generate example strike choices around available spot
            reference_price = float(spot or 100)

            strike_interval = (
                50 if reference_price > 1000
                else 20 if reference_price > 200
                else 10
            )

            atm = round(
                reference_price / strike_interval
            ) * strike_interval

            strikes = [
                atm + (i * strike_interval)
                for i in range(-15, 16)
            ]

            strikes = sorted(set(strikes))

            selected_strike = st.selectbox(
                "Select Strike Price",
                strikes,
                index=strikes.index(atm)
            )

            option_symbol = (
                f"{symbol} {expiry.strftime('%d-%b-%Y')} "
                f"{selected_strike} "
                f"{'CE' if option_type.startswith('CE') else 'PE'}"
            )

            st.info(
                f"Selected Contract: {option_symbol}"
            )

            with st.form("option_trade"):

                col1, col2, col3 = st.columns(3)

                with col1:

                    lots = st.number_input(
                        "Number of Lots",
                        min_value=1,
                        value=1
                    )

                    lot_size = st.number_input(
                        "Lot Size",
                        min_value=1,
                        value=1
                    )

                with col2:

                    entry = st.number_input(
                        "Entry Premium",
                        min_value=0.01,
                        value=100.0
                    )

                with col3:

                    mark = st.number_input(
                        "Current Premium / LTP",
                        min_value=0.0,
                        value=100.0
                    )

                charges = st.number_input(
                    "Estimated Charges",
                    min_value=0.0,
                    value=0.0
                )

                notes = st.text_area("Trade Notes")

                submit = st.form_submit_button(
                    "ADD OPTIONS POSITION",
                    use_container_width=True
                )

                if submit:

                    trade = {
                        "Trade ID": str(uuid4())[:8].upper(),
                        "Date": date.today(),
                        "Underlying": symbol,
                        "Segment": "OPTIONS",
                        "Instrument": "OPTIONS",
                        "Contract": option_symbol,
                        "Strategy": "Long Option" if option_side == "BUY" else "Short Option",
                        "Side": option_side,
                        "Lots": int(lots),
                        "Lot Size": int(lot_size),
                        "Expiry": expiry,
                        "Strike": float(selected_strike),
                        "Option Type": "CE" if option_type.startswith("CE") else "PE",
                        "Entry Price": float(entry),
                        "Mark Price": float(mark),
                        "Exit Price": 0.0,
                        "Charges": float(charges),
                        "Status": "OPEN",
                        "Notes": notes
                    }

                    st.session_state.trades.append(trade)

                    st.success("Options position added.")

                    st.rerun()


# ============================================================
# TAB 2: MARKET WATCH
# ============================================================

with tab2:

    st.subheader("Market Watch")

    st.caption(
        "Refresh available cash-market quotes from Yahoo Finance."
    )

    watch_symbols = st.text_input(
        "Enter NSE symbols separated by commas",
        value="RELIANCE,TCS,INFY,HDFCBANK,ICICIBANK"
    )

    if st.button("REFRESH CASH MARKET PRICES"):

        symbols = [
            s.strip().upper()
            for s in watch_symbols.split(",")
            if s.strip()
        ]

        results = []

        with st.spinner("Fetching market prices..."):

            for sym in symbols:

                price = get_cash_price(sym)

                results.append({
                    "Symbol": sym,
                    "Yahoo Ticker": sym + ".NS",
                    "Latest Available Price": price
                })

        st.session_state.last_quotes = {
            row["Symbol"]: row["Latest Available Price"]
            for row in results
        }

        st.dataframe(
            pd.DataFrame(results),
            use_container_width=True,
            hide_index=True
        )

    st.info(
        "Yahoo Finance prices may be delayed and are not guaranteed to be real-time."
    )


# ============================================================
# TAB 3: OPTION CHAIN
# ============================================================

with tab3:

    st.subheader("Editable Paper Option Chain")

    st.warning(
        "This is a manually maintained option-chain simulator. "
        "It does not fetch verified NSE option-chain quotes."
    )

    chain_symbol = st.text_input(
        "Underlying Symbol",
        value="NIFTY",
        key="chain_symbol"
    ).strip().upper()

    chain_expiry = st.date_input(
        "Expiry Date",
        value=date.today() + timedelta(days=30),
        key="chain_expiry"
    )

    chain_spot = st.number_input(
        "Underlying Spot Price",
        min_value=0.0,
        value=25000.0,
        step=50.0
    )

    interval = st.number_input(
        "Strike Interval",
        min_value=1,
        value=50
    )

    if st.button("GENERATE OPTION CHAIN"):

        atm = round(chain_spot / interval) * interval

        strikes = [
            atm + i * interval
            for i in range(-10, 11)
        ]

        chain = pd.DataFrame({
            "CE Bid": [0.0] * len(strikes),
            "CE Ask": [0.0] * len(strikes),
            "CE LTP": [0.0] * len(strikes),
            "CE OI": [0] * len(strikes),
            "CE Volume": [0] * len(strikes),
            "Strike": strikes,
            "PE Volume": [0] * len(strikes),
            "PE OI": [0] * len(strikes),
            "PE LTP": [0.0] * len(strikes),
            "PE Bid": [0.0] * len(strikes),
            "PE Ask": [0.0] * len(strikes)
        })

        key = f"{chain_symbol}_{chain_expiry}"

        st.session_state.chain_data[key] = chain

    key = f"{chain_symbol}_{chain_expiry}"

    if key in st.session_state.chain_data:

        st.markdown("### Edit option-chain prices and quantities")

        edited_chain = st.data_editor(
            st.session_state.chain_data[key],
            use_container_width=True,
            hide_index=True,
            key="option_chain_editor",
            column_config={
                "Strike": st.column_config.NumberColumn(
                    "Strike",
                    disabled=True
                )
            }
        )

        if st.button("SAVE OPTION CHAIN"):

            st.session_state.chain_data[key] = edited_chain

            st.success("Option chain saved.")

        st.markdown("### Option Chain Visualisation")

        display_chain = edited_chain.copy()

        st.dataframe(
            display_chain,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Enter the underlying and click Generate Option Chain."
        )


# ============================================================
# TAB 4: OPEN POSITIONS
# ============================================================

with tab4:

    st.subheader("Open Positions")

    positions = get_trade_dataframe()

    if not positions.empty:

        positions = positions[
            positions["Status"] == "OPEN"
        ].copy()

    if not positions.empty:

        st.dataframe(
            positions[
                [
                    "Trade ID",
                    "Underlying",
                    "Segment",
                    "Contract",
                    "Strategy",
                    "Side",
                    "Lots",
                    "Lot Size",
                    "Entry Price",
                    "Mark Price",
                    "P&L",
                    "Status"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown("### Update Position Market Prices")

        for trade in st.session_state.trades:

            if trade["Status"] != "OPEN":
                continue

            with st.expander(
                f"{trade['Underlying']} | {trade['Contract']} | {trade['Trade ID']}"
            ):

                new_mark = st.number_input(
                    "Current Market Price",
                    min_value=0.0,
                    value=float(trade["Mark Price"]),
                    key=f"mark_{trade['Trade ID']}"
                )

                if st.button(
                    "UPDATE PRICE",
                    key=f"update_{trade['Trade ID']}"
                ):

                    trade["Mark Price"] = float(new_mark)

                    st.success("Position price updated.")

                    st.rerun()

                st.caption(
                    "For cash positions, use Refresh Cash Prices to retrieve the latest available quote."
                )

                if trade["Segment"] == "CASH":

                    if st.button(
                        "FETCH LATEST CASH PRICE",
                        key=f"fetch_{trade['Trade ID']}"
                    ):

                        price = get_cash_price(
                            trade["Underlying"]
                        )

                        if price is not None:

                            trade["Mark Price"] = float(price)

                            st.success(
                                f"Price updated to ₹{price:,.2f}"
                            )

                            st.rerun()

                        else:

                            st.error("Price could not be fetched.")

                close_price = st.number_input(
                    "Exit Price to Close Position",
                    min_value=0.0,
                    value=0.0,
                    key=f"exit_{trade['Trade ID']}"
                )

                if st.button(
                    "CLOSE POSITION",
                    key=f"close_{trade['Trade ID']}"
                ):

                    if close_price <= 0:

                        st.error("Enter a valid exit price.")

                    else:

                        trade["Exit Price"] = float(close_price)

                        trade["Status"] = "CLOSED"

                        st.success("Position closed.")

                        st.rerun()

    else:

        st.info("No open positions.")


# ============================================================
# TAB 5: PORTFOLIO ANALYSIS
# ============================================================

with tab5:

    st.subheader("Portfolio Analysis")

    analysis_df = get_trade_dataframe()

    if not analysis_df.empty:

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### P&L by Segment")

            segment_pnl = (
                analysis_df.groupby("Segment")["P&L"]
                .sum()
            )

            st.bar_chart(segment_pnl)

        with col2:

            st.markdown("### P&L by Strategy")

            strategy_pnl = (
                analysis_df.groupby("Strategy")["P&L"]
                .sum()
            )

            st.bar_chart(strategy_pnl)

        st.divider()

        st.markdown("### Portfolio Allocation")

        allocation = (
            analysis_df[
                analysis_df["Status"] == "OPEN"
            ]
            .groupby("Underlying")["Exposure"]
            .sum()
        )

        if not allocation.empty:

            st.bar_chart(allocation)

        else:

            st.info("No open portfolio exposure.")

        st.divider()

        st.markdown("### Complete Performance Table")

        performance = (
            analysis_df.groupby("Segment")
            .agg(
                Total_Trades=("Trade ID", "count"),
                Total_PnL=("P&L", "sum")
            )
            .reset_index()
        )

        st.dataframe(
            performance,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Add trades to generate portfolio analytics.")


# ============================================================
# TAB 6: TRADE HISTORY
# ============================================================

with tab6:

    st.subheader("Complete Trade History")

    history = get_trade_dataframe()

    if not history.empty:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        csv = history.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "DOWNLOAD TRADE HISTORY",
            csv,
            "paper_trading_history.csv",
            "text/csv"
        )

    else:

        st.info("No trades recorded yet.")


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "INDIAN MARKET PAPER TRADING TERMINAL | "
    "Virtual trades only | Not connected to a broker"
)
