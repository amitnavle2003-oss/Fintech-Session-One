
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="SIP Calculator",
    page_icon="💰",
    layout="centered"
)

# Application title
st.title("💰 SIP Calculator")
st.write("Estimation of future value.")
st.write("By- Amit Navle.")

st.divider()

# User inputs
st.subheader("Investment Details")

monthly_investment = st.number_input(
    "Monthly Investment (₹)",
    min_value=500,
    max_value=100000000000000,
    value=5000,
    step=500
)

investment_years = st.slider(
    "Investment Period (Years)",
    min_value=1,
    max_value=40,
    value=10
)

expected_return = st.slider(
    "Expected Annual Return (%)",
    min_value=1.0,
    max_value=30.0,
    value=12.0,
    step=0.5
)

# SIP calculations
monthly_rate = expected_return / (12 * 100)
total_months = investment_years * 12

if monthly_rate > 0:
    future_value = monthly_investment * (
        ((1 + monthly_rate) ** total_months - 1)
        / monthly_rate
    ) * (1 + monthly_rate)
else:
    future_value = monthly_investment * total_months

# Investment calculations
total_investment = monthly_investment * total_months
estimated_returns = future_value - total_investment

# Display results
st.divider()
st.subheader("Your SIP Returns")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        label="Total Investment",
        value=f"₹{total_investment:,.0f}"
    )

with col2:
    st.metric(
        label="Estimated Returns",
        value=f"₹{estimated_returns:,.0f}"
    )

st.metric(
    label="Final Maturity Value",
    value=f"₹{future_value:,.0f}",
    delta=f"{(estimated_returns / total_investment) * 100:.2f}% gain"
)

st.divider()

# Additional information
st.subheader("Investment Summary")

st.write(f"**Monthly SIP:** ₹{monthly_investment:,.0f}")
st.write(f"**Investment Duration:** {investment_years} years")
st.write(f"**Expected Annual Return:** {expected_return}%")
st.write(f"**Total Number of Instalments:** {total_months}")

st.caption(
    "Note: This calculator assumes a constant monthly return "
    "based on the expected annual rate. Actual mutual fund returns "
    "are market-linked and are not guaranteed."
)
