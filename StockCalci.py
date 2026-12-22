
import streamlit as st

# ---------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="Stock P&L Calculator",
    page_icon="📈",
    layout="wide"
)

# ---------------------------------------
# CUSTOM CSS
# ---------------------------------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #071426, #102A4C, #0B1D35);
    color: #FFFFFF;
}

/* Content width */
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}

/* Main title */
.main-title {
    text-align: center;
    font-size: 40px;
    font-weight: 800;
    color: #D9AD50;
}

.subtitle {
    text-align: center;
    color: #B8C7DC;
    font-size: 16px;
    margin-bottom: 30px;
}

/* Section heading */
.section-title {
    color: #E5B95C;
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 15px;
}

/* Input cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #102A4C;
    border: 1px solid #29466A;
    border-radius: 16px;
    padding: 20px;
}

/* Input labels */
label {
    color: #E6EDF7 !important;
    font-weight: 600 !important;
}

/* Input fields */
div[data-baseweb="input"] {
    background-color: #FFFFFF;
    border-radius: 8px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #17365D, #204B79);
    border: 1px solid #D9AD50;
    border-radius: 14px;
    padding: 20px;
}

div[data-testid="stMetricLabel"] {
    color: #D9AD50 !important;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 26px;
}

/* Result card */
.result-card {
    background: linear-gradient(120deg, #102A4C, #17365D);
    border: 2px solid #D9AD50;
    border-radius: 18px;
    padding: 30px;
    text-align: center;
    margin-top: 20px;
}

.result-label {
    color: #D9AD50;
    font-size: 18px;
    font-weight: 600;
}

.result-value {
    color: #FFFFFF;
    font-size: 42px;
    font-weight: 800;
    margin: 12px 0;
}

.footer {
    text-align: center;
    color: #91A7C2;
    margin-top: 35px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------
# HEADER
# ---------------------------------------

st.markdown(
    '<div class="main-title">📈 STOCK P&L CALCULATOR</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Calculate your trading profit and loss instantly</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------------------------------
# INPUT SECTION
# ---------------------------------------

st.markdown(
    '<div class="section-title">💼 Trade Details</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3, gap="large")

with col1:
    with st.container(border=True):
        st.markdown("### 🟡 Buy Details")

        buy_price = st.number_input(
            "Buy Price (₹)",
            min_value=0.01,
            value=100.0,
            step=1.0
        )

with col2:
    with st.container(border=True):
        st.markdown("### 🟡 Sell Details")

        sell_price = st.number_input(
            "Sell Price (₹)",
            min_value=0.01,
            value=120.0,
            step=1.0
        )

with col3:
    with st.container(border=True):
        st.markdown("### 🟡 Quantity")

        quantity = st.number_input(
            "Number of Shares",
            min_value=1,
            value=100,
            step=1
        )


# ---------------------------------------
# P&L CALCULATIONS
# ---------------------------------------

investment = buy_price * quantity

selling_value = sell_price * quantity

profit_loss = selling_value - investment

if investment > 0:
    return_percentage = (profit_loss / investment) * 100
else:
    return_percentage = 0


# ---------------------------------------
# RESULT SECTION
# ---------------------------------------

st.divider()

st.markdown(
    '<div class="section-title">📊 Trading Performance</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Total Investment",
        value=f"₹{investment:,.2f}"
    )

with col2:
    st.metric(
        label="Selling Value",
        value=f"₹{selling_value:,.2f}"
    )

with col3:
    st.metric(
        label="Return (%)",
        value=f"{return_percentage:.2f}%",
        delta=f"{return_percentage:.2f}%"
    )


# ---------------------------------------
# PROFIT / LOSS DISPLAY
# ---------------------------------------

st.markdown("### 💰 Final Profit / Loss")

if profit_loss > 0:

    st.metric(
        label="NET PROFIT",
        value=f"₹{profit_loss:,.2f}",
        delta=f"+{return_percentage:.2f}%"
    )

elif profit_loss < 0:

    st.metric(
        label="NET LOSS",
        value=f"₹{profit_loss:,.2f}",
        delta=f"{return_percentage:.2f}%",
        delta_color="inverse"
    )

else:

    st.metric(
        label="BREAK EVEN",
        value="₹0.00",
        delta="0.00%"
    )


# ---------------------------------------
# TRADE SUMMARY
# ---------------------------------------

st.divider()

st.markdown(
    '<div class="section-title">📋 Trade Summary</div>',
    unsafe_allow_html=True
)

summary1, summary2 = st.columns(2)

with summary1:
    st.write(f"**Buy Price:** ₹{buy_price:,.2f}")
    st.write(f"**Sell Price:** ₹{sell_price:,.2f}")
    st.write(f"**Quantity:** {quantity:,.0f} shares")

with summary2:
    st.write(f"**Total Investment:** ₹{investment:,.2f}")
    st.write(f"**Selling Value:** ₹{selling_value:,.2f}")
    st.write(f"**Price Difference:** ₹{sell_price - buy_price:,.2f}")


# ---------------------------------------
# FOOTER
# ---------------------------------------

st.markdown("""
<div class="footer">
    STOCK P&L CALCULATOR | TRADE SMART • ANALYSE BETTER
    <br><br>
    Note: Brokerage, STT, GST, stamp duty and other trading charges are excluded.
</div>
""", unsafe_allow_html=True)
