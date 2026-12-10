
"""
NSE STOCK ANALYZER
Shared Visual Theme
Developed by SUJOY ROY
"""

import streamlit as st


def apply_theme():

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

        /* Main background */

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

        /* Hide left sidebar */

        [data-testid="stSidebar"] {
            display: none !important;
        }

        [data-testid="collapsedControl"] {
            display: none !important;
        }

        /* Main content */

        .block-container {
            max-width: 1700px;
            padding-top: 1.2rem;
            padding-bottom: 3rem;
            padding-left: 1.5rem;
            padding-right: 1.5rem;
        }

        /* Headings */

        h1, h2, h3 {
            color: #14233d !important;
            letter-spacing: -.025em;
        }

        h1 {
            font-weight: 800 !important;
        }

        /* Metrics */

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

        /* Containers */

        [data-testid="stVerticalBlockBorderWrapper"] > div {
            border-radius: 16px !important;
            border-color: #e3e9f3 !important;
        }

        /* Buttons */

        div.stButton > button,
        div.stDownloadButton > button {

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
        div.stDownloadButton > button:hover {
            transform: translateY(-2px);
            color: white;
        }

        /* Tables */

        [data-testid="stDataFrame"] {
            border: 1px solid #e4eaf3;
            border-radius: 12px;
            overflow: hidden;
        }

        /* Top navigation styling */

        [data-testid="stNavigation"] {
            background: rgba(255,255,255,.98);
            border: 1px solid #e0e7f2;
            border-radius: 14px;
            padding: 8px 12px;
            margin-bottom: 15px;
            box-shadow: 0 4px 15px rgba(29,52,92,.06);
        }

        [data-testid="stNavigation"] a {
            border-radius: 10px !important;
            font-weight: 700 !important;
            transition: .2s ease;
        }

        [data-testid="stNavigation"] a:hover {
            background: #eaf0ff !important;
            color: #2563eb !important;
        }

        /* Active navigation link */

        [data-testid="stNavigation"] a[aria-current="page"] {
            background: linear-gradient(
                100deg,
                #2563eb,
                #7c3aed
            ) !important;

            color: white !important;
        }

        /* Hero */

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

        /* Responsive */

        @media (max-width: 900px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
        }

        @media (max-width: 600px) {
            .block-container {
                padding-left: .5rem;
                padding-right: .5rem;
            }
        }

        </style>
        """,
        unsafe_allow_html=True
    )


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
