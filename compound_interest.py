
import streamlit as st

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Smart FD Calculator",
    page_icon="💎",
    layout="wide"
)

# -----------------------------------
# CUSTOM CSS
# -----------------------------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #10172A, #172554, #312E81);
    color: white;
}

/* Main content width */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1100px;
}

/* Main heading */
.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 5px;
}

.sub-title {
    text-align: center;
    color: #C7D2FE;
    font-size: 17px;
    margin-bottom: 30px;
}

/* Section headings */
.section-title {
    color: #67E8F9;
    font-size: 22px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 15px;
}

/* Input area */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 18px;
    padding: 20px;
}

/* Input labels */
label, .stSelectbox label, .stNumberInput label {
    color: #E0E7FF !important;
    font-weight: 600 !important;
}

/* Input fields */
div[data-baseweb="input"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

div[data-baseweb="select"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Radio buttons */
.stRadio label {
    color: #FFFFFF !important;
}

/* Slider */
.stSlider {
    padding-top: 10px;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1E3A8A, #4338CA);
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #6366F1;
}

div[data-testid="stMetricLabel"] {
    color: #C7D2FE !important;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 27px;
}

/* Maturity card */
.result-card {
    background: linear-gradient(120deg, #0F766E, #059669);
    padding: 30px;
    border-radius: 20px;
    text-align: center;
    margin-top: 20px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.25);
}

.result-label {
    color: #D1FAE5;
    font-size: 18px;
}

.result-value {
    color: #FFFFFF;
    font-size: 42px;
    font-weight: 800;
    margin-top: 10px;
}

/* Footer */
.footer {
    color: #A5B4FC;
    text-align: center;
    font-size: 13px;
    margin-top: 35px;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------
# HEADER
# -----------------------------------

st.markdown(
    '<div class="main-title">💎 Smart FD Calculator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Plan your investment. Calculate your growth. Build your future.</div>',
    unsafe_allow_html=True
)

st.divider()


# -----------------------------------
# INPUT SECTION
# -----------------------------------

left, right = st.columns([1, 1], gap="large")

with left:

    with st.container(border=True):

        st.markdown(
            '<div class="section-title">💰 Investment Details</div>',
            unsafe_allow_html=True
        )

        investment_type = st.radio(
            "Select Investment Type",
            ["Fixed Deposit", "Compound Interest"],
            horizontal=True
        )

        principal = st.number_input(
            "Investment Amount (₹)",
            min_value=1000,
            max_value=100000000,
            value=100000,
            step=5000
        )

        rate = st.number_input(
            "Annual Interest Rate (%)",
            min_value=0.0,
            max_value=30.0,
            value=7.0,
            step=0.25
        )

        years = st.slider(
            "Investment Duration (Years)",
            min_value=1,
            max_value=30,
            value=5
        )

with right:

    with st.container(border=True):

        st.markdown(
            '<div class="section-title">⚙️ Interest Settings</div>',
            unsafe_allow_html=True
        )

        frequency = st.selectbox(
            "Compounding Frequency",
            ["Annually", "Half-Yearly", "Quarterly", "Monthly"]
        )

        frequency_values = {
            "Annually": 1,
            "Half-Yearly": 2,
            "Quarterly": 4,
            "Monthly": 12
        }

        n = frequency_values[frequency]

        st.info(
            f"""
            **Your selected settings**

            - Investment: ₹{principal:,.0f}
            - Interest rate: {rate}%
            - Duration: {years} years
            - Compounding: {frequency}
            """
        )


# -----------------------------------
# CALCULATIONS
# -----------------------------------

amount = principal * (1 + rate / (100 * n)) ** (n * years)

interest = amount - principal

growth = (interest / principal) * 100


# -----------------------------------
# RESULTS SECTION
# -----------------------------------

st.divider()

st.markdown(
    '<div class="section-title">📊 Your Investment Summary</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Initial Investment",
        f"₹{principal:,.0f}"
    )

with col2:
    st.metric(
        "Interest Earned",
        f"₹{interest:,.2f}"
    )

with col3:
    st.metric(
        "Total Growth",
        f"{growth:.2f}%"
    )


# -----------------------------------
# FINAL MATURITY VALUE
# -----------------------------------

st.markdown(
    f"""
    <div class="result-card">
        <div class="result-label">🎯 Estimated Maturity Amount</div>
        <div class="result-value">₹{amount:,.2f}</div>
        <div class="result-label">
            Your investment after {years} years
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# -----------------------------------
# FOOTER
# -----------------------------------

st.markdown(
    """
    <div class="footer">
        SMART FD CALCULATOR | Plan Smart. Invest Smart.<br><br>
        Calculations are estimates. Actual FD returns depend on bank rules.
    </div>
    """,
    unsafe_allow_html=True
)

