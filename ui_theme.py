"""Shared visual theme and navigation for NSE Stock Analyzer."""

import streamlit as st


NAV_ITEMS = [
    ("🏠 Analyzer", "/"),
    ("📊 Stock Scanner", "/Stock_Scanner"),
    ("📈 RSI14 Backtest", "/RSI14_Backtest"),
    ("🚀 Minervini Stage", "/Minervini_Stage"),
    ("🎯 Resistance → Support", "/Resistance_Became_Support"),
    ("💎 BJ Expert Scan", "/BJ_Expert_Scan"),
    ("🧱 Long Consolidation", "/Long_Consolidation_Breakout"),
    ("🌱 Multibagger Detector", "/Multibagger_Early_Detector"),
]


def apply_theme():
    """Inject a consistent colourful dashboard theme on every page."""
    st.markdown(
        """
        <style>
        :root {
            --ink: #17243b;
            --muted: #66758d;
            --line: #e5eaf3;
            --blue: #2563eb;
            --purple: #7c3aed;
            --teal: #0f9d91;
        }
        .stApp {
            background:
              radial-gradient(circle at 5% 0%, rgba(59,130,246,.09), transparent 28%),
              radial-gradient(circle at 95% 5%, rgba(168,85,247,.09), transparent 26%),
              #f6f8fc;
            color: var(--ink);
        }
        [data-testid="stHeader"] { background: rgba(246,248,252,.82); }
        .block-container { padding-top: 1.35rem; padding-bottom: 3rem; max-width: 1500px; }
        h1, h2, h3 { color: #14233d !important; letter-spacing: -.025em; }
        h1 { font-weight: 800 !important; }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg,#ffffff,#f1f5ff);
            border: 1px solid #e1e8f5; border-radius: 16px;
            padding: 15px 17px; box-shadow: 0 5px 18px rgba(29,52,92,.055);
        }
        [data-testid="stMetricLabel"] { color: #64748b !important; font-weight: 650; }
        [data-testid="stMetricValue"] { color: #172554 !important; font-weight: 800; }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            border-radius: 16px !important; border-color: #e3e9f3 !important;
        }
        div.stButton > button, div.stDownloadButton > button, a[data-testid="stLinkButton"] {
            border-radius: 11px; font-weight: 700; border: 0;
            background: linear-gradient(100deg,#2563eb,#7c3aed); color: white;
            box-shadow: 0 5px 14px rgba(64,91,190,.18); transition: .18s ease;
        }
        div.stButton > button:hover, div.stDownloadButton > button:hover,
        a[data-testid="stLinkButton"]:hover { transform: translateY(-2px); color: white; }
        [data-testid="stTabs"] button { font-weight: 700; }
        /* Hide the permanent Streamlit left sidebar; use the top menu instead. */
        [data-testid="stSidebar"] { display: none !important; }
        [data-testid="collapsedControl"] { display: none !important; }
        [data-testid="stDataFrame"] { border: 1px solid #e4eaf3; border-radius: 12px; overflow: hidden; }
        .sr-hero {
            padding: 22px 25px; border-radius: 20px; color: white;
            background: linear-gradient(110deg,#102a56 0%,#2458a6 55%,#6941b8 100%);
            box-shadow: 0 12px 28px rgba(24,54,112,.18); margin: 0 0 18px 0;
        }
        .sr-hero h1 { color: white !important; margin: 0 0 5px 0; font-size: clamp(1.65rem,3vw,2.35rem); }
        .sr-hero p { color: #e6efff; margin: 0; }
        /* Horizontal top navigation links */
        [data-testid="stPageLink"] { margin: 0 !important; }
        [data-testid="stPageLink"] a {
            min-height: 42px; display:flex; align-items:center; justify-content:center;
            padding: 8px 7px; border-radius: 11px;
            color:#24416d !important; background:#fff; border:1px solid #dfe7f4;
            text-decoration:none !important; font-size:13px; font-weight:750;
            white-space:normal; text-align:center;
            box-shadow:0 3px 10px rgba(24,48,90,.045); transition:.18s ease;
        }
        [data-testid="stPageLink"] a:hover {
            color:white !important; background:linear-gradient(100deg,#2563eb,#7c3aed);
            border-color:transparent; transform:translateY(-2px);
        }
        [data-testid="stPageLink"] a[aria-current="page"] {
            color:white !important; background:linear-gradient(100deg,#2563eb,#7c3aed);
            border-color:transparent;
        }
        .sr-section { color:#64748b; font-size:12px; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
        @media(max-width:900px) {
            .block-container { padding-left: .8rem; padding-right: .8rem; }
            [data-testid="stPageLink"] a { font-size:11px; padding:7px 3px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_navigation(active=""):
    """Render every application page as a horizontal navigation bar at the top."""
    page_links = [
        ("🏠 Analyzer", "app.py"),
        ("📊 Scanner", "pages/2_Stock_Scanner.py"),
        ("📈 RSI14", "pages/3_RSI14_Backtest.py"),
        ("🚀 Minervini", "pages/4_Minervini_Stage.py"),
        ("🎯 Resistance → Support", "pages/5_Resistance_Became_Support.py"),
        ("💎 BJ Expert", "pages/6_BJ_Expert_Scan.py"),
        ("🧱 Consolidation", "pages/8_Long_Consolidation_Breakout.py"),
        ("🌱 Multibagger", "pages/7_🚀 Multibagger_Early_Detector.py"),
    ]

    # Eight equal-width columns keep all navigation destinations on the top row.
    columns = st.columns(len(page_links), gap="small")
    for column, (label, page) in zip(columns, page_links):
        with column:
            st.page_link(page, label=label, use_container_width=True)


def render_hero(title, subtitle):
    st.markdown(
        f'<div class="sr-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
