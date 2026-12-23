"""
WEALTH MANAGER — INDIA
A Streamlit wealth-management workspace with:
- Portfolio overview and asset allocation
- Product catalogue: equity, debt, real estate, insurance, mutual funds,
  PMS, AIF and private equity
- Portfolio holdings, transactions, return calculations and rebalancing
- Risk analytics: volatility, Sharpe ratio, drawdown, concentration and
  scenario stress testing
- Indian tax-estimation workspace with editable assumptions
- Lifecycle planning from age 15 to 100 across accumulation, transition,
  and distribution phases
- Goals, funding gaps, suggested savings and goal timelines
- Client profile, service catalogue, reports and data export

IMPORTANT:
This is an educational planning and demonstration application, not a
regulated investment-advice system, tax filing system, insurance quotation
engine, or substitute for a SEBI-registered investment adviser, tax
professional, actuary, or legal professional.

Tax rates and rules can change through legislation, notifications,
court decisions, product terms and the user's facts. The tax workspace
therefore uses editable assumptions and clearly labels estimates.
Before deploying to clients, have every tax rule, product disclosure,
suitability control, data-security measure and calculation independently
reviewed and updated for the relevant financial year.

Run:
    pip install streamlit pandas numpy plotly
    streamlit run wealth_manager_dashboard.py
"""

from __future__ import annotations

import io
import json
import math
import textwrap
from dataclasses import dataclass, asdict
from datetime import date, datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =============================================================================
# 1. APPLICATION CONFIGURATION
# =============================================================================

APP_TITLE = "443 Wealth | Wealth Management"
APP_SUBTITLE = "A considered view of wealth, risk and life's next chapters"
APP_VERSION = "1.0.0"
CURRENCY = "₹"
DEFAULT_INFLATION = 0.06
DEFAULT_RISK_FREE = 0.065
GOLD = "#B8954B"
GOLD_DARK = "#8C6A25"
GOLD_PALE = "#F5EBD4"
INK = "#20242B"
MUTED = "#475467"
PAPER = "#FFFFFF"
CANVAS = "#F7F7F4"
BORDER = "#E8E5DD"
SUCCESS = "#287A55"
WARNING = "#A66B16"
DANGER = "#B54747"
BLUE = "#486581"

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# 2. STYLING — WHITE-FIRST, GOLD-ACCENTED DESIGN SYSTEM
# =============================================================================

def inject_global_css() -> None:
    """Apply a consistent white-and-gold visual language."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

        :root {{
            --paper: {PAPER};
            --canvas: {CANVAS};
            --gold: {GOLD};
            --gold-dark: {GOLD_DARK};
            --ink: {INK};
            --muted: {MUTED};
            --border: {BORDER};
        }}
        html, body, [class*="css"] {{
            font-family: 'DM Sans', sans-serif;
            color: var(--ink);
        }}
        .stApp {{
            background: var(--canvas);
        }}
        [data-testid="stSidebar"] {{
            background: #FFFFFF;
            border-right: 1px solid var(--border);
        }}
        [data-testid="stSidebar"] * {{
            color: var(--ink);
        }}
        .block-container {{
            padding-top: 1.6rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }}
        h1, h2, h3 {{
            color: var(--ink);
            letter-spacing: -0.025em;
        }}
        h1, h2 {{
            font-family: 'Playfair Display', serif;
        }}
        .hero {{
            background: linear-gradient(115deg, #FFFFFF 0%, #FBF8F0 100%);
            border: 1px solid #E9E0CC;
            border-radius: 18px;
            padding: 1.5rem 1.7rem;
            margin-bottom: 1.1rem;
        }}
        .hero-kicker {{
            color: var(--gold-dark);
            text-transform: uppercase;
            letter-spacing: .16em;
            font-size: .72rem;
            font-weight: 700;
        }}
        .hero-title {{
            color: var(--ink);
            font-family: 'Playfair Display', serif;
            font-size: 2.05rem;
            line-height: 1.15;
            margin: .35rem 0;
        }}
        .hero-subtitle {{
            color: var(--muted);
            font-size: .94rem;
        }}
        .section-kicker {{
            color: var(--gold-dark);
            font-size: .72rem;
            letter-spacing: .14em;
            text-transform: uppercase;
            font-weight: 700;
            margin-bottom: .2rem;
        }}
        .metric-card {{
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1rem 1.1rem;
            min-height: 116px;
        }}
        .metric-label {{
            color: var(--muted);
            font-size: .78rem;
            font-weight: 600;
        }}
        .metric-value {{
            color: var(--ink);
            font-size: 1.55rem;
            font-weight: 700;
            margin-top: .28rem;
        }}
        .metric-note {{
            color: var(--muted);
            font-size: .75rem;
            margin-top: .18rem;
        }}
        .gold-rule {{
            height: 2px;
            width: 56px;
            background: var(--gold);
            border-radius: 4px;
            margin: .5rem 0 1rem 0;
        }}
        .info-panel {{
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-left: 4px solid var(--gold);
            border-radius: 12px;
            padding: .9rem 1rem;
            color: var(--ink);
        }}
        .phase-pill {{
            display: inline-block;
            padding: .25rem .65rem;
            border-radius: 999px;
            background: {GOLD_PALE};
            color: {GOLD_DARK};
            font-size: .72rem;
            font-weight: 700;
        }}
        .small-muted {{
            color: var(--muted);
            font-size: .82rem;
        }}
        .stButton > button {{
            border-radius: 9px;
            border: 1px solid #C7A65D;
            background: #B8954B;
            color: white;
            font-weight: 600;
            min-height: 2.55rem;
        }}
        .stButton > button:hover {{
            background: #8C6A25;
            border-color: #8C6A25;
            color: white;
        }}
        .stDownloadButton > button {{
            border-radius: 9px;
            border: 1px solid #C7A65D;
            background: white;
            color: #6D511D;
            font-weight: 600;
        }}
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        textarea {{
            border-radius: 9px !important;
        }}
        [data-testid="stMetric"] {{
            background: white;
            border: 1px solid var(--border);
            padding: 14px;
            border-radius: 12px;
        }}
        [data-testid="stMetricLabel"] {{
            color: var(--muted);
        }}
        [data-testid="stMetricValue"] {{
            color: var(--ink);
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            border-bottom: 1px solid var(--border);
        }}
        .stTabs [data-baseweb="tab"] {{
            padding: 10px 14px;
        }}
        .stTabs [aria-selected="true"] {{
            color: {GOLD_DARK} !important;
            border-bottom-color: {GOLD} !important;
        }}

        /* -----------------------------------------------------------------
           ACCESSIBILITY / CONTRAST OVERRIDES
           White surfaces use near-black text; muted text remains dark enough
           to read. Native Streamlit widgets are explicitly covered because
           their default theme can otherwise introduce pale grey text.
        ------------------------------------------------------------------ */
        html, body, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] span,
        [data-testid="stMain"] label,
        [data-testid="stMain"] div {{
            color: {INK};
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        .stMarkdown, .stMarkdown p, .stMarkdown li,
        .stCaption, small {{
            color: #344054;
        }}

        h1, h2, h3, h4, h5, h6,
        [data-testid="stHeader"] *,
        [data-testid="stSubheader"] * {{
            color: #20242B !important;
        }}

        /* Sidebar */
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] section,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] div {{
            color: #20242B;
        }}
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
            color: #475467 !important;
        }}

        /* Form labels and controls */
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] *,
        [data-testid="stMarkdownContainer"] label,
        .stTextInput label,
        .stNumberInput label,
        .stSelectbox label,
        .stMultiSelect label,
        .stSlider label,
        .stDateInput label,
        .stTextArea label,
        .stRadio label,
        .stCheckbox label,
        .stFileUploader label {{
            color: #20242B !important;
            font-weight: 600 !important;
        }}

        /* Explicit input surfaces: dark text on a light background while typing. */
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stDateInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea {{
            background: #FFFFFF !important;
            color: #20242B !important;
            -webkit-text-fill-color: #20242B !important;
            caret-color: #20242B !important;
            border-color: #C9C4B8 !important;
            opacity: 1 !important;
        }}
        [data-testid="stTextInput"] input:focus,
        [data-testid="stNumberInput"] input:focus,
        [data-testid="stDateInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus,
        [data-baseweb="input"] input:focus,
        [data-baseweb="textarea"] textarea:focus {{
            background: #FFFFFF !important;
            color: #20242B !important;
            -webkit-text-fill-color: #20242B !important;
            border-color: #98752F !important;
            box-shadow: 0 0 0 1px #98752F !important;
        }}
        input, textarea,
        div[data-baseweb="input"] input,
        div[data-baseweb="textarea"] textarea,
        div[data-baseweb="select"] *,
        [data-baseweb="popover"] *,
        [role="listbox"] *,
        [role="option"] {{
            color: #20242B !important;
            -webkit-text-fill-color: #20242B !important;
        }}

        input::placeholder,
        textarea::placeholder {{
            color: #667085 !important;
            -webkit-text-fill-color: #667085 !important;
            opacity: 1 !important;
        }}

        /* Select controls: force a light, clickable surface in both the
           sidebar and main page. Streamlit's dark theme can otherwise leave
           a dark control with dark selected text. */
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
        [data-baseweb="select"] > div {{
            background-color: #FFFFFF !important;
            color: #20242B !important;
            border: 1px solid #C9C4B8 !important;
            border-radius: 9px !important;
            min-height: 42px !important;
            box-shadow: none !important;
        }}
        [data-testid="stSelectbox"] [data-baseweb="select"] span,
        [data-testid="stSelectbox"] [data-baseweb="select"] div,
        [data-testid="stMultiSelect"] [data-baseweb="select"] span,
        [data-testid="stMultiSelect"] [data-baseweb="select"] div {{
            color: #20242B !important;
            -webkit-text-fill-color: #20242B !important;
        }}
        [data-testid="stSelectbox"] [data-baseweb="select"] svg,
        [data-testid="stMultiSelect"] [data-baseweb="select"] svg {{
            fill: #20242B !important;
            color: #20242B !important;
        }}
        [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {{
            border-color: #98752F !important;
            box-shadow: 0 0 0 1px #98752F !important;
        }}

        /* Select menus and dropdown options */
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-baseweb="menu"],
        [role="listbox"] {{
            background: #FFFFFF !important;
            color: #20242B !important;
            border: 1px solid #E2DED4 !important;
        }}
        [role="option"],
        [data-baseweb="menu"] li {{
            background: #FFFFFF !important;
            color: #20242B !important;
            -webkit-text-fill-color: #20242B !important;
        }}
        [role="option"]:hover,
        [role="option"][aria-selected="true"],
        [data-baseweb="menu"] li:hover {{
            background: #F5EBD4 !important;
            color: #20242B !important;
        }}

        /* Dataframes and editable tables */
        [data-testid="stDataFrame"],
        [data-testid="stDataEditor"],
        [data-testid="stDataFrame"] *,
        [data-testid="stDataEditor"] * {{
            color: #20242B !important;
        }}
        [data-testid="stDataFrame"],
        [data-testid="stDataEditor"] {{
            background: #FFFFFF !important;
            border: 1px solid #E2DED4 !important;
            border-radius: 10px !important;
        }}

        /* Metrics */
        [data-testid="stMetric"],
        [data-testid="stMetric"] *,
        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"],
        [data-testid="stMetricDelta"] {{
            color: #20242B !important;
        }}
        [data-testid="stMetricLabel"] {{
            color: #475467 !important;
        }}

        /* Tabs, expanders and containers */
        .stTabs [data-baseweb="tab"],
        .stTabs [data-baseweb="tab"] p {{
            color: #344054 !important;
            font-weight: 600 !important;
        }}
        .stTabs [aria-selected="true"],
        .stTabs [aria-selected="true"] p {{
            color: #765719 !important;
        }}
        [data-testid="stExpander"],
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] details {{
            color: #20242B !important;
        }}

        /* Alerts: preserve legible text on Streamlit's tinted surfaces */
        [data-testid="stAlert"] *,
        [data-testid="stNotification"] * {{
            color: #20242B !important;
        }}

        /* Disabled controls should still be readable */
        input:disabled,
        textarea:disabled,
        button:disabled,
        [aria-disabled="true"] {{
            color: #475467 !important;
            -webkit-text-fill-color: #475467 !important;
            opacity: 1 !important;
        }}

        /* Buttons keep deliberate contrast on gold and white */
        .stButton > button {{
            color: #FFFFFF !important;
            background: #98752F !important;
            border-color: #98752F !important;
        }}
        .stButton > button:hover {{
            color: #FFFFFF !important;
            background: #765719 !important;
            border-color: #765719 !important;
        }}
        .stDownloadButton > button {{
            color: #624813 !important;
            background: #FFFFFF !important;
            border: 1px solid #98752F !important;
        }}
        .stDownloadButton > button:hover {{
            color: #FFFFFF !important;
            background: #765719 !important;
        }}

        /* Gold labels and helper copy remain dark, not pale gold */
        .hero-kicker, .section-kicker, .phase-pill {{
            color: #765719 !important;
        }}
        .hero-subtitle, .metric-label, .metric-note, .small-muted {{
            color: #475467 !important;
        }}
        .metric-value, .hero-title, .info-panel {{
            color: #20242B !important;
        }}

        /* Links are visibly distinguishable on white */
        a, a:visited {{
            color: #765719 !important;
            text-decoration-color: #B8954B !important;
        }}
        a:hover {{
            color: #4E3A12 !important;
        }}

        footer {{visibility: hidden;}}
        #MainMenu {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str, kicker: str = "443 WEALTH") -> None:
    """Render the page's editorial heading."""
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-kicker">{kicker}</div>
          <div class="hero-title">{title}</div>
          <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_heading(title: str, subtitle: Optional[str] = None) -> None:
    st.markdown(f"### {title}")
    st.markdown('<div class="gold-rule"></div>', unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)


