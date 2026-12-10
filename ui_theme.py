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
        .sr-nav { display:flex; flex-wrap:wrap; gap:8px; margin: 12px 0 24px; }
        .sr-nav a {
            display:inline-flex; align-items:center; padding:9px 12px; border-radius:11px;
            color:#24416d !important; background:#fff; border:1px solid #e0e8f5;
            text-decoration:none !important; font-size:13px; font-weight:750;
            box-shadow:0 3px 10px rgba(24,48,90,.045); transition:.18s ease;
        }
        .sr-nav a:hover { color:white !important; background:linear-gradient(100deg,#2563eb,#7c3aed); transform:translateY(-2px); }
        .sr-section { color:#64748b; font-size:12px; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
        @media(max-width:700px) { .block-container { padding-left: .8rem; padding-right: .8rem; } .sr-nav a {font-size:12px;padding:8px 10px;} }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_navigation(active=""):
    """Render a compact top navigation popover instead of a left sidebar."""
    left, right = st.columns([1, 7])
    with left:
        with st.popover("☰ Navigation", use_container_width=True):
            st.markdown("### 📊 NSE Stock Analyzer")
            st.caption("Choose a workspace")
            page_links = [
                ("🏠 Analyzer", "app.py"),
                ("📊 Stock Scanner", "pages/2_Stock_Scanner.py"),
                ("📈 RSI14 Backtest", "pages/3_RSI14_Backtest.py"),
                ("🚀 Minervini Stage", "pages/4_Minervini_Stage.py"),
                ("🎯 Resistance → Support", "pages/5_Resistance_Became_Support.py"),
                ("💎 BJ Expert Scan", "pages/6_BJ_Expert_Scan.py"),
                ("🧱 Long Consolidation", "pages/8_Long_Consolidation_Breakout.py"),
                ("🌱 Multibagger Detector", "pages/7_🚀 Multibagger_Early_Detector.py"),
            ]
            for label, page in page_links:
                st.page_link(page, label=label, use_container_width=True)
            st.divider()
            st.markdown("**⚙️ Settings**")
            st.caption("Open the Settings button beside Navigation to adjust this page's analysis options.")
    with right:
        st.markdown(
            '<div style="padding:9px 4px;color:#64748b;font-size:13px;">'
            '<b>NSE STOCK ANALYZER</b> &nbsp; | &nbsp; Market research workspace'
            '</div>',
            unsafe_allow_html=True,
        )


def render_hero(title, subtitle):
    st.markdown(
        f'<div class="sr-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
