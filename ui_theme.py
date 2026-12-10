
"""
NSE STOCK ANALYZER
Shared Theme + Horizontal Top Navigation
Developed by SUJOY ROY
"""

import streamlit as st


# ============================================================
# 1. NAVIGATION CONFIGURATION
# ============================================================

PAGE_LINKS = [
    ("🏠 Analyzer", "app.py"),
    ("📊 Stock Scanner", "pages/2_Stock_Scanner.py"),
    ("📈 RSI14 Backtest", "pages/3_RSI14_Backtest.py"),
    ("🚀 Minervini Stage", "pages/4_Minervini_Stage.py"),
    ("🎯 Resistance → Support", "pages/5_Resistance_Became_Support.py"),
    ("💎 BJ Expert Scan", "pages/6_BJ_Expert_Scan.py"),
    ("🧱 Long Consolidation", "pages/8_Long_Consolidation_Breakout.py"),
    ("🌱 Multibagger Detector", "pages/7_🚀 Multibagger_Early_Detector.py"),
]


# ============================================================
# 2. GLOBAL THEME
# ============================================================

def apply_theme():

    st.markdown(
        """
        <style>

        /* ======================================
           GLOBAL COLORS
        ====================================== */

        :root {
            --ink: #17243b;
            --muted: #66758d;
            --line: #e5eaf3;
            --blue: #2563eb;
            --purple: #7c3aed;
            --teal: #0f9d91;
        }


        /* ======================================
           MAIN BACKGROUND
        ====================================== */

        .stApp {
            background:
                radial-gradient(
                    circle at 5% 0%,
                    rgba(59,130,246,.09),
                    transparent 28%
                ),
                radial-gradient(
                    circle at 95% 5%,
                    rgba(168,85,247,.09),
                    transparent 26%
                ),
                #f6f8fc;

            color: var(--ink);
        }


        /* ======================================
           HIDE LEFT SIDEBAR
        ====================================== */

        [data-testid="stSidebar"] {
            display: none !important;
        }

        [data-testid="collapsedControl"] {
            display: none !important;
        }


        /* ======================================
           MAIN CONTENT WIDTH
        ====================================== */

        .block-container {
            max-width: 1600px;
            padding-top: 1rem;
            padding-bottom: 3rem;
        }


        /* ======================================
           HEADINGS
        ====================================== */

        h1, h2, h3 {
            color: #14233d !important;
            letter-spacing: -.025em;
        }

        h1 {
            font-weight: 800 !important;
        }


        /* ======================================
           METRIC CARDS
        ====================================== */

        [data-testid="stMetric"] {
            background: linear-gradient(
                145deg,
                #ffffff,
                #f1f5ff
            );

            border: 1px solid #e1e8f5;
            border-radius: 16px;

            padding: 15px 17px;

            box-shadow:
                0 5px 18px rgba(29,52,92,.055);
        }

        [data-testid="stMetricLabel"] {
            color: #64748b !important;
            font-weight: 650;
        }

        [data-testid="stMetricValue"] {
            color: #172554 !important;
            font-weight: 800;
        }


        /* ======================================
           CONTAINERS
        ====================================== */

        [data-testid="stVerticalBlockBorderWrapper"] > div {
            border-radius: 16px !important;
            border-color: #e3e9f3 !important;
        }


        /* ======================================
           BUTTONS
        ====================================== */

        div.stButton > button,
        div.stDownloadButton > button,
        a[data-testid="stLinkButton"] {

            border-radius: 11px;
            font-weight: 700;
            border: 0;

            background: linear-gradient(
                100deg,
                #2563eb,
                #7c3aed
            );

            color: white;

            box-shadow:
                0 5px 14px rgba(64,91,190,.18);

            transition: .18s ease;
        }

        div.stButton > button:hover,
        div.stDownloadButton > button:hover,
        a[data-testid="stLinkButton"]:hover {

            transform: translateY(-2px);
            color: white;
        }


        /* ======================================
           DATA TABLES
        ====================================== */

        [data-testid="stDataFrame"] {
            border: 1px solid #e4eaf3;
            border-radius: 12px;
            overflow: hidden;
        }


        /* ======================================
           TOP NAVIGATION BAR
        ====================================== */

        .sr-navigation-header {

            position: relative;

            background: rgba(255,255,255,.97);

            border: 1px solid #e0e7f2;

            border-radius: 14px;

            padding: 12px 16px;

            margin-bottom: 12px;

            box-shadow:
                0 4px 15px rgba(29,52,92,.06);
        }


        .sr-navigation-title {

            font-size: 12px;

            font-weight: 800;

            letter-spacing: .12em;

            color: #64748b;

            margin-bottom: 8px;
        }


        /* ======================================
           STREAMLIT PAGE LINKS
        ====================================== */

        [data-testid="stPageLink"] {
            width: 100%;
            margin: 0 !important;
        }

        [data-testid="stPageLink"] a {

            box-sizing: border-box;

            width: 100%;

            min-height: 46px;

            display: flex;

            align-items: center;

            justify-content: center;

            padding: 7px 5px;

            border-radius: 10px;

            color: #24416d !important;

            background: #ffffff;

            border: 1px solid #dfe7f4;

            text-decoration: none !important;

            font-size: 12px;

            line-height: 1.3;

            font-weight: 750;

            text-align: center;

            white-space: normal;

            box-shadow:
                0 3px 10px rgba(24,48,90,.045);

            transition: all .2s ease;
        }


        /* HOVER EFFECT */

        [data-testid="stPageLink"] a:hover {

            color: white !important;

            background: linear-gradient(
                100deg,
                #2563eb,
                #7c3aed
            );

            border-color: transparent;

            transform: translateY(-2px);

            box-shadow:
                0 6px 15px rgba(37,99,235,.20);
        }


        /* ACTIVE PAGE */

        [data-testid="stPageLink"] a[aria-current="page"] {

            color: white !important;

            background: linear-gradient(
                100deg,
                #2563eb,
                #7c3aed
            );

            border-color: transparent;

            box-shadow:
                0 5px 14px rgba(37,99,235,.22);
        }


        /* ======================================
           HERO SECTION
        ====================================== */

        .sr-hero {

            padding: 22px 25px;

            border-radius: 20px;

            color: white;

            background: linear-gradient(
                110deg,
                #102a56 0%,
                #2458a6 55%,
                #6941b8 100%
            );

            box-shadow:
                0 12px 28px rgba(24,54,112,.18);

            margin: 0 0 18px 0;
        }

        .sr-hero h1 {

            color: white !important;

            margin: 0 0 5px 0;

            font-size: clamp(
                1.65rem,
                3vw,
                2.35rem
            );
        }

        .sr-hero p {
            color: #e6efff;
            margin: 0;
        }


        /* ======================================
           TABLET / MOBILE RESPONSIVENESS
        ====================================== */

        @media (max-width: 1100px) {

            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }

            [data-testid="stPageLink"] a {
                font-size: 10px;
                padding: 6px 3px;
            }
        }

        @media (max-width: 650px) {

            .block-container {
                padding-left: .5rem;
                padding-right: .5rem;
            }

            [data-testid="stPageLink"] a {
                font-size: 9px;
                min-height: 42px;
                padding: 5px 2px;
            }
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 3. HORIZONTAL NAVIGATION
# ============================================================

def render_navigation(active=""):

    st.markdown(
        """
        <div class="sr-navigation-header">

            <div class="sr-navigation-title">
                📊 NSE STOCK ANALYZER
                &nbsp; | &nbsp;
                MARKET RESEARCH WORKSPACE
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    # Eight navigation tabs in one horizontal row.
    columns = st.columns(
        [0.85, 1.12, 1.0, 1.12, 1.45, 1.05, 1.25, 1.4],
        gap="small"
    )

    for column, (label, page) in zip(columns, PAGE_LINKS):

        with column:

            st.page_link(
                page,
                label=label,
                use_container_width=True
            )


# ============================================================
# 4. COMMON HERO SECTION
# ============================================================

def render_hero(title, subtitle):

    st.markdown(
        f"""
        <div class="sr-hero">

            <h1>{title}</h1>

            <p>{subtitle}</p>

        </div>
        """,
        unsafe_allow_html=True
    )