def metric_card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def inr(value: float, decimals: int = 0) -> str:
    """Format a number in Indian rupee notation."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = 0.0
    if abs(number) >= 1_00_00_000:
        return f"₹{number / 1_00_00_000:,.{decimals}f} Cr"
    if abs(number) >= 1_00_000:
        return f"₹{number / 1_00_000:,.{decimals}f} L"
    return f"₹{number:,.{decimals}f}"


def percentage(value: float, decimals: int = 1) -> str:
    return f"{value:.{decimals}f}%"


# =============================================================================
# 3. PRODUCT AND SERVICE REFERENCE DATA
# =============================================================================

ASSET_CATEGORIES = [
    "Equity",
    "Debt",
    "Real Estate",
    "Insurance",
    "Mutual Funds",
    "PMS",
    "AIF",
    "Private Equity",
    "Cash & Alternatives",
]

PRODUCT_CATALOGUE = {
    "Equity": {
        "description": "Direct ownership in listed companies.",
        "examples": ["Large-cap shares", "Mid-cap shares", "Small-cap shares", "Dividend stocks"],
        "return_driver": "Earnings growth, valuation changes and dividends",
        "risk": "Market, business, liquidity and concentration risk",
        "liquidity": "Generally high for actively traded securities",
        "horizon": "5+ years",
        "tax_bucket": "Listed equity",
    },
    "Debt": {
        "description": "Loans to governments, companies and other issuers.",
        "examples": ["Government securities", "SDLs", "Corporate bonds", "T-bills", "NCDs"],
        "return_driver": "Coupon, yield movement and reinvestment",
        "risk": "Interest-rate, credit, reinvestment and liquidity risk",
        "liquidity": "Varies by instrument and market depth",
        "horizon": "Months to 10+ years",
        "tax_bucket": "Debt instruments",
    },
    "Real Estate": {
        "description": "Direct or pooled exposure to property and rental income.",
        "examples": ["Residential", "Commercial", "REITs", "InvITs", "Land"],
        "return_driver": "Rental yield, occupancy and capital appreciation",
        "risk": "Illiquidity, leverage, vacancy and valuation risk",
        "liquidity": "Low for direct property; exchange liquidity for listed trusts",
        "horizon": "7+ years",
        "tax_bucket": "Immovable property / listed units",
    },
    "Insurance": {
        "description": "Risk-transfer products and selected long-term savings contracts.",
        "examples": ["Term life", "Health", "Personal accident", "Traditional plans", "ULIPs"],
        "return_driver": "Protection benefit; savings component depends on contract",
        "risk": "Coverage gaps, exclusions, insurer and product-cost risk",
        "liquidity": "Contract-specific; surrender may be costly",
        "horizon": "Protection term / policy term",
        "tax_bucket": "Insurance-specific",
    },
    "Mutual Funds": {
        "description": "Pooled investments managed under a scheme mandate.",
        "examples": ["Equity funds", "Debt funds", "Hybrid funds", "Index funds", "Liquid funds"],
        "return_driver": "Underlying securities and fund strategy",
        "risk": "Underlying market, credit, duration and tracking risk",
        "liquidity": "Usually daily for open-ended schemes, subject to terms",
        "horizon": "Scheme-dependent",
        "tax_bucket": "Fund classification and acquisition date",
    },
    "PMS": {
        "description": "Discretionary or non-discretionary managed securities portfolios.",
        "examples": ["Large-cap PMS", "Value PMS", "Growth PMS", "Multi-cap PMS"],
        "return_driver": "Portfolio securities and manager decisions",
        "risk": "Concentration, manager, market and liquidity risk",
        "liquidity": "Mandate and underlying holdings dependent",
        "horizon": "3–5+ years",
        "tax_bucket": "Underlying assets / investor-level treatment",
    },
    "AIF": {
        "description": "Privately pooled investment vehicles under SEBI AIF regulations.",
        "examples": ["Category I", "Category II", "Category III"],
        "return_driver": "Fund strategy and underlying investments",
        "risk": "Illiquidity, leverage, valuation and manager risk",
        "liquidity": "Often restricted by fund life and exit terms",
        "horizon": "5–10+ years",
        "tax_bucket": "Category and pass-through rules",
    },
    "Private Equity": {
        "description": "Ownership exposure in unlisted businesses.",
        "examples": ["Growth equity", "Buyout", "Pre-IPO", "Venture capital"],
        "return_driver": "Business growth, multiple expansion and exit",
        "risk": "Illiquidity, execution, valuation and exit risk",
        "liquidity": "Very low; exit may take years",
        "horizon": "7–12+ years",
        "tax_bucket": "Unlisted equity",
    },
    "Cash & Alternatives": {
        "description": "Liquidity reserves and diversifying exposures.",
        "examples": ["Savings", "FDs", "Gold", "Liquid instruments"],
        "return_driver": "Interest, commodity prices and cash yields",
        "risk": "Inflation, reinvestment and price volatility",
        "liquidity": "Usually high, product-dependent",
        "horizon": "Immediate to medium term",
        "tax_bucket": "Instrument-specific",
    },
}

SERVICE_CATALOGUE = {
    "Investment advisory": [
        "Risk profiling and suitability assessment",
        "Strategic asset allocation",
        "Investment policy statement",
        "Portfolio construction and review",
    ],
    "Portfolio management": [
        "Direct equity and fixed-income monitoring",
        "Mutual fund and managed-account review",
        "Rebalancing and cash-flow planning",
        "Performance attribution",
    ],
    "Financial planning": [
        "Goal-based planning",
        "Retirement and succession planning",
        "Education and family goals",
        "Liquidity and emergency reserve planning",
    ],
    "Risk and protection": [
        "Insurance gap analysis",
        "Concentration and drawdown monitoring",
        "Scenario and stress testing",
        "Contingency planning",
    ],
    "Reporting and coordination": [
        "Consolidated wealth reporting",
        "Tax-document organisation",
        "Coordination with tax and legal professionals",
        "Periodic family wealth reviews",
    ],
}


# =============================================================================
# 4. DEMO DATA AND SESSION STATE
# =============================================================================

def demo_holdings() -> pd.DataFrame:
    """Create a clearly labelled sample portfolio for first-time use."""
    rows = [
        ["H001", "Reliance Industries", "Equity", 120, 2450, 2780, "Listed"],
        ["H002", "HDFC Bank", "Equity", 300, 1450, 1680, "Listed"],
        ["H003", "Government Securities 2033", "Debt", 1000, 101, 104, "Listed"],
        ["H004", "AAA Corporate Bond", "Debt", 500, 1000, 1025, "Unlisted"],
        ["H005", "Commercial Property", "Real Estate", 1, 8500000, 9300000, "Direct"],
        ["H006", "Nifty 50 Index Fund", "Mutual Funds", 1800, 180, 212, "Fund"],
        ["H007", "Flexi Cap Mutual Fund", "Mutual Funds", 2200, 95, 112, "Fund"],
        ["H008", "Balanced PMS", "PMS", 1, 2500000, 2820000, "Managed"],
        ["H009", "Category II AIF", "AIF", 1, 1500000, 1640000, "Managed"],
        ["H010", "Unlisted Growth Company", "Private Equity", 1, 900000, 1080000, "Unlisted"],
        ["H011", "Term + Health Cover", "Insurance", 1, 180000, 180000, "Protection"],
        ["H012", "Bank Savings", "Cash & Alternatives", 1, 350000, 350000, "Cash"],
    ]
    frame = pd.DataFrame(
        rows,
        columns=[
            "ID", "Instrument", "Asset Class", "Units",
            "Cost Price", "Current Price", "Type"
        ],
    )
    frame["Cost Value"] = frame["Units"] * frame["Cost Price"]
    frame["Market Value"] = frame["Units"] * frame["Current Price"]
    frame["Unrealised P&L"] = frame["Market Value"] - frame["Cost Value"]
    frame["Return %"] = np.where(
        frame["Cost Value"] != 0,
        frame["Unrealised P&L"] / frame["Cost Value"] * 100,
        0,
    )
    return frame


def _new_client_record(profile: Dict[str, Any], holdings: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """Create an independent data record for one client."""
    age = int(profile.get("age", 23))
    return {
        "client_profile": dict(profile),
        "holdings": (holdings.copy() if holdings is not None else pd.DataFrame(
            columns=["ID", "Instrument", "Asset Class", "Units", "Cost Price", "Current Price", "Type",
                     "Cost Value", "Market Value", "Unrealised P&L", "Return %"]
        )),
        "goals": default_goals(age),
        "transactions": pd.DataFrame(
            columns=["Date", "Type", "Instrument", "Asset Class", "Amount", "Notes"]
        ),
        "tax_assumptions": default_tax_assumptions(),
    }


def _save_active_client() -> None:
    """Persist the currently displayed page data into the active client record."""
    client_id = st.session_state.get("active_client_id")
    clients = st.session_state.get("clients", {})
    if client_id in clients:
        for key in ("client_profile", "holdings", "goals", "transactions", "tax_assumptions"):
            if key in st.session_state:
                value = st.session_state[key]
                clients[client_id][key] = value.copy() if hasattr(value, "copy") else value


def _load_client(client_id: str) -> None:
    """Load a client's independent profile, portfolio, goals and transactions."""
    record = st.session_state.clients[client_id]
    for key in ("client_profile", "holdings", "goals", "transactions", "tax_assumptions"):
        value = record[key]
        st.session_state[key] = value.copy() if hasattr(value, "copy") else value


def _switch_client() -> None:
    """Streamlit callback: save the old client, then load the newly selected client."""
    previous_id = st.session_state.get("_previous_client_id")
    selected_id = st.session_state.get("active_client_id")
    if previous_id and previous_id in st.session_state.clients:
        for key in ("client_profile", "holdings", "goals", "transactions", "tax_assumptions"):
            if key in st.session_state:
                value = st.session_state[key]
                st.session_state.clients[previous_id][key] = value.copy() if hasattr(value, "copy") else value
    if selected_id in st.session_state.clients:
        _load_client(selected_id)
        st.session_state["_previous_client_id"] = selected_id


def init_state() -> None:
    """Initialise session state and a separate portfolio record for every client."""
    if "clients" not in st.session_state:
        sample_profile = {
            "name": "Sample Client",
            "age": 23,
            "city": "Mumbai",
            "annual_income": 1800000.0,
            "dependants": 0,
            "risk_profile": "Moderate",
            "investment_horizon": 15,
            "retirement_age": 60,
        }
        st.session_state.clients = {
            "client_001": _new_client_record(sample_profile, demo_holdings())
        }
        st.session_state.active_client_id = "client_001"
        st.session_state._previous_client_id = "client_001"

    pending_client_id = st.session_state.pop("_pending_client_id", None)
    if pending_client_id in st.session_state.clients:
        _save_active_client()
        st.session_state.active_client_id = pending_client_id
        st.session_state._previous_client_id = pending_client_id
        _load_client(pending_client_id)

    if st.session_state.get("active_client_id") not in st.session_state.clients:
        st.session_state.active_client_id = next(iter(st.session_state.clients))
        st.session_state._previous_client_id = st.session_state.active_client_id

    # Backward-compatible aliases used throughout the existing pages.
    if "client_profile" not in st.session_state:
        _load_client(st.session_state.active_client_id)
    else:
        _save_active_client()


