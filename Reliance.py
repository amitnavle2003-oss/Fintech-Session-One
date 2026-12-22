
import streamlit as st
import pandas as pd
import yfinance as yf
import requests

from io import StringIO
from datetime import timedelta


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="NSE Stock Market Dashboard",
    page_icon="📈",
    layout="wide"
)


# ==================================================
# 2. DASHBOARD DESIGN
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1220;
    color: #FFFFFF;
}

h1, h2, h3 {
    color: #F5C451 !important;
}

.stMetric {
    background-color: #172338;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #293B55;
}

div[data-baseweb="select"] {
    background-color: #172338;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. LOAD NSE STOCK DIRECTORY
# ==================================================

@st.cache_data(ttl=86400)
def load_nse_stocks():

    url = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "*/*",
        "Referer": "https://www.nseindia.com/"
    }

    try:

        session = requests.Session()

        session.get(
            "https://www.nseindia.com/",
            headers=headers,
            timeout=15
        )

        response = session.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        stocks = pd.read_csv(StringIO(response.text))

        stocks.columns = stocks.columns.str.strip().str.upper()

        stocks["SERIES"] = stocks["SERIES"].astype(str).str.strip()

        stocks = stocks[stocks["SERIES"] == "EQ"]

        stocks = stocks[
            ["SYMBOL", "NAME OF COMPANY"]
        ].dropna()

        stocks["SYMBOL"] = (
            stocks["SYMBOL"].astype(str).str.strip()
        )

        stocks["NAME OF COMPANY"] = (
            stocks["NAME OF COMPANY"].astype(str).str.strip()
        )

        stocks = stocks.sort_values("SYMBOL")

        return stocks.drop_duplicates(subset="SYMBOL")

    except Exception as e:

        st.error(f"Unable to load NSE stock directory: {e}")

        return pd.DataFrame(
            columns=["SYMBOL", "NAME OF COMPANY"]
        )


# ==================================================
# 4. DASHBOARD TITLE
# ==================================================

st.title("📈 NSE Stock Market Dashboard")

st.caption(
    "Explore historical prices of NSE-listed companies."
)

st.divider()


# ==================================================
# 5. SEARCHABLE NSE STOCK DROPDOWN
# ==================================================

st.subheader("🔍 Search NSE Stocks")

stocks = load_nse_stocks()

selected_symbol = None

if not stocks.empty:

    stock_options = {
        f"{row['SYMBOL']} | {row['NAME OF COMPANY']}": row["SYMBOL"]
        for _, row in stocks.iterrows()
    }

    selected_stock = st.selectbox(
        "Search or select an NSE stock",

        options=list(stock_options.keys()),

        index=None,

        placeholder="Type first 3 letters, e.g. REL, TCS, HDF...",

        help="Click the dropdown and type the stock symbol or company name."
    )

    if selected_stock:

        selected_symbol = stock_options[selected_stock]

        st.success(
            f"Selected stock: {selected_symbol}.NS"
        )

else:

    st.error(
        "NSE stock list could not be loaded. Please refresh and try again."
    )


st.divider()


# ==================================================
# 6. DATE SELECTION
# ==================================================

if selected_symbol:

    st.subheader("📅 Select Date Range")

    col1, col2 = st.columns(2)

    with col1:

        start_date = st.date_input(
            "Start Date",
            value=pd.Timestamp.today().date() - timedelta(days=365)
        )

    with col2:

        end_date = st.date_input(
            "End Date",
            value=pd.Timestamp.today().date()
        )


    # ==================================================
    # 7. FETCH STOCK PRICE DATA
    # ==================================================

    if start_date >= end_date:

        st.warning("End date must be after start date.")

    else:

        ticker = selected_symbol + ".NS"

        with st.spinner(f"Fetching {selected_symbol} stock data..."):

            try:

                data = yf.download(
                    ticker,
                    start=start_date,
                    end=end_date + timedelta(days=1),
                    auto_adjust=True,
                    progress=False,
                    threads=False
                )

                if data.empty:

                    st.error(
                        "No stock price data found. Please check the stock symbol or date range."
                    )

                else:

                    # Handle both normal and MultiIndex Yahoo Finance data
                    close = data["Close"]

                    if isinstance(close, pd.DataFrame):

                        close = close.iloc[:, 0]

                    close = pd.to_numeric(
                        close,
                        errors="coerce"
                    ).dropna()

                    if close.empty:

                        st.error(
                            "Closing price data is unavailable for this stock."
                        )

                    else:

                        # ==================================================
                        # 8. CALCULATE STOCK METRICS
                        # ==================================================

                        latest_price = float(close.iloc[-1])

                        first_price = float(close.iloc[0])

                        highest_price = float(close.max())

                        lowest_price = float(close.min())

                        change = latest_price - first_price

                        percentage_change = (
                            (latest_price / first_price) - 1
                        ) * 100


                        # ==================================================
                        # 9. STOCK OVERVIEW
                        # ==================================================

                        st.subheader(
                            f"{selected_symbol} Stock Overview"
                        )

                        st.caption(
                            f"NSE Ticker: {ticker}"
                        )


                        # ==================================================
                        # 10. DISPLAY METRICS
                        # ==================================================

                        c1, c2, c3, c4 = st.columns(4)

                        c1.metric(
                            "Latest Price",
                            f"₹{latest_price:,.2f}"
                        )

                        c2.metric(
                            "Period Change",
                            f"₹{change:,.2f}",
                            f"{percentage_change:.2f}%"
                        )

                        c3.metric(
                            "Highest Price",
                            f"₹{highest_price:,.2f}"
                        )

                        c4.metric(
                            "Lowest Price",
                            f"₹{lowest_price:,.2f}"
                        )


                        # ==================================================
                        # 11. CORRECTED HISTORICAL PRICE CHART
                        # ==================================================

                        st.divider()

                        st.subheader(
                            "📊 Historical Stock Price"
                        )

                        # Create a clean chart DataFrame
                        chart_data = pd.DataFrame({

                            "Date": pd.to_datetime(close.index),

                            "Close": close.to_numpy()

                        })

                        # Remove missing values
                        chart_data = chart_data.dropna()

                        # Sort dates
                        chart_data = chart_data.sort_values("Date")

                        # Display chart
                        if not chart_data.empty:

                            st.line_chart(
                                data=chart_data,
                                x="Date",
                                y="Close",
                                height=450,
                                use_container_width=True
                            )

                        else:

                            st.warning(
                                "No closing price data available to display."
                            )


                        # ==================================================
                        # 12. HISTORICAL DATA TABLE
                        # ==================================================

                        st.divider()

                        with st.expander(
                            "View Historical Price Data"
                        ):

                            historical_data = data.copy()

                            historical_data.index.name = "Date"

                            st.dataframe(
                                historical_data,
                                use_container_width=True
                            )

            except Exception as e:

                st.error(
                    f"Error fetching stock data: {e}"
                )

else:

    st.info(
        "Select a stock from the dropdown above to view its price chart."
    )


# ==================================================
# 13. FOOTER
# ==================================================

st.divider()

st.caption(
    "Data source: Yahoo Finance | Stock directory: NSE India"
)