def default_tax_assumptions() -> Dict[str, float]:
    """Editable illustrative assumptions; not a legal tax determination."""
    return {
        "listed_equity_stcg_rate": 20.0,
        "listed_equity_ltcg_rate": 12.5,
        "listed_equity_ltcg_exemption": 125000.0,
        "unlisted_equity_ltcg_rate": 12.5,
        "unlisted_equity_stcg_rate": 30.0,
        "debt_interest_marginal_rate": 30.0,
        "property_ltcg_rate": 12.5,
        "property_stcg_marginal_rate": 30.0,
        "cess_rate": 4.0,
        "surcharge_rate": 0.0,
    }


def default_goals(age: int) -> pd.DataFrame:
    """Generate a starting goal set based on the selected age."""
    items = []
    if age <= 35:
        items = [
            ["Marriage / family event", age + 5, 1500000, 6.0, "Accumulation", "Lifestyle"],
            ["Own home down payment", age + 8, 4500000, 6.0, "Accumulation", "Housing"],
            ["Higher education / upskilling", age + 3, 800000, 6.0, "Accumulation", "Career"],
            ["Retirement corpus", 60, 50000000, 6.0, "Accumulation", "Retirement"],
        ]
    elif age <= 50:
        items = [
            ["Children's education", min(age + 8, 60), 2500000, 6.0, "Transition", "Education"],
            ["Home upgrade / mortgage reduction", age + 7, 3000000, 6.0, "Transition", "Housing"],
            ["Retirement readiness", 60, 40000000, 6.0, "Transition", "Retirement"],
            ["Family protection reserve", age + 2, 1000000, 6.0, "Transition", "Protection"],
        ]
    else:
        items = [
            ["Retirement income reserve", age + 2, 25000000, 5.0, "Distribution", "Retirement"],
            ["Healthcare reserve", age + 3, 5000000, 6.0, "Distribution", "Healthcare"],
            ["Legacy / estate transfer", 85, 10000000, 5.0, "Distribution", "Legacy"],
            ["Travel and lifestyle", age + 5, 3000000, 5.0, "Distribution", "Lifestyle"],
        ]
    return pd.DataFrame(
        items,
        columns=["Goal", "Target Age", "Today's Cost", "Inflation %", "Phase", "Category"],
    )


# =============================================================================
# 5. PORTFOLIO CALCULATIONS
# =============================================================================

def enrich_holdings(frame: pd.DataFrame) -> pd.DataFrame:
    """Recalculate derived values after any user edit."""
    data = frame.copy()
    required = ["Units", "Cost Price", "Current Price"]
    for column in required:
        data[column] = pd.to_numeric(data[column], errors="coerce").fillna(0)
    data["Cost Value"] = data["Units"] * data["Cost Price"]
    data["Market Value"] = data["Units"] * data["Current Price"]
    data["Unrealised P&L"] = data["Market Value"] - data["Cost Value"]
    data["Return %"] = np.where(
        data["Cost Value"] != 0,
        data["Unrealised P&L"] / data["Cost Value"] * 100,
        0,
    )
    return data


def portfolio_summary(frame: pd.DataFrame) -> Dict[str, float]:
    data = enrich_holdings(frame)
    cost = float(data["Cost Value"].sum())
    market = float(data["Market Value"].sum())
    pnl = market - cost
    ret = pnl / cost * 100 if cost else 0.0
    return {
        "cost": cost,
        "market": market,
        "pnl": pnl,
        "return_pct": ret,
        "holdings": float(len(data)),
    }


def allocation_table(frame: pd.DataFrame) -> pd.DataFrame:
    data = enrich_holdings(frame)
    grouped = data.groupby("Asset Class", as_index=False)["Market Value"].sum()
    total = grouped["Market Value"].sum()
    grouped["Weight %"] = np.where(total > 0, grouped["Market Value"] / total * 100, 0)
    grouped = grouped.sort_values("Market Value", ascending=False)
    return grouped


def return_by_asset(frame: pd.DataFrame) -> pd.DataFrame:
    data = enrich_holdings(frame)
    grouped = data.groupby("Asset Class", as_index=False).agg(
        Cost=("Cost Value", "sum"),
        Market=("Market Value", "sum"),
        PnL=("Unrealised P&L", "sum"),
    )
    grouped["Return %"] = np.where(grouped["Cost"] > 0, grouped["PnL"] / grouped["Cost"] * 100, 0)
    return grouped.sort_values("Market", ascending=False)


def portfolio_weights(frame: pd.DataFrame) -> pd.Series:
    allocation = allocation_table(frame)
    if allocation.empty:
        return pd.Series(dtype=float)
    return allocation.set_index("Asset Class")["Weight %"]


def calculate_cagr(start_value: float, end_value: float, years: float) -> float:
    if start_value <= 0 or end_value < 0 or years <= 0:
        return 0.0
    return ((end_value / start_value) ** (1 / years) - 1) * 100


def build_sample_performance_history(
    start_value: float,
    annual_return: float,
    months: int = 36,
) -> pd.DataFrame:
    """Create a synthetic monthly series for demonstration analytics."""
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=months, freq="ME")
    rng = np.random.default_rng(42)
    monthly_mean = annual_return / 100 / 12
    monthly_vol = 0.035
    returns = rng.normal(monthly_mean, monthly_vol, months)
    nav = [100.0]
    for r in returns:
        nav.append(nav[-1] * (1 + r))
    nav = nav[1:]
    values = start_value * np.array(nav) / 100
    return pd.DataFrame({"Date": dates, "Return": returns * 100, "NAV": nav, "Value": values})


def calculate_risk_metrics(history: pd.DataFrame, risk_free_rate: float = DEFAULT_RISK_FREE) -> Dict[str, float]:
    returns = pd.to_numeric(history["Return"], errors="coerce").dropna() / 100
    if len(returns) < 2:
        return {"volatility": 0.0, "sharpe": 0.0, "max_drawdown": 0.0, "positive_months": 0.0}
    monthly_vol = returns.std(ddof=1)
    annual_vol = monthly_vol * math.sqrt(12)
    annual_mean = (1 + returns.mean()) ** 12 - 1
    sharpe = (annual_mean - risk_free_rate) / annual_vol if annual_vol else 0
    nav = (1 + returns).cumprod()
    peak = nav.cummax()
    drawdown = (nav / peak - 1) * 100
    return {
        "volatility": annual_vol * 100,
        "sharpe": sharpe,
        "max_drawdown": float(drawdown.min()),
        "positive_months": float((returns > 0).mean() * 100),
    }


def concentration_metrics(frame: pd.DataFrame) -> Dict[str, float]:
    weights = portfolio_weights(frame)
    if weights.empty:
        return {"largest_weight": 0.0, "hhi": 0.0, "effective_buckets": 0.0}
    decimals = weights / 100
    hhi = float((decimals ** 2).sum())
    return {
        "largest_weight": float(weights.max()),
        "hhi": hhi,
        "effective_buckets": 1 / hhi if hhi > 0 else 0,
    }


def stress_test(frame: pd.DataFrame, shocks: Dict[str, float]) -> pd.DataFrame:
    data = enrich_holdings(frame)
    data["Shock %"] = data["Asset Class"].map(shocks).fillna(0)
    data["Scenario P&L"] = data["Market Value"] * data["Shock %"] / 100
    data["Scenario Value"] = data["Market Value"] + data["Scenario P&L"]
    return data


def suggest_rebalancing(
    frame: pd.DataFrame,
    target_weights: Dict[str, float],
) -> pd.DataFrame:
    data = enrich_holdings(frame)
    total = data["Market Value"].sum()
    current = allocation_table(data).set_index("Asset Class")["Weight %"].to_dict()
    rows = []
    for asset, target in target_weights.items():
        current_weight = float(current.get(asset, 0))
        current_value = total * current_weight / 100
        target_value = total * target / 100
        rows.append(
            {
                "Asset Class": asset,
                "Current Weight %": current_weight,
                "Target Weight %": target,
                "Drift %": current_weight - target,
                "Indicative Trade ₹": target_value - current_value,
            }
        )
    return pd.DataFrame(rows)


# =============================================================================
# 6. TAX ESTIMATION ENGINE — EDITABLE, ILLUSTRATIVE ASSUMPTIONS
# =============================================================================

TAX_REFERENCE_NOTE = (
    "Tax estimates are indicative only. Actual treatment depends on the "
    "financial year, acquisition and transfer dates, holding period, "
    "instrument classification, residency, exemptions, set-off rules, "
    "surcharge, cess and other facts. Verify the applicable law before acting."
)


def tax_rate_for_asset(
    asset_class: str,
    holding_period_days: int,
    assumptions: Dict[str, float],
    listed_equity: bool = True,
) -> Tuple[float, str]:
    """Return a simplified editable rate and a plain-language label."""
    if asset_class in ("Equity", "Mutual Funds", "PMS"):
        if listed_equity and holding_period_days <= 365:
            return assumptions["listed_equity_stcg_rate"], "Illustrative listed-equity STCG"
        if listed_equity:
            return assumptions["listed_equity_ltcg_rate"], "Illustrative listed-equity LTCG"
        if holding_period_days <= 730:
            return assumptions["unlisted_equity_stcg_rate"], "Illustrative unlisted-equity STCG"
        return assumptions["unlisted_equity_ltcg_rate"], "Illustrative unlisted-equity LTCG"
    if asset_class == "Real Estate":
        if holding_period_days <= 730:
            return assumptions["property_stcg_marginal_rate"], "Illustrative property STCG / marginal-rate proxy"
        return assumptions["property_ltcg_rate"], "Illustrative property LTCG proxy"
    if asset_class == "Debt":
        return assumptions["debt_interest_marginal_rate"], "Debt / interest marginal-rate proxy"
    if asset_class in ("AIF", "Private Equity"):
        return assumptions["unlisted_equity_ltcg_rate"], "Simplified alternative-investment proxy"
    if asset_class == "Insurance":
        return 0.0, "Contract-specific; review policy and exemptions"
    return assumptions["debt_interest_marginal_rate"], "Other / marginal-rate proxy"


def estimate_liquidation_tax(
    holdings: pd.DataFrame,
    assumptions: Dict[str, float],
    holding_days: int = 730,
    listed_equity: bool = True,
) -> pd.DataFrame:
    """
    Estimate tax on unrealised gains as if all holdings were sold.
    This is intentionally simplified and should not be used as a tax return.
    """
    data = enrich_holdings(holdings)
    rows = []
    for _, item in data.iterrows():
        gain = max(float(item["Market Value"] - item["Cost Value"]), 0.0)
        rate, label = tax_rate_for_asset(
            str(item["Asset Class"]),
            holding_days,
            assumptions,
            listed_equity=listed_equity,
        )
        exemption = 0.0
        if item["Asset Class"] in ("Equity", "Mutual Funds", "PMS") and listed_equity and holding_days > 365:
            exemption = assumptions["listed_equity_ltcg_exemption"]
        taxable_gain = max(gain - exemption, 0.0)
        base_tax = taxable_gain * rate / 100
        cess = base_tax * assumptions["cess_rate"] / 100
        surcharge = base_tax * assumptions["surcharge_rate"] / 100
        total_tax = base_tax + cess + surcharge
        rows.append(
            {
                "Instrument": item["Instrument"],
                "Asset Class": item["Asset Class"],
                "Cost Value": item["Cost Value"],
                "Sale Value": item["Market Value"],
                "Gross Gain": gain,
                "Illustrative Rate %": rate,
                "Exemption Assumed": exemption,
                "Taxable Gain": taxable_gain,
                "Base Tax": base_tax,
                "Cess": cess,
                "Surcharge": surcharge,
                "Estimated Tax": total_tax,
                "Rule Label": label,
            }
        )
    return pd.DataFrame(rows)


def tax_after_liquidation(
    holdings: pd.DataFrame,
    assumptions: Dict[str, float],
    holding_days: int,
) -> Dict[str, float]:
    estimate = estimate_liquidation_tax(holdings, assumptions, holding_days)
    gross_value = float(estimate["Sale Value"].sum()) if not estimate.empty else 0.0
    cost = float(estimate["Cost Value"].sum()) if not estimate.empty else 0.0
    gain = float(estimate["Gross Gain"].sum()) if not estimate.empty else 0.0
    tax = float(estimate["Estimated Tax"].sum()) if not estimate.empty else 0.0
    return {
        "gross_value": gross_value,
        "cost": cost,
        "gain": gain,
        "tax": tax,
        "net_proceeds": gross_value - tax,
    }


# =============================================================================
# 7. LIFE-CYCLE PLANNING AND GOAL ENGINE
# =============================================================================

def life_phase(age: int) -> str:
    """Map age to the three requested life-cycle phases."""
    if age <= 35:
        return "Accumulation"
    if age <= 55:
        return "Transition (Growth & Preservation)"
    return "Distribution"


def phase_description(phase: str) -> str:
    descriptions = {
        "Accumulation": (
            "Build the foundation: invest regularly, grow earning capacity, "
            "protect against large shocks and fund early-life milestones."
        ),
        "Transition (Growth & Preservation)": (
            "Balance continued growth with capital preservation, debt reduction, "
            "family commitments and retirement-readiness."
        ),
        "Distribution": (
            "Turn accumulated assets into sustainable cash flow, protect purchasing "
            "power, manage healthcare needs and plan orderly wealth transfer."
        ),
    }
    return descriptions.get(phase, "")


def goal_suggestions(age: int) -> List[Dict[str, Any]]:
    """Suggest relevant goals; users can edit or remove every suggestion."""
    if age <= 35:
        return [
            {"Goal": "Marriage / family event", "Target Age": min(age + 5, 100), "Today's Cost": 1500000, "Inflation %": 6, "Phase": "Accumulation", "Category": "Lifestyle"},
            {"Goal": "Own home down payment", "Target Age": min(age + 8, 100), "Today's Cost": 4500000, "Inflation %": 6, "Phase": "Accumulation", "Category": "Housing"},
            {"Goal": "Career development / education", "Target Age": min(age + 3, 100), "Today's Cost": 800000, "Inflation %": 6, "Phase": "Accumulation", "Category": "Career"},
            {"Goal": "Retirement corpus", "Target Age": max(age + 1, 60), "Today's Cost": 50000000, "Inflation %": 6, "Phase": "Accumulation", "Category": "Retirement"},
            {"Goal": "Emergency reserve", "Target Age": min(age + 1, 100), "Today's Cost": 600000, "Inflation %": 4, "Phase": "Accumulation", "Category": "Protection"},
        ]
    if age <= 55:
        return [
            {"Goal": "Children's education", "Target Age": min(age + 8, 100), "Today's Cost": 2500000, "Inflation %": 7, "Phase": "Transition (Growth & Preservation)", "Category": "Education"},
            {"Goal": "Mortgage reduction / home upgrade", "Target Age": min(age + 7, 100), "Today's Cost": 3000000, "Inflation %": 6, "Phase": "Transition (Growth & Preservation)", "Category": "Housing"},
            {"Goal": "Retirement readiness", "Target Age": max(age + 1, 60), "Today's Cost": 40000000, "Inflation %": 6, "Phase": "Transition (Growth & Preservation)", "Category": "Retirement"},
            {"Goal": "Family protection reserve", "Target Age": min(age + 2, 100), "Today's Cost": 1000000, "Inflation %": 5, "Phase": "Transition (Growth & Preservation)", "Category": "Protection"},
        ]
    return [
        {"Goal": "Retirement income reserve", "Target Age": min(age + 2, 100), "Today's Cost": 25000000, "Inflation %": 5, "Phase": "Distribution", "Category": "Retirement"},
        {"Goal": "Healthcare reserve", "Target Age": min(age + 3, 100), "Today's Cost": 5000000, "Inflation %": 7, "Phase": "Distribution", "Category": "Healthcare"},
        {"Goal": "Legacy / estate transfer", "Target Age": 90, "Today's Cost": 10000000, "Inflation %": 5, "Phase": "Distribution", "Category": "Legacy"},
        {"Goal": "Travel and lifestyle", "Target Age": min(age + 5, 100), "Today's Cost": 3000000, "Inflation %": 5, "Phase": "Distribution", "Category": "Lifestyle"},
        {"Goal": "Long-term care contingency", "Target Age": min(age + 10, 100), "Today's Cost": 4000000, "Inflation %": 6, "Phase": "Distribution", "Category": "Healthcare"},
    ]


def future_cost(today_cost: float, inflation_pct: float, years: int) -> float:
    if years <= 0:
        return float(today_cost)
    return float(today_cost) * (1 + float(inflation_pct) / 100) ** years


def monthly_sip_required(
    target_amount: float,
    years: int,
    annual_return_pct: float,
    current_savings: float = 0.0,
) -> float:
    """Estimate monthly contribution needed to reach a future goal."""
    months = max(int(years * 12), 0)
    if months == 0:
        return max(target_amount - current_savings, 0.0)
    monthly_rate = (1 + annual_return_pct / 100) ** (1 / 12) - 1
    future_current = current_savings * (1 + monthly_rate) ** months
    gap = max(target_amount - future_current, 0.0)
    if abs(monthly_rate) < 1e-10:
        return gap / months
    factor = ((1 + monthly_rate) ** months - 1) / monthly_rate
    return gap / factor if factor else gap / months


def enrich_goals(goals: pd.DataFrame, current_age: int, expected_return: float) -> pd.DataFrame:
    data = goals.copy()
    if data.empty:
        return data
    data["Years to Goal"] = (pd.to_numeric(data["Target Age"], errors="coerce") - current_age).clip(lower=0)
    data["Future Cost"] = data.apply(
        lambda row: future_cost(
            float(row["Today's Cost"]),
            float(row["Inflation %"]),
            int(row["Years to Goal"]),
        ),
        axis=1,
    )
    data["Monthly SIP Required"] = data.apply(
        lambda row: monthly_sip_required(
            float(row["Future Cost"]),
            int(row["Years to Goal"]),
            expected_return,
        ),
        axis=1,
    )
    return data


def phase_allocation_guide(age: int, risk_profile: str) -> Dict[str, float]:
    """Illustrative starting allocation, not a personalised recommendation."""
    if age <= 35:
        base = {"Equity": 60, "Debt": 20, "Real Estate": 8, "Alternatives": 7, "Cash": 5}
    elif age <= 55:
        base = {"Equity": 45, "Debt": 30, "Real Estate": 10, "Alternatives": 7, "Cash": 8}
    else:
        base = {"Equity": 25, "Debt": 45, "Real Estate": 10, "Alternatives": 5, "Cash": 15}
    adjustment = {
        "Conservative": -15,
        "Moderate": 0,
        "Aggressive": 10,
    }.get(risk_profile, 0)
    base["Equity"] = max(5, min(85, base["Equity"] + adjustment))
    base["Debt"] = max(5, base["Debt"] - adjustment * 0.6)
    total = sum(base.values())
    return {key: value / total * 100 for key, value in base.items()}


# =============================================================================
# 8. CHART HELPERS
# =============================================================================

def chart_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=38, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="DM Sans, sans-serif", color=INK, size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#F0EEE8", zerolinecolor=BORDER, tickfont=dict(color=MUTED))
    return fig


def allocation_donut(frame: pd.DataFrame) -> go.Figure:
    allocation = allocation_table(frame)
    fig = go.Figure(
        data=[
            go.Pie(
                labels=allocation["Asset Class"],
                values=allocation["Market Value"],
                hole=0.64,
                textinfo="label+percent",
                marker=dict(line=dict(color="#FFFFFF", width=3)),
                hovertemplate="%{label}<br>Value: ₹%{value:,.0f}<br>Weight: %{percent}<extra></extra>",
            )
        ]
    )
    fig.update_layout(title="Portfolio allocation", showlegend=False)
    return chart_layout(fig, 390)


def portfolio_value_bar(frame: pd.DataFrame) -> go.Figure:
    allocation = allocation_table(frame)
    fig = px.bar(
        allocation,
        x="Asset Class",
        y="Market Value",
        text="Weight %",
        title="Market value by asset class",
    )
    fig.update_traces(marker_color=GOLD, texttemplate="%{text:.1f}%", textposition="outside")
    return chart_layout(fig, 350)


def return_bar(frame: pd.DataFrame) -> go.Figure:
    data = return_by_asset(frame)
    fig = px.bar(data, x="Asset Class", y="Return %", title="Unrealised return by asset class")
    fig.update_traces(marker_color=GOLD)
    fig.add_hline(y=0, line_dash="dot", line_color=MUTED)
    return chart_layout(fig, 350)


def history_line(history: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=history["Date"],
            y=history["NAV"],
            mode="lines",
            name="NAV",
            line=dict(color=GOLD, width=3),
            fill="tozeroy",
            fillcolor="rgba(184,149,75,0.10)",
        )
    )
    fig.update_layout(title="Illustrative portfolio NAV")
    return chart_layout(fig, 350)


# =============================================================================
# 9. NAVIGATION AND SHARED COMPONENTS
# =============================================================================

PAGES = [
    "Overview",
    "Asset Classes & Products",
    "Portfolio & Holdings",
    "Performance & Risk",
    "Tax & Liquidation",
    "Life-Cycle Planner",
    "Services & Reports",
    "Client Profile & Settings",
]


def sidebar_navigation() -> str:
    st.sidebar.markdown(
        """
        <div style="padding: 12px 4px 18px 4px;">
          <div style="font-family:'Playfair Display',serif;font-size:1.55rem;font-weight:600;color:#20242B;">
            ✦ 443 Wealth
          </div>
          <div style="font-size:.68rem;letter-spacing:.16em;color:#8C6A25;font-weight:700;">
            WEALTH MANAGEMENT
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("**CLIENT WORKSPACE**")
    client_options = list(st.session_state.clients.keys())
    client_labels = {
        client_id: st.session_state.clients[client_id]["client_profile"].get("name", client_id)
        for client_id in client_options
    }
    st.sidebar.selectbox(
        "Select client",
        options=client_options,
        format_func=lambda client_id: client_labels[client_id],
        key="active_client_id",
        on_change=_switch_client,
    )
    st.sidebar.caption("Each client has a separate profile, portfolio, goals and transactions.")
    st.sidebar.divider()
    st.sidebar.markdown("**WORKSPACE**")
    page = st.sidebar.radio(
        "Navigate",
        PAGES,
        label_visibility="collapsed",
        format_func=lambda item: {
            "Overview": "◈  Overview",
            "Asset Classes & Products": "◇  Products & asset classes",
            "Portfolio & Holdings": "▤  Portfolio & holdings",
            "Performance & Risk": "⌁  Performance & risk",
            "Tax & Liquidation": "₹  Tax & liquidation",
            "Life-Cycle Planner": "◷  Life-cycle planner",
            "Services & Reports": "✧  Services & reports",
            "Client Profile & Settings": "⚙  Client profile & settings",
        }.get(item, item),
    )
    st.sidebar.divider()
    st.sidebar.markdown("**QUICK SNAPSHOT**")
    summary = portfolio_summary(st.session_state.holdings)
    st.sidebar.metric("Portfolio value", inr(summary["market"]))
    st.sidebar.metric("Unrealised P&L", inr(summary["pnl"]), f'{summary["return_pct"]:.1f}%')
    st.sidebar.caption(f"Active client · {st.session_state.client_profile.get('name', 'Client')}")
    st.sidebar.divider()
    st.sidebar.caption(f"Version {APP_VERSION} · India planning edition")
    return page


def render_disclaimer() -> None:
    st.caption(
        "For planning and demonstration only. Not investment, tax, legal or insurance advice. "
        "Confirm product documents, suitability and current Indian law before implementation."
    )


# =============================================================================
# 10. PAGE — OVERVIEW
# =============================================================================

def page_overview() -> None:
    hero(
        "Your wealth, in perspective.",
        "A consolidated view of assets, allocation, performance and the decisions ahead.",
    )
    data = enrich_holdings(st.session_state.holdings)
    summary = portfolio_summary(data)
    allocation = allocation_table(data)
    risk = concentration_metrics(data)

    cols = st.columns(4)
    with cols[0]:
        metric_card("Portfolio market value", inr(summary["market"]), "Current indicative value")
    with cols[1]:
        metric_card("Invested cost", inr(summary["cost"]), "Recorded acquisition cost")
    with cols[2]:
        metric_card("Unrealised gain / loss", inr(summary["pnl"]), percentage(summary["return_pct"]))
    with cols[3]:
        metric_card("Largest asset-class weight", percentage(risk["largest_weight"]), "Concentration indicator")

    st.write("")
    left, right = st.columns([1.05, 1])
    with left:
        st.plotly_chart(allocation_donut(data), use_container_width=True)
    with right:
        st.plotly_chart(portfolio_value_bar(data), use_container_width=True)

    st.write("")
    section_heading("Portfolio mix", "Current market value and weight by broad asset class.")
    display = allocation.copy()
    display["Market Value"] = display["Market Value"].map(inr)
    display["Weight %"] = display["Weight %"].map(lambda x: f"{x:.1f}%")
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.write("")
    section_heading("Returns snapshot")
    st.plotly_chart(return_bar(data), use_container_width=True)

    st.write("")
    st.markdown(
        """
        <div class="info-panel">
        <b>What to review next</b><br>
        Check whether the portfolio's current allocation still matches the client's
        goals, liquidity needs, risk tolerance and investment horizon. A high return
        in one asset class does not automatically mean it should receive a higher weight.
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_disclaimer()


# =============================================================================
# 11. PAGE — ASSET CLASSES AND PRODUCTS
# =============================================================================

def page_products() -> None:
    hero(
        "Products & asset classes",
        "Explore the investment universe, product characteristics and key due-diligence points.",
    )
    selected = st.selectbox("Choose an asset class", ASSET_CATEGORIES)
    item = PRODUCT_CATALOGUE[selected]
    st.subheader(selected)
    st.write(item["description"])
    a, b, c = st.columns(3)
    a.info(f"**Return drivers**\n\n{item['return_driver']}")
    b.warning(f"**Key risks**\n\n{item['risk']}")
    c.success(f"**Typical horizon**\n\n{item['horizon']}")
    st.markdown("**Examples / product universe**")
    st.write(" · ".join(item["examples"]))
    st.markdown("**Liquidity profile**")
    st.write(item["liquidity"])
    st.markdown("**Tax classification to investigate**")
    st.write(item["tax_bucket"])

    st.divider()
    section_heading("Product due-diligence checklist")
    checklist = {
        "Investment objective and mandate": "Does the product's mandate match the client's goal and horizon?",
        "Fees and expenses": "Review expense ratio, management fee, performance fee, brokerage, exit load and other costs.",
        "Liquidity and exit": "Understand lock-ins, notice periods, gates, settlement cycles and secondary-market depth.",
        "Risk disclosures": "Review market, credit, concentration, leverage, valuation and operational risks.",
        "Manager / issuer quality": "Review track record, governance, investment process and conflicts.",
        "Tax treatment": "Confirm classification and investor-level taxation for the relevant year.",
        "Suitability": "Check client risk capacity, knowledge, liquidity needs and concentration.",
    }
    for label, detail in checklist.items():
        with st.expander(label):
            st.write(detail)

    st.divider()
    section_heading("Products offered")
    catalogue_rows = []
    for category, details in PRODUCT_CATALOGUE.items():
        catalogue_rows.append(
            {
                "Asset class": category,
                "Examples": ", ".join(details["examples"]),
                "Liquidity": details["liquidity"],
                "Horizon": details["horizon"],
            }
        )
    st.dataframe(pd.DataFrame(catalogue_rows), use_container_width=True, hide_index=True)
    render_disclaimer()


# =============================================================================
# =============================================================================
# 12. PAGE — PORTFOLIO AND HOLDINGS (ASSET-CLASS BIFURCATED)
# =============================================================================

def asset_class_key(asset_class: str) -> str:
    """Create a stable widget-key suffix for an asset-class name."""
    return (
        asset_class.lower()
        .replace(" & ", "_")
        .replace(" ", "_")
        .replace("/", "_")
    )


def merge_asset_class_edit(
    original: pd.DataFrame,
    asset_class: str,
    edited_class: pd.DataFrame,
) -> pd.DataFrame:
    """
    Replace only one asset-class segment while preserving all other holdings.

    The editor displays one class at a time. This helper ensures a user editing
    Equity cannot accidentally overwrite Debt, Real Estate or another class.
    """
    base = original.copy()
    keep = base[base["Asset Class"] != asset_class].copy()
    changed = edited_class.copy()

    if not changed.empty:
        changed["Asset Class"] = asset_class
        # Rebuild missing columns if the user adds a row in the data editor.
        expected = [
            "ID", "Instrument", "Asset Class", "Units", "Cost Price",
            "Current Price", "Type", "Cost Value", "Market Value",
            "Unrealised P&L", "Return %",
        ]
        for column in expected:
            if column not in changed.columns:
                changed[column] = np.nan
        changed = changed[expected]
        changed = enrich_holdings(changed)
        # Keep existing IDs; assign IDs to newly added rows.
        used_ids = set(keep["ID"].dropna().astype(str).tolist())
        for idx in changed.index:
            current_id = changed.at[idx, "ID"]
            if pd.isna(current_id) or str(current_id).strip() == "" or str(current_id) in used_ids:
                current_id = f"H{len(used_ids) + 1:04d}"
                while current_id in used_ids:
                    current_id = f"H{int(current_id[1:]) + 1:04d}"
                changed.at[idx, "ID"] = current_id
            used_ids.add(str(current_id))
    combined = pd.concat([keep, changed], ignore_index=True)
    return enrich_holdings(combined)


def render_asset_class_table(asset_class: str) -> None:
    """Render a dedicated editable table for one asset class."""
    full = enrich_holdings(st.session_state.holdings)
    subset = full[full["Asset Class"] == asset_class].copy()

    st.markdown(f"**{asset_class} portfolio**")
    if subset.empty:
        st.caption(f"No {asset_class.lower()} holdings have been added yet.")
    else:
        total_value = float(subset["Market Value"].sum())
        total_cost = float(subset["Cost Value"].sum())
        total_pnl = total_value - total_cost
        total_return = total_pnl / total_cost * 100 if total_cost else 0.0
        m1, m2, m3 = st.columns(3)
        m1.metric("Market value", inr(total_value))
        m2.metric("Unrealised P&L", inr(total_pnl))
        m3.metric("Return", percentage(total_return))

    # Keep the editing columns focused and avoid making derived fields editable.
    editor_columns = [
        "ID", "Instrument", "Asset Class", "Units",
        "Cost Price", "Current Price", "Type",
    ]
    if subset.empty:
        editable = pd.DataFrame(columns=editor_columns)
    else:
        editable = subset[editor_columns].copy()

    key = f"asset_editor_{asset_class_key(asset_class)}"
    edited = st.data_editor(
        editable,
        key=key,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        column_config={
            "ID": st.column_config.TextColumn("Holding ID", disabled=True),
            "Instrument": st.column_config.TextColumn("Instrument / product", required=True),
            "Asset Class": st.column_config.TextColumn("Asset class", disabled=True),
            "Units": st.column_config.NumberColumn("Units / quantity", min_value=0.0, format="%.4f"),
            "Cost Price": st.column_config.NumberColumn("Cost price / value", min_value=0.0, format="₹%.2f"),
            "Current Price": st.column_config.NumberColumn("Current price / value", min_value=0.0, format="₹%.2f"),
            "Type": st.column_config.TextColumn("Type / identifier"),
        },
    )

    save_col, clear_col = st.columns([1, 1])
    with save_col:
        if st.button(
            f"Save {asset_class} changes",
            key=f"save_{asset_class_key(asset_class)}",
            use_container_width=True,
        ):
            edited_copy = edited.copy()
            edited_copy["Asset Class"] = asset_class
            st.session_state.holdings = merge_asset_class_edit(
                st.session_state.holdings,
                asset_class,
                edited_copy,
            )
            st.success(f"{asset_class} holdings saved. Other asset classes were preserved.")
            st.rerun()
    with clear_col:
        if st.button(
            f"Remove all {asset_class} rows",
            key=f"clear_{asset_class_key(asset_class)}",
            use_container_width=True,
            type="secondary",
        ):
            st.session_state.holdings = st.session_state.holdings[
                st.session_state.holdings["Asset Class"] != asset_class
            ].copy()
            st.success(f"{asset_class} holdings removed.")
            st.rerun()

    # Display calculated fields separately so users can inspect values without
    # accidentally editing formulas or derived totals.
    refreshed = enrich_holdings(st.session_state.holdings)
    refreshed_subset = refreshed[refreshed["Asset Class"] == asset_class].copy()
    if not refreshed_subset.empty:
        st.markdown("**Calculated position values**")
        calculated_cols = [
            "Instrument", "Cost Value", "Market Value",
            "Unrealised P&L", "Return %",
        ]
        st.dataframe(
            refreshed_subset[calculated_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Cost Value": st.column_config.NumberColumn(format="₹%.2f"),
                "Market Value": st.column_config.NumberColumn(format="₹%.2f"),
                "Unrealised P&L": st.column_config.NumberColumn(format="₹%.2f"),
                "Return %": st.column_config.NumberColumn(format="%.2f%%"),
            },
        )


def page_portfolio() -> None:
    hero(
        "Portfolio & holdings",
        "Manage each asset class in its own table. Changes to one table do not overwrite the others.",
    )
    st.info(
        "The starter portfolio contains sample data. Replace it with verified client holdings "
        "before using this workspace for a real portfolio."
    )

    data = enrich_holdings(st.session_state.holdings)
    summary = portfolio_summary(data)
    allocation = allocation_table(data)

    # Portfolio-level snapshot remains consolidated across all asset classes.
    top = st.columns(4)
    top[0].metric("Total portfolio value", inr(summary["market"]))
    top[1].metric("Total recorded cost", inr(summary["cost"]))
    top[2].metric("Unrealised P&L", inr(summary["pnl"]))
    top[3].metric("Overall return", percentage(summary["return_pct"]))

    st.divider()
    section_heading(
        "Portfolio allocation",
        "Allocation is calculated from the combined market value of all asset-class tables.",
    )
    allocation_left, allocation_right = st.columns([1, 1])
    with allocation_left:
        st.plotly_chart(allocation_donut(data), use_container_width=True)
    with allocation_right:
        if allocation.empty:
            st.info("Add holdings to see portfolio allocation.")
        else:
            alloc_display = allocation.copy()
            alloc_display["Market Value"] = alloc_display["Market Value"].map(inr)
            alloc_display["Weight %"] = alloc_display["Weight %"].map(lambda x: f"{x:.2f}%")
            st.dataframe(alloc_display, use_container_width=True, hide_index=True)

    st.divider()
    section_heading(
        "Asset-class registers",
        "Each asset class has a separate editable table, its own save action and its own calculated summary.",
    )

    # Dedicated tables for the requested asset classes, plus cash and alternatives.
    asset_tabs = st.tabs(ASSET_CATEGORIES)
    for tab, asset_class in zip(asset_tabs, ASSET_CATEGORIES):
        with tab:
            render_asset_class_table(asset_class)

    st.divider()
    section_heading("Add a new holding")
    with st.form("add_holding_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        instrument = col1.text_input("Instrument / product name")
        asset = col2.selectbox("Asset class", ASSET_CATEGORIES)
        col3, col4, col5 = st.columns(3)
        units = col3.number_input("Units / quantity", min_value=0.0, value=1.0, step=1.0)
        cost_price = col4.number_input("Cost price / value (₹)", min_value=0.0, value=0.0)
        current_price = col5.number_input("Current price / value (₹)", min_value=0.0, value=0.0)
        instrument_type = st.text_input("Type / identifier", value="Manual entry")
        submitted = st.form_submit_button("Add holding to the selected asset class")
        if submitted:
            if not instrument.strip():
                st.error("Enter an instrument or product name.")
            else:
                existing_ids = st.session_state.holdings["ID"].dropna().astype(str).tolist()
                new_number = len(existing_ids) + 1
                new_id = f"H{new_number:04d}"
                while new_id in existing_ids:
                    new_number += 1
                    new_id = f"H{new_number:04d}"
                new_row = pd.DataFrame(
                    [[new_id, instrument.strip(), asset, units, cost_price, current_price, instrument_type]],
                    columns=["ID", "Instrument", "Asset Class", "Units", "Cost Price", "Current Price", "Type"],
                )
                st.session_state.holdings = enrich_holdings(
                    pd.concat([st.session_state.holdings, new_row], ignore_index=True)
                )
                st.success(f"{instrument} added under {asset}.")
                st.rerun()

    st.divider()
    section_heading("Transactions register")
    with st.expander("Record and review transactions", expanded=False):
        with st.form("transaction_form", clear_on_submit=True):
            tx_date = st.date_input("Transaction date", value=date.today())
            tx_type = st.selectbox(
                "Transaction type",
                ["Buy", "Sell", "Dividend", "Interest", "Fee", "Withdrawal", "Deposit"],
            )
            tx_instrument = st.text_input("Instrument")
            tx_asset = st.selectbox("Asset class", ASSET_CATEGORIES, key="transaction_asset")
            tx_amount = st.number_input("Amount (₹)", min_value=0.0, step=1000.0)
            tx_notes = st.text_input("Notes")
            tx_submit = st.form_submit_button("Record transaction")
            if tx_submit:
                row = pd.DataFrame(
                    [[tx_date, tx_type, tx_instrument, tx_asset, tx_amount, tx_notes]],
                    columns=["Date", "Type", "Instrument", "Asset Class", "Amount", "Notes"],
                )
                st.session_state.transactions = pd.concat(
                    [st.session_state.transactions, row], ignore_index=True
                )
                st.success("Transaction recorded.")
        st.dataframe(st.session_state.transactions, use_container_width=True, hide_index=True)
        if not st.session_state.transactions.empty:
            st.download_button(
                "Download transactions CSV",
                st.session_state.transactions.to_csv(index=False).encode("utf-8"),
                "443_wealth_transactions.csv",
                "text/csv",
            )

    st.divider()
    section_heading("Target allocation and rebalancing")
    st.caption("Set target weights across asset classes. Targets must total 100% to produce an indicative rebalance.")
    current_weights = portfolio_weights(st.session_state.holdings).to_dict()
    target_values = {}
    target_cols = st.columns(3)
    for index, asset_name in enumerate(ASSET_CATEGORIES):
        default = float(current_weights.get(asset_name, 0))
        with target_cols[index % 3]:
            target_values[asset_name] = st.number_input(
                f"{asset_name} target %",
                min_value=0.0,
                max_value=100.0,
                value=min(default, 100.0),
                step=1.0,
                key=f"target_{asset_class_key(asset_name)}",
            )
    total_target = sum(target_values.values())
    st.metric("Total target allocation", f"{total_target:.1f}%")
    if abs(total_target - 100) > 0.01:
        st.warning("Target weights should total 100%. Adjust the inputs before interpreting the rebalance.")
    else:
        rebalance = suggest_rebalancing(st.session_state.holdings, target_values)
        st.dataframe(rebalance, use_container_width=True, hide_index=True)
        st.caption(
            "Positive indicative trade = buy; negative = sell. "
            "This is a mathematical comparison only and excludes taxes, fees, liquidity and suitability."
        )

    st.divider()
    st.download_button(
        "Download consolidated holdings CSV",
        enrich_holdings(st.session_state.holdings).to_csv(index=False).encode("utf-8"),
        "443_wealth_consolidated_holdings.csv",
        "text/csv",
    )
    render_disclaimer()


# 13. PAGE — PERFORMANCE AND RISK
# =============================================================================

def page_performance() -> None:
    hero(
        "Performance & risk",
        "Look beyond headline returns: examine volatility, drawdowns, concentration and scenarios.",
    )
    summary = portfolio_summary(st.session_state.holdings)
    st.write("The historical chart below is synthetic demonstration data. It is not actual client performance.")
    annual_return = st.slider("Assumed annual return for demonstration history", -10.0, 25.0, 10.0, 0.5)
    history = build_sample_performance_history(summary["market"], annual_return)
    metrics = calculate_risk_metrics(history)
    a, b, c, d = st.columns(4)
    a.metric("Annualised volatility", percentage(metrics["volatility"]))
    b.metric("Sharpe ratio", f'{metrics["sharpe"]:.2f}')
    c.metric("Maximum drawdown", percentage(metrics["max_drawdown"]))
    d.metric("Positive months", percentage(metrics["positive_months"]))

    st.plotly_chart(history_line(history), use_container_width=True)
    with st.expander("Monthly demonstration data"):
        st.dataframe(history, use_container_width=True, hide_index=True)

    st.divider()
    section_heading("Scenario stress testing", "Apply hypothetical shocks to broad asset classes.")
    shock_defaults = {
        "Equity": -25.0,
        "Debt": -5.0,
        "Real Estate": -15.0,
        "Insurance": 0.0,
        "Mutual Funds": -18.0,
        "PMS": -25.0,
        "AIF": -20.0,
        "Private Equity": -30.0,
        "Cash & Alternatives": 0.0,
    }
    shocks = {}
    shock_cols = st.columns(3)
    for index, asset in enumerate(ASSET_CATEGORIES):
        with shock_cols[index % 3]:
            shocks[asset] = st.slider(
                f"{asset} shock %",
                min_value=-60.0,
                max_value=30.0,
                value=shock_defaults.get(asset, 0.0),
                step=1.0,
                key=f"shock_{asset}",
            )
    scenario = stress_test(st.session_state.holdings, shocks)
    total_before = scenario["Market Value"].sum()
    total_after = scenario["Scenario Value"].sum()
    total_change = total_after - total_before
    x, y, z = st.columns(3)
    x.metric("Portfolio before scenario", inr(total_before))
    y.metric("Portfolio after scenario", inr(total_after), inr(total_change))
    z.metric("Scenario impact", percentage(total_change / total_before * 100 if total_before else 0))
    st.dataframe(
        scenario[["Instrument", "Asset Class", "Market Value", "Shock %", "Scenario P&L", "Scenario Value"]],
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    section_heading("Concentration review")
    concentration = concentration_metrics(st.session_state.holdings)
    col1, col2, col3 = st.columns(3)
    col1.metric("Largest asset class", percentage(concentration["largest_weight"]))
    col2.metric("HHI concentration index", f'{concentration["hhi"]:.3f}')
    col3.metric("Effective asset buckets", f'{concentration["effective_buckets"]:.1f}')
    st.caption("HHI is the sum of squared asset-class weights expressed as decimals. It is a simple concentration indicator, not a complete risk model.")
    render_disclaimer()


# =============================================================================
# 14. PAGE — TAX AND LIQUIDATION
# =============================================================================

def page_tax() -> None:
    hero(
        "Tax & liquidation",
        "Model an indicative exit, understand potential tax drag and compare estimated net proceeds.",
    )
    st.warning(TAX_REFERENCE_NOTE)
    st.markdown("**Tax assumptions — editable**")
    st.caption("The rates below are model inputs, not a claim that every holding is taxed at these rates.")
    assumptions = st.session_state.tax_assumptions
    with st.expander("Open tax assumption controls", expanded=True):
        col1, col2, col3 = st.columns(3)
        assumptions["listed_equity_stcg_rate"] = col1.number_input("Listed equity STCG %", 0.0, 60.0, float(assumptions["listed_equity_stcg_rate"]), .5)
        assumptions["listed_equity_ltcg_rate"] = col2.number_input("Listed equity LTCG %", 0.0, 60.0, float(assumptions["listed_equity_ltcg_rate"]), .5)
        assumptions["listed_equity_ltcg_exemption"] = col3.number_input("LTCG exemption input ₹", 0.0, 10000000.0, float(assumptions["listed_equity_ltcg_exemption"]), 5000.0)
        col4, col5, col6 = st.columns(3)
        assumptions["unlisted_equity_stcg_rate"] = col4.number_input("Unlisted equity STCG proxy %", 0.0, 60.0, float(assumptions["unlisted_equity_stcg_rate"]), .5)
        assumptions["unlisted_equity_ltcg_rate"] = col5.number_input("Unlisted equity LTCG proxy %", 0.0, 60.0, float(assumptions["unlisted_equity_ltcg_rate"]), .5)
        assumptions["debt_interest_marginal_rate"] = col6.number_input("Debt / marginal-rate proxy %", 0.0, 60.0, float(assumptions["debt_interest_marginal_rate"]), .5)
        col7, col8, col9 = st.columns(3)
        assumptions["property_ltcg_rate"] = col7.number_input("Property LTCG proxy %", 0.0, 60.0, float(assumptions["property_ltcg_rate"]), .5)
        assumptions["property_stcg_marginal_rate"] = col8.number_input("Property STCG proxy %", 0.0, 60.0, float(assumptions["property_stcg_marginal_rate"]), .5)
        assumptions["cess_rate"] = col9.number_input("Cess %", 0.0, 20.0, float(assumptions["cess_rate"]), .5)
        assumptions["surcharge_rate"] = st.number_input("Surcharge input %", 0.0, 40.0, float(assumptions["surcharge_rate"]), .5)
        st.session_state.tax_assumptions = assumptions

    st.divider()
    holding_days = st.slider("Assumed holding period for this simplified scenario (days)", 1, 5000, 730, 30)
    listed = st.checkbox("Treat equity / mutual fund / PMS exposure as listed-equity-like for this scenario", value=True)
    estimate = estimate_liquidation_tax(
        st.session_state.holdings,
        assumptions,
        holding_days,
        listed_equity=listed,
    )
    totals = tax_after_liquidation(st.session_state.holdings, assumptions, holding_days)
    a, b, c, d = st.columns(4)
    a.metric("Gross sale value", inr(totals["gross_value"]))
    b.metric("Recorded cost", inr(totals["cost"]))
    c.metric("Estimated gross gain", inr(totals["gain"]))
    d.metric("Estimated tax", inr(totals["tax"]))
    st.metric("Indicative net proceeds after modelled tax", inr(totals["net_proceeds"]))

    st.markdown("**Holding-wise liquidation estimate**")
    st.dataframe(estimate, use_container_width=True, hide_index=True)
    st.download_button(
        "Download liquidation estimate",
        estimate.to_csv(index=False).encode("utf-8"),
        "illustrative_liquidation_tax_estimate.csv",
        "text/csv",
    )

    st.divider()
    section_heading("Tax treatment — what needs to be checked")
    tax_topics = {
        "Listed equity and equity-oriented funds": [
            "Whether the security / scheme meets the relevant statutory definition.",
            "Acquisition and transfer dates and the applicable holding-period test.",
            "Applicable STCG / LTCG provisions, exemptions and transaction conditions.",
            "Grandfathering, cost basis, corporate actions and loss set-off, where relevant.",
        ],
        "Debt securities and debt-oriented funds": [
            "Instrument type, acquisition date and the law applicable to that date.",
            "Whether gains are capital gains or income and whether a special provision applies.",
            "Coupon / interest accrual, TDS, indexation availability and loss set-off.",
        ],
        "Real estate": [
            "Whether the asset is land, building, a business asset or a listed trust unit.",
            "Acquisition and transfer dates, holding period, stamp-duty value and cost records.",
            "Eligible transfer expenses, improvement cost and any available relief.",
        ],
        "Insurance": [
            "Policy issue date, premium-to-sum-assured conditions and policy category.",
            "Maturity / surrender / death benefit character and applicable exemptions.",
            "ULIP-specific rules, high-premium thresholds and policy documentation.",
        ],
        "PMS, AIF and private equity": [
            "Legal structure, category, pass-through status and investor-level character.",
            "Whether income is interest, dividend, business income or capital gain.",
            "Underlying asset, holding period, withholding and distribution statements.",
        ],
    }
    for topic, checks in tax_topics.items():
        with st.expander(topic):
            for check in checks:
                st.markdown(f"- {check}")

    st.error(
        "Do not use the displayed estimate to execute a sale or file a return. "
        "The model currently does not calculate every statutory exception, "
        "loss set-off, slab interaction, surcharge threshold, treaty issue, "
        "fund-specific classification or product-level tax rule."
    )
    render_disclaimer()


# =============================================================================
# 15. PAGE — LIFE-CYCLE PLANNER
# =============================================================================

def page_lifecycle() -> None:
    hero(
        "Life-cycle wealth planner",
        "Connect life stages to goals, future costs, savings needs and an evolving investment posture.",
    )
    profile = st.session_state.client_profile
    default_age = int(profile.get("age", 23))
    age = st.slider("Select current age", min_value=15, max_value=100, value=max(15, min(default_age, 100)), step=1)
    profile["age"] = age
    st.session_state.client_profile = profile
    phase = life_phase(age)
    st.markdown(f'<span class="phase-pill">{phase}</span>', unsafe_allow_html=True)
    st.write(phase_description(phase))

    phase_columns = st.columns(3)
    phase_columns[0].markdown("**01 · Accumulation**")
    phase_columns[0].caption("Build capital, invest regularly and fund early milestones.")
    phase_columns[1].markdown("**02 · Transition**")
    phase_columns[1].caption("Balance growth with preservation and retirement readiness.")
    phase_columns[2].markdown("**03 · Distribution**")
    phase_columns[2].caption("Create sustainable income, protect purchasing power and plan legacy.")

    st.divider()
    section_heading("Suggested goals for this age")
    if st.button("Load age-based suggested goals", key="load_age_goals"):
        suggestions = pd.DataFrame(goal_suggestions(age))
        st.session_state.goals = suggestions
        st.success("Suggested goals loaded. You can edit them below.")
        st.rerun()

    st.caption("Suggestions are prompts, not assumptions about the client's family or personal choices.")
    expected_return = st.slider("Illustrative annual return assumption for goal funding %", 0.0, 18.0, 9.0, .5)
    enriched = enrich_goals(st.session_state.goals, age, expected_return)
    edited_goals = st.data_editor(
        enriched,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        column_config={
            "Target Age": st.column_config.NumberColumn(min_value=15, max_value=100, step=1),
            "Today's Cost": st.column_config.NumberColumn(min_value=0.0, format="₹%.0f"),
            "Inflation %": st.column_config.NumberColumn(min_value=0.0, max_value=20.0, format="%.1f"),
            "Phase": st.column_config.SelectboxColumn(
                options=["Accumulation", "Transition (Growth & Preservation)", "Distribution"]
            ),
            "Category": st.column_config.SelectboxColumn(
                options=["Lifestyle", "Housing", "Career", "Retirement", "Education", "Protection", "Healthcare", "Legacy", "Other"]
            ),
            "Years to Goal": st.column_config.NumberColumn(disabled=True),
            "Future Cost": st.column_config.NumberColumn(disabled=True, format="₹%.0f"),
            "Monthly SIP Required": st.column_config.NumberColumn(disabled=True, format="₹%.0f"),
        },
        key="goals_editor",
    )
    if st.button("Save goal changes", key="save_goals"):
        core_columns = ["Goal", "Target Age", "Today's Cost", "Inflation %", "Phase", "Category"]
        st.session_state.goals = edited_goals[core_columns].copy()
        st.success("Goals saved.")
        st.rerun()

    st.divider()
    section_heading("Add a personal goal")
    with st.form("add_goal_form", clear_on_submit=True):
        goal_name = st.text_input("Goal name", placeholder="e.g. Buy a second home")
        col1, col2, col3 = st.columns(3)
        target_age = col1.slider("Target age", min_value=15, max_value=100, value=min(max(age + 5, 15), 100))
        today_cost = col2.number_input("Estimated cost today (₹)", min_value=0.0, value=1000000.0, step=100000.0)
        inflation = col3.number_input("Expected inflation %", min_value=0.0, max_value=20.0, value=6.0, step=.5)
        col4, col5 = st.columns(2)
        goal_phase = col4.selectbox(
            "Life-cycle phase",
            ["Accumulation", "Transition (Growth & Preservation)", "Distribution"],
            index=0 if age <= 35 else (1 if age <= 55 else 2),
        )
        goal_category = col5.selectbox(
            "Goal category",
            ["Lifestyle", "Housing", "Career", "Retirement", "Education", "Protection", "Healthcare", "Legacy", "Other"],
        )
        add_goal = st.form_submit_button("Add goal")
        if add_goal:
            if not goal_name.strip():
                st.error("Please enter a goal name.")
            else:
                new_goal = pd.DataFrame(
                    [[goal_name, target_age, today_cost, inflation, goal_phase, goal_category]],
                    columns=["Goal", "Target Age", "Today's Cost", "Inflation %", "Phase", "Category"],
                )
                st.session_state.goals = pd.concat(
                    [st.session_state.goals, new_goal], ignore_index=True
                )
                st.success("Goal added.")
                st.rerun()

    st.divider()
    section_heading("Goal funding view")
    enriched = enrich_goals(st.session_state.goals, age, expected_return)
    if not enriched.empty:
        future_total = enriched["Future Cost"].sum()
        sip_total = enriched["Monthly SIP Required"].sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("Combined future goal cost", inr(future_total))
        c2.metric("Combined indicative monthly SIP", inr(sip_total))
        c3.metric("Number of goals", str(len(enriched)))
        chart = px.bar(
            enriched,
            x="Goal",
            y="Future Cost",
            color="Phase",
            title="Projected future cost by goal",
        )
        chart = chart_layout(chart, 380)
        st.plotly_chart(chart, use_container_width=True)
        st.dataframe(enriched, use_container_width=True, hide_index=True)
        st.download_button(
            "Download life goals",
            enriched.to_csv(index=False).encode("utf-8"),
            "life_cycle_goals.csv",
            "text/csv",
        )

    st.divider()
    section_heading("Illustrative allocation guide by life stage")
    risk_profile = st.selectbox("Risk profile for allocation illustration", ["Conservative", "Moderate", "Aggressive"], index=1)
    guide = phase_allocation_guide(age, risk_profile)
    guide_frame = pd.DataFrame(
        [{"Bucket": key, "Illustrative weight %": value} for key, value in guide.items()]
    )
    fig = px.pie(guide_frame, names="Bucket", values="Illustrative weight %", hole=.55, title="Illustrative lifecycle allocation")
    st.plotly_chart(chart_layout(fig, 360), use_container_width=True)
    st.dataframe(guide_frame, use_container_width=True, hide_index=True)
    st.caption("This allocation is a teaching illustration only. It does not account for income stability, liabilities, tax status, health, dependants, product access or actual risk capacity.")
    render_disclaimer()


# =============================================================================
# 16. PAGE — SERVICES AND REPORTS
# =============================================================================

def page_services() -> None:
    hero(
        "Services & reporting",
        "A service framework for a disciplined, transparent and relationship-led wealth practice.",
    )
    for service, items in SERVICE_CATALOGUE.items():
        with st.expander(service, expanded=True):
            for item in items:
                st.markdown(f"- {item}")

    st.divider()
    section_heading("Suggested client review cadence")
    cadence = pd.DataFrame(
        [
            ["Monthly", "Cash flows, liquidity, large market moves and transaction reconciliation"],
            ["Quarterly", "Performance attribution, allocation drift, risk and goal progress"],
            ["Half-yearly", "Insurance adequacy, tax planning checkpoints and product due diligence"],
            ["Annually", "Risk profile refresh, investment policy, retirement and estate review"],
            ["Event-driven", "Marriage, birth, inheritance, business sale, job change or health event"],
        ],
        columns=["Frequency", "Review agenda"],
    )
    st.dataframe(cadence, use_container_width=True, hide_index=True)

    st.divider()
    section_heading("Generate a portfolio review snapshot")
    holdings = enrich_holdings(st.session_state.holdings)
    summary = portfolio_summary(holdings)
    allocation = allocation_table(holdings)
    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "client": st.session_state.client_profile,
        "portfolio_summary": summary,
        "allocation": allocation.to_dict(orient="records"),
        "holdings": holdings.to_dict(orient="records"),
        "goals": st.session_state.goals.to_dict(orient="records"),
        "disclaimer": TAX_REFERENCE_NOTE,
    }
    report_json = json.dumps(report, indent=2, default=str)
    st.download_button(
        "Download consolidated review data (JSON)",
        report_json.encode("utf-8"),
        "443_wealth_review_snapshot.json",
        "application/json",
    )
    csv_buffer = io.StringIO()
    holdings.to_csv(csv_buffer, index=False)
    st.download_button(
        "Download holdings report (CSV)",
        csv_buffer.getvalue().encode("utf-8"),
        "443_wealth_holdings_report.csv",
        "text/csv",
    )
    render_disclaimer()


# =============================================================================
# 17. PAGE — CLIENT PROFILE AND SETTINGS
# =============================================================================

def page_profile() -> None:
    hero(
        "Client profile & settings",
        "Manage client records. Selecting a client switches the entire workspace to that client's data.",
        kicker="443 WEALTH",
    )

    active_id = st.session_state.active_client_id
    profile = st.session_state.client_profile
    st.markdown(f"### Active client: {profile.get('name', 'Client')}")
    st.caption(f"Client record ID: {active_id}")

    with st.form(f"client_profile_form_{active_id}"):
        col1, col2 = st.columns(2)
        name = col1.text_input("Client / household name", value=profile.get("name", ""))
        city = col2.text_input("City", value=profile.get("city", ""))
        col3, col4, col5 = st.columns(3)
        age = col3.slider("Current age", 15, 100, int(profile.get("age", 23)))
        income = col4.number_input("Annual income (₹)", min_value=0.0, value=float(profile.get("annual_income", 0)))
        dependants = col5.number_input("Financial dependants", min_value=0, max_value=20, value=int(profile.get("dependants", 0)))
        col6, col7 = st.columns(2)
        risk_options = ["Conservative", "Moderate", "Aggressive"]
        current_risk = profile.get("risk_profile", "Moderate")
        risk = col6.selectbox("Risk profile", risk_options, index=risk_options.index(current_risk) if current_risk in risk_options else 1)
        horizon = col7.number_input("Investment horizon (years)", min_value=1, max_value=60, value=int(profile.get("investment_horizon", 15)))
        retirement_age = st.number_input("Target retirement age", min_value=40, max_value=100, value=int(profile.get("retirement_age", 60)))
        save = st.form_submit_button("Save client profile")
        if save:
            st.session_state.client_profile = {
                "name": name.strip() or "Unnamed Client",
                "city": city,
                "age": age,
                "annual_income": income,
                "dependants": dependants,
                "risk_profile": risk,
                "investment_horizon": horizon,
                "retirement_age": retirement_age,
            }
            _save_active_client()
            st.success("Client profile saved.")
            st.rerun()

    st.divider()
    section_heading("Add a new client", "A new client receives an independent profile and an initially empty portfolio.")
    with st.form("add_new_client_form", clear_on_submit=True):
        new_name = st.text_input("New client / household name", placeholder="Enter the client's full name")
        new_city = st.text_input("City", placeholder="e.g. Mumbai")
        c1, c2, c3 = st.columns(3)
        new_age = c1.number_input("Age", min_value=15, max_value=100, value=30, key="new_client_age")
        new_income = c2.number_input("Annual income (₹)", min_value=0.0, value=0.0, key="new_client_income")
        new_dependants = c3.number_input("Financial dependants", min_value=0, max_value=20, value=0, key="new_client_dependants")
        c4, c5 = st.columns(2)
        new_risk = c4.selectbox("Risk profile", ["Conservative", "Moderate", "Aggressive"], index=1, key="new_client_risk")
        new_horizon = c5.number_input("Investment horizon (years)", min_value=1, max_value=60, value=10, key="new_client_horizon")
        new_retirement_age = st.number_input("Target retirement age", min_value=40, max_value=100, value=60, key="new_client_retirement_age")
        add_client = st.form_submit_button("Add client and open workspace")
        if add_client:
            clean_name = new_name.strip()
            existing_names = {
                item["client_profile"].get("name", "").strip().casefold()
                for item in st.session_state.clients.values()
            }
            if not clean_name:
                st.error("Please enter a client name.")
            elif clean_name.casefold() in existing_names:
                st.error("A client with this name already exists. Select that client from the sidebar.")
            else:
                new_id = f"client_{len(st.session_state.clients) + 1:03d}"
                new_profile = {
                    "name": clean_name,
                    "city": new_city.strip(),
                    "age": int(new_age),
                    "annual_income": float(new_income),
                    "dependants": int(new_dependants),
                    "risk_profile": new_risk,
                    "investment_horizon": int(new_horizon),
                    "retirement_age": int(new_retirement_age),
                }
                _save_active_client()
                st.session_state.clients[new_id] = _new_client_record(new_profile)
                st.session_state["_pending_client_id"] = new_id
                st.success(f"{clean_name} has been added. Opening their separate workspace...")
                st.rerun()

    st.divider()
    section_heading("Client directory")
    directory = pd.DataFrame([
        {
            "Client": record["client_profile"].get("name", ""),
            "City": record["client_profile"].get("city", ""),
            "Age": record["client_profile"].get("age", ""),
            "Risk profile": record["client_profile"].get("risk_profile", ""),
            "Portfolio value": inr(portfolio_summary(record["holdings"])["market"]),
            "Status": "Active" if client_id == st.session_state.active_client_id else "Saved",
        }
        for client_id, record in st.session_state.clients.items()
    ])
    st.dataframe(directory, use_container_width=True, hide_index=True)

    st.divider()
    section_heading("Workspace data and limitations")
    st.markdown(
        """
        - Client records are held in Streamlit session state for the current running session.
        - New clients start with an empty portfolio; add their holdings on the Portfolio & Holdings page.
        - Switching clients changes the profile, holdings, goals, transactions, tax assumptions,
          portfolio overview, risk calculations and reports to the selected client's record.
        - This prototype does not provide database persistence, authentication, role-based access,
          encryption-at-rest, audit trails or client consent workflows.
        - Do not enter sensitive personal or financial information into a public deployment.
        """
    )
    render_disclaimer()


# =============================================================================
# 18. APP ROUTER
# =============================================================================

def main() -> None:
    inject_global_css()
    init_state()
    selected_page = sidebar_navigation()
    page_map = {
        "Overview": page_overview,
        "Asset Classes & Products": page_products,
        "Portfolio & Holdings": page_portfolio,
        "Performance & Risk": page_performance,
        "Tax & Liquidation": page_tax,
        "Life-Cycle Planner": page_lifecycle,
        "Services & Reports": page_services,
        "Client Profile & Settings": page_profile,
    }
    page_map[selected_page]()
    st.markdown("---")
    st.caption(
        "443 Wealth · Planning prototype · "
        "Use verified market data and professionally reviewed tax logic before production."
    )


if __name__ == "__main__":
    main()


# =============================================================================
# 19. IMPLEMENTATION NOTES AND PRODUCTION READINESS CHECKLIST
# =============================================================================
#
# This section intentionally stays in the source file as a build checklist.
# It is not executed by Streamlit. It helps a developer move the prototype
# toward a controlled production deployment.
#
# DATA AND INTEGRATIONS
# ---------------------
# 1. Replace sample holdings with a secure portfolio data service.
# 2. Add broker, custodian, registrar and transfer-agent integrations only
#    after reviewing their API terms and client consent requirements.
# 3. Use a canonical instrument master with ISIN, exchange, currency,
#    asset class, product type and tax classification.
# 4. Store prices with source, timestamp, currency and stale-price flags.
# 5. Keep transactions immutable; use reversal records instead of deleting
#    historical transactions.
# 6. Reconcile units, cash, corporate actions, accrued income and fees.
# 7. Add a valuation policy for unlisted and illiquid holdings.
# 8. Add a documented policy for stale, missing and estimated prices.
# 9. Store original source statements and reconciliation evidence.
# 10. Track the effective date and version of each data feed.
#
# SECURITY AND PRIVACY
# --------------------
# 1. Add authentication with multi-factor support.
# 2. Add role-based permissions for adviser, analyst, operations and client.
# 3. Encrypt data in transit and at rest.
# 4. Use a managed secrets vault; never hard-code API credentials.
# 5. Add tenant isolation and verify it with automated tests.
# 6. Mask PAN, Aadhaar, account numbers and other sensitive identifiers.
# 7. Add consent, purpose limitation and retention controls.
# 8. Maintain audit logs for viewing, editing, export and approval events.
# 9. Restrict report downloads by user role.
# 10. Add backup, recovery and incident-response procedures.
#
# INVESTMENT GOVERNANCE
# ---------------------
# 1. Build a documented risk-profiling questionnaire.
# 2. Separate risk tolerance from risk capacity.
# 3. Define product eligibility and suitability rules.
# 4. Record investment rationale, alternatives considered and approvals.
# 5. Add issuer, sector, geography and currency concentration analytics.
# 6. Add duration, credit quality and maturity ladder analysis for debt.
# 7. Add liquidity buckets and cash-flow coverage.
# 8. Add benchmark-aware performance and attribution.
# 9. Distinguish time-weighted and money-weighted returns.
# 10. Include fees, taxes, cash flows and corporate actions in performance.
# 11. Avoid using synthetic data in client-facing performance statements.
# 12. Add scenario libraries and document assumptions.
#
# TAX GOVERNANCE
# --------------
# 1. Create tax rules as versioned, effective-dated configuration.
# 2. Store acquisition lots rather than only average cost.
# 3. Apply holding periods instrument by instrument.
# 4. Support corporate actions, bonus, splits, rights and inherited assets.
# 5. Add loss harvesting and capital-loss carry-forward only after validation.
# 6. Separate interest, dividend, business income and capital gains.
# 7. Add investor residency, entity type and treaty attributes.
# 8. Model surcharge thresholds and marginal relief where relevant.
# 9. Model cess and withholding with the appropriate statutory base.
# 10. Add tax rules for each AIF category and legal structure.
# 11. Add mutual-fund scheme classification and acquisition-date rules.
# 12. Add ULIP and insurance exemption eligibility tests.
# 13. Add property stamp-duty value and transfer-cost checks.
# 14. Support grandfathering and transition provisions.
# 15. Store the official source, reviewer and last-verified date for each rule.
# 16. Require professional review before displaying a client tax estimate.
#
# LIFE-CYCLE PLANNING
# ------------------
# 1. Ask clients to confirm suggested milestones; never infer family choices.
# 2. Allow multiple goals with different inflation assumptions.
# 3. Include goal priority, flexibility and funding status.
# 4. Include current earmarked assets and expected future inflows.
# 5. Add education, housing, healthcare, business succession and philanthropy.
# 6. Model retirement income by year rather than a single corpus target.
# 7. Model longevity, inflation and sequence-of-returns risk.
# 8. Include annuity, pension, rental and other income sources.
# 9. Add goal shortfall and probability-of-success simulations.
# 10. Add dependants, spouse and household-level planning.
# 11. Add estate, nomination and succession coordination.
# 12. Revisit goals after major life events.
#
# REPORTING
# ---------
# 1. Add a client-ready PDF with a date-stamped data cut-off.
# 2. Add a portfolio statement with holdings and cash balances.
# 3. Add allocation, performance and risk pages.
# 4. Add goal progress and funding gap pages.
# 5. Add tax assumptions and limitations on the tax page.
# 6. Add fee disclosure and conflicts disclosure.
# 7. Add a clear distinction between actual and estimated values.
# 8. Add benchmark definitions and return methodology.
# 9. Add report approval and version history.
# 10. Add accessible colour contrast and printer-friendly styling.
#
# TESTING
# -------
# 1. Unit-test all financial calculations.
# 2. Test zero, negative, missing and very large values.
# 3. Test age boundaries 15, 35, 36, 55, 56 and 100.
# 4. Test goals due today and goals due many decades later.
# 5. Test portfolios with one asset class and with no holdings.
# 6. Test tax exemptions larger than the realised gain.
# 7. Test rounding and currency display.
# 8. Test CSV export and Unicode instrument names.
# 9. Test session-state reset and data-editor changes.
# 10. Run a security review before exposing the application publicly.
#
# DEPLOYMENT
# ----------
# 1. Pin package versions in requirements.txt.
# 2. Use a production WSGI/ASGI hosting pattern appropriate for Streamlit.
# 3. Configure HTTPS and trusted proxy settings.
# 4. Configure secrets through the deployment platform.
# 5. Monitor application health, latency and error rates.
# 6. Set backup and retention schedules.
# 7. Add a staging environment with synthetic data.
# 8. Require release review for tax-rule and calculation changes.
# 9. Publish a privacy notice and terms of use.
# 10. Document support and incident escalation contacts.
#
# =============================================================================
# 20. CALCULATION GLOSSARY
# =============================================================================
#
# Market value
#     Units multiplied by the latest accepted price or valuation.
#
# Unrealised profit / loss
#     Market value less recorded acquisition cost. This is not necessarily
#     the taxable gain because tax cost basis and transaction expenses may
#     differ from the simplified recorded cost in this prototype.
#
# Portfolio weight
#     Asset-class market value divided by total portfolio market value.
#
# CAGR
#     (Ending value / Beginning value) raised to (1 / years), minus one.
#
# Volatility
#     Standard deviation of periodic returns, annualised using the square
#     root of the number of periods per year.
#
# Sharpe ratio
#     Annualised excess return divided by annualised volatility. The
#     interpretation depends on the return series and risk-free rate.
#
# Maximum drawdown
#     Largest peak-to-trough percentage decline in the NAV series.
#
# HHI concentration
#     Sum of squared portfolio weights. Higher values indicate greater
#     concentration across the buckets used in the calculation.
#
# Future goal cost
#     Today's cost multiplied by (1 + inflation) raised to years to goal.
#
# Monthly SIP estimate
#     A level monthly contribution that is assumed to earn a constant
#     monthly rate. Real returns are uncertain and contributions may vary.
#
# Tax estimate
#     The output of the simplified scenario assumptions on this screen.
#     It is not a computation of final tax payable.
#
# =============================================================================
# 21. PRODUCT-SPECIFIC DUE-DILIGENCE PROMPTS
# =============================================================================
#
# EQUITY
# - Review business quality, balance sheet, governance and valuation.
# - Track sector, issuer and promoter concentration.
# - Separate investment thesis from short-term price movement.
# - Review liquidity and market impact before large trades.
# - Record benchmark and expected holding period.
#
# DEBT
# - Review credit rating and independent credit rationale.
# - Analyse duration, modified duration and yield-to-maturity.
# - Review covenants, seniority, security and issuer concentration.
# - Check call, put, reset and maturity provisions.
# - Evaluate liquidity under stressed market conditions.
#
# REAL ESTATE
# - Verify title, encumbrances, approvals and ownership.
# - Review rental yield net of maintenance and vacancy.
# - Consider property taxes, stamp duty and transaction costs.
# - Stress test leverage and refinancing.
# - Review concentration in one city or property type.
#
# INSURANCE
# - Match sum assured to human-life-value and liability needs.
# - Review exclusions, waiting periods and claim conditions.
# - Separate protection from investment objectives.
# - Compare premium affordability over the full policy term.
# - Review nomination and policy ownership details.
#
# MUTUAL FUNDS
# - Read scheme information document and key information memorandum.
# - Review benchmark, category, riskometer and portfolio overlap.
# - Analyse expense ratio, exit load and tracking difference.
# - Distinguish direct and regular plan costs.
# - Review fund manager and process continuity.
#
# PMS
# - Review the disclosure document and investment agreement.
# - Understand custody, reporting, fee and performance-fee mechanics.
# - Review minimum investment and concentration.
# - Understand tax reporting and transaction-level implications.
# - Review liquidity and termination provisions.
#
# AIF
# - Review placement memorandum and contribution agreement.
# - Understand category, strategy, tenure and extensions.
# - Review capital calls, distributions, fees and carry.
# - Review valuation methodology and conflicts.
# - Understand pass-through and investor-level tax reporting.
#
# PRIVATE EQUITY
# - Review business model, governance and shareholder rights.
# - Analyse dilution, preference stack and exit waterfall.
# - Understand lock-ups, transfer restrictions and exit timing.
# - Review valuation methodology and funding requirements.
# - Stress test a delayed or impaired exit.
#
# =============================================================================
# 22. RISK MANAGEMENT CONTROL LIBRARY
# =============================================================================
#
# MARKET RISK
# - Asset allocation limits.
# - Issuer and sector concentration limits.
# - Volatility and drawdown thresholds.
# - Equity beta and factor exposures.
# - Currency exposure and hedge policy.
#
# CREDIT RISK
# - Minimum credit-quality policy.
# - Single-issuer and group limits.
# - Maturity and rating migration watchlist.
# - Covenant monitoring and event alerts.
# - Recovery and default scenario analysis.
#
# LIQUIDITY RISK
# - Emergency reserve coverage.
# - Near-term liability matching.
# - Product lock-up calendar.
# - Redemption gates and notice periods.
# - Stressed liquidation haircut assumptions.
#
# OPERATIONAL RISK
# - Maker-checker approvals.
# - Reconciliation exceptions.
# - Data-feed monitoring.
# - Access and privilege reviews.
# - Incident logging and escalation.
#
# SUITABILITY RISK
# - Client risk-profile refresh.
# - Product eligibility controls.
# - Investment-horizon alignment.
# - Concentration and affordability checks.
# - Documented client consent and rationale.
#
# =============================================================================
# 23. USER EXPERIENCE NOTES
# =============================================================================
#
# The interface uses a left-hand radio navigation menu so the user can move
# between the core wealth-management workspaces without losing the page
# hierarchy. The main canvas remains white-first. Gold is reserved for
# highlights, selected states, chart emphasis and primary actions.
#
# All important text is dark on light backgrounds. The sidebar is white with
# dark text. Informational panels use a white background and a gold accent.
# Warning and error components use Streamlit's standard accessible styling.
#
# The lifecycle age control is a slider with a range from 15 to 100. Suggested
# goals change when the user loads the age-based goal set. A user can add a
# custom goal with a target age anywhere from 15 to 100 and can edit existing
# goal rows in the data editor.
#
# The product catalogue is deliberately broad and descriptive. It is not an
# exhaustive list of products and should be extended with the firm's approved
# product shelf, disclosures, fee schedules and eligibility requirements.
#
# =============================================================================
# 24. FUTURE MODULE IDEAS
# =============================================================================
#
# - Household balance sheet and net-worth statement.
# - Liability schedule and debt repayment planner.
# - Retirement income and withdrawal-rate simulator.
# - Goal probability analysis using Monte Carlo simulations.
# - Asset-liability matching and cash-flow ladder.
# - Tax-lot selection and capital-gain harvesting workflow.
# - Insurance coverage gap calculator.
# - Estate and succession checklist.
# - Family office dashboard and consolidated entities.
# - Private market capital-call and distribution tracker.
# - REIT and InvIT cash-yield tracker.
# - Fixed-income maturity and duration dashboard.
# - Benchmark and peer-group comparison.
# - Investment committee notes and approval workflow.
# - Client communication log and review reminders.
#
# =============================================================================
# 25. IMPORTANT LIMITATIONS
# =============================================================================
#
# This prototype intentionally avoids claiming that a single generic rate
# applies to all holdings in a category. Indian taxation is instrument-,
# date-, taxpayer- and transaction-specific. The tax page is a configurable
# illustration and must be replaced with a fully reviewed rule engine before
# any production or client-facing use.
#
# The application does not fetch live market prices. Values entered in the
# holdings register are user-entered. The performance history is synthetic.
# The application does not calculate actual investment returns from a full
# cash-flow ledger. It does not calculate XIRR or time-weighted returns from
# transactions. Those features should be implemented after data ingestion
# and reconciliation are designed.
#
# The life-cycle guide uses broad age bands to demonstrate planning logic.
# Age alone cannot determine suitable asset allocation or personal goals.
# A professional process should consider risk capacity, risk tolerance,
# liabilities, income security, dependants, health, liquidity, taxes and
# client preferences.
#
# The code is designed to be readable and extendable. For a production
# implementation, split the modules into separate files, add tests, and
# move data access, tax rules, analytics and presentation into independent
# layers.
#
# =============================================================================
# END OF APPLICATION
# =============================================================================
