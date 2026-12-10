
# ============================================================
# NSE STOCK ANALYZER
# Central App + Colourful Horizontal Top Navigation
# Global Download Filename System
# Developed by SUJOY ROY
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

from datetime import datetime, timedelta
from nselib import capital_market

from ui_theme import apply_theme, render_hero


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NSE Stock Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# 2. GLOBAL DOWNLOAD FILENAME SYSTEM
# ============================================================

def download_filename(original_filename):

    name, extension = os.path.splitext(original_filename)

    timestamp = datetime.now().strftime("%d%m%Y%H%M%S")

    return f"{name}_{timestamp}{extension}"


# ============================================================
# 3. ANALYZER DATA FETCHING
# ============================================================

def fetch_nse_data(symbol):

    today = datetime.now().date()
    start_date = today - timedelta(days=190)

    all_data = []
    current_start = start_date

    while current_start <= today:

        current_end = min(
            current_start + timedelta(days=27),
            today
        )

        from_date = current_start.strftime("%d-%m-%Y")
        to_date = current_end.strftime("%d-%m-%Y")

        try:

            temp = capital_market.price_volume_and_deliverable_position_data(
                symbol=symbol,
                from_date=from_date,
                to_date=to_date
            )

            if temp is not None and not temp.empty:
                all_data.append(temp.copy())

        except Exception as exc:

            st.warning(
                f"NSE request failed for "
                f"{from_date} to {to_date}: {exc}"
            )

        current_start = current_end + timedelta(days=1)

    if not all_data:
        return pd.DataFrame()

    df = pd.concat(all_data, ignore_index=True)

    if "Date" in df.columns:

        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce",
            dayfirst=True
        )

        df = df.drop_duplicates(
            subset=["Date"],
            keep="last"
        )

    return df


# ============================================================
# 4. ANALYZER PAGE
# ============================================================

def analyzer_page():

    render_hero(
        "📊 NSE STOCK ANALYZER",
        "Market signals • Technical screening • Backtesting • Breakout research"
    )

    # --------------------------------------------------------
    # SIGNAL LOGIC
    # --------------------------------------------------------

    st.markdown("### 📌 Signal Logic")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.success("🟢 JACKPOT")

        st.caption(
            "Delivery above average + ACTION above average"
        )

    with c2:

        st.warning("🟡 ACC (G-LZ)")

        st.caption(
            "Delivery above average + ACTION below average"
        )

    with c3:

        st.error("🔴 BR (G-HZ)")

        st.caption(
            "Delivery below average + ACTION above average"
        )

    with c4:

        st.info("⚪ NA")

        st.caption(
            "Delivery below average + ACTION below average"
        )

    # --------------------------------------------------------
    # STOCK INPUT
    # --------------------------------------------------------

    st.markdown("### 🔎 Stock Analysis")

    NAME = st.text_input(
        "Enter NSE Stock Symbol",
        placeholder="e.g. TCS, INFY, RELIANCE",
        key="analyzer_symbol"
    ).strip().upper()

    if not NAME:

        st.info(
            "Enter an NSE stock symbol to begin analysis."
        )

        return

    # --------------------------------------------------------
    # FETCH DATA
    # --------------------------------------------------------

    try:

        with st.spinner(f"Fetching NSE data for {NAME}..."):

            df = fetch_nse_data(NAME)

        if df.empty:

            st.error(
                "No NSE data received for this symbol."
            )

            return

        # ----------------------------------------------------
        # DATE CLEANING
        # ----------------------------------------------------

        df.columns = (
            df.columns.astype(str)
            .str.replace(" ", "", regex=True)
            .str.strip()
        )

        if "Date" not in df.columns:

            st.error("Date column was not found in NSE data.")
            return

        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce",
            dayfirst=True
        )

        df = df.dropna(subset=["Date"])

        df = df.sort_values(
            "Date",
            ascending=False
        ).reset_index(drop=True)

        if df.empty:

            st.error("No valid trading dates were received.")
            return

        latest_nse_date = df["Date"].max()
        oldest_nse_date = df["Date"].min()

        st.info(
            f"📅 NSE data received: "
            f"{oldest_nse_date.strftime('%d-%b-%Y')} → "
            f"{latest_nse_date.strftime('%d-%b-%Y')}"
        )

        # ----------------------------------------------------
        # VOLUME COLUMN DETECTION
        # ----------------------------------------------------

        volume_candidates = [
            "TotalTradedQuantity",
            "TradedQty",
            "TOTTRDQTY",
            "TotalTradedQty"
        ]

        volume_col = next(
            (
                col for col in volume_candidates
                if col in df.columns
            ),
            None
        )

        if volume_col is None:

            st.error(
                "Total traded quantity column was not found."
            )

            st.write("Available columns:", df.columns.tolist())
            return

        df.rename(
            columns={
                volume_col: "TotalTradedQuantity"
            },
            inplace=True
        )

        # ----------------------------------------------------
        # REQUIRED COLUMNS
        # ----------------------------------------------------

        required_cols = [
            "Date",
            "ClosePrice",
            "TotalTradedQuantity",
            "No.ofTrades",
            "%DlyQttoTradedQty"
        ]

        missing_cols = [
            col for col in required_cols
            if col not in df.columns
        ]

        if missing_cols:

            st.error(
                f"Missing required NSE columns: {missing_cols}"
            )

            st.write("Available columns:", df.columns.tolist())
            return

        df = df[required_cols].copy()

        df["Symbol"] = NAME

        df.replace(
            ["-", "—", ""],
            np.nan,
            inplace=True
        )

        # ----------------------------------------------------
        # NUMERIC CONVERSION
        # ----------------------------------------------------

        numeric_cols = [
            "ClosePrice",
            "TotalTradedQuantity",
            "No.ofTrades",
            "%DlyQttoTradedQty"
        ]

        for col in numeric_cols:

            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", "", regex=False)
            )

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

        df = df.dropna(subset=["Date", "ClosePrice"])

        df = df.sort_values(
            "Date",
            ascending=False
        ).reset_index(drop=True)

        if df.empty:

            st.error("No valid NSE records available.")
            return

        df["No.ofTrades"] = df["No.ofTrades"].replace(
            0,
            np.nan
        )

        # ====================================================
        # ACTION CALCULATION
        # ====================================================

        df["ACTION"] = (
            df["TotalTradedQuantity"] /
            df["No.ofTrades"]
        ).round(2)

        avgACTION = df["ACTION"].mean(skipna=True)
        avgDEL = df["%DlyQttoTradedQty"].mean(skipna=True)

        df["avgACTION"] = round(avgACTION, 2)
        df["avg%DEL"] = round(avgDEL, 2)

        # ====================================================
        # PERCENTAGE CHANGE
        # ====================================================

        if pd.notna(avgACTION) and avgACTION != 0:

            df["%chngACT"] = (
                (df["ACTION"] - avgACTION) /
                avgACTION * 100
            ).round(2)

        else:

            df["%chngACT"] = np.nan

        if pd.notna(avgDEL) and avgDEL != 0:

            df["%chngDEL"] = (
                (df["%DlyQttoTradedQty"] - avgDEL) /
                avgDEL * 100
            ).round(2)

        else:

            df["%chngDEL"] = np.nan

        # ====================================================
        # PRICE CHANGE
        # ====================================================

        df["SHIFT"] = df["ClosePrice"].shift(1)

        df["%iCHANGE"] = (
            (
                (df["SHIFT"] - df["ClosePrice"]) /
                df["ClosePrice"] * 100
            ).round(2)
        )

        df["%CHANGE"] = df["%iCHANGE"].shift(-1).round(2)

        # ====================================================
        # SIGNAL GENERATION
        # ====================================================

        conditions = [

            (
                (df["%DlyQttoTradedQty"] > df["avg%DEL"]) &
                (df["ACTION"] < df["avgACTION"])
            ),

            (
                (df["%DlyQttoTradedQty"] < df["avg%DEL"]) &
                (df["ACTION"] > df["avgACTION"])
            ),

            (
                (df["%DlyQttoTradedQty"] > df["avg%DEL"]) &
                (df["ACTION"] > df["avgACTION"])
            ),

            (
                (df["%DlyQttoTradedQty"] < df["avg%DEL"]) &
                (df["ACTION"] < df["avgACTION"])
            )
        ]

        df["REMARKS"] = np.select(
            conditions,
            [
                "ACC(G-LZ)",
                "BR(G-HZ)",
                "JACKPOT",
                "NA"
            ],
            default="NA"
        )

        # ====================================================
        # LATEST TRADING DAY
        # ====================================================

        current = df.iloc[0]
        current_date = current["Date"]

        st.divider()

        st.subheader("📌 Latest NSE Trading Day")

        st.success(
            f"📅 {current_date.strftime('%d-%b-%Y')}"
        )

        c1, c2, c3, c4, c5 = st.columns(5)

        c1.metric(
            "Close Price",
            (
                f"₹{current['ClosePrice']:,.2f}"
                if pd.notna(current["ClosePrice"])
                else "N/A"
            )
        )

        c2.metric(
            "ACTION",
            (
                f"{current['ACTION']:,.2f}"
                if pd.notna(current["ACTION"])
                else "N/A"
            )
        )

        c3.metric(
            "Delivery %",
            (
                f"{current['%DlyQttoTradedQty']:.2f}%"
                if pd.notna(current["%DlyQttoTradedQty"])
                else "N/A"
            )
        )

        c4.metric(
            "ACTION vs Avg",
            (
                f"{current['%chngACT']:.2f}%"
                if pd.notna(current["%chngACT"])
                else "N/A"
            )
        )

        c5.metric(
            "DEL vs Avg",
            (
                f"{current['%chngDEL']:.2f}%"
                if pd.notna(current["%chngDEL"])
                else "N/A"
            )
        )

        # ----------------------------------------------------
        # SIGNAL RESULT
        # ----------------------------------------------------

        signal = current["REMARKS"]

        if signal == "JACKPOT":

            st.success(f"🟢 JACKPOT — {NAME}")

        elif signal == "ACC(G-LZ)":

            st.warning(f"🟡 ACCUMULATION — {NAME}")

        elif signal == "BR(G-HZ)":

            st.error(f"🔴 BR / DISTRIBUTION — {NAME}")

        else:

            st.info(f"⚪ SIGNAL: {signal}")

        # ====================================================
        # LATEST DAY DETAIL
        # ====================================================

        st.divider()

        st.subheader("📊 Latest Trading Day Detailed Analysis")

        current_display = pd.DataFrame({

            "Date": [
                current_date.strftime("%d-%b-%Y")
            ],

            "Close Price": [
                current["ClosePrice"]
            ],

            "Total Traded Qty": [
                current["TotalTradedQuantity"]
            ],

            "No. of Trades": [
                current["No.ofTrades"]
            ],

            "ACTION": [
                current["ACTION"]
            ],

            "Avg ACTION": [
                current["avgACTION"]
            ],

            "% ACTION vs Avg": [
                current["%chngACT"]
            ],

            "Delivery %": [
                current["%DlyQttoTradedQty"]
            ],

            "Avg Delivery %": [
                current["avg%DEL"]
            ],

            "% Delivery vs Avg": [
                current["%chngDEL"]
            ],

            "SIGNAL": [
                current["REMARKS"]
            ]
        })

        st.dataframe(
            current_display,
            use_container_width=True,
            hide_index=True
        )

        # ====================================================
        # PRICE + 30 EMA + SIGNAL CHART
        # ====================================================

        st.divider()

        st.subheader("📈 Price, 30 EMA & Signals")

        df_plot = df.sort_values("Date").copy()

        df_plot["30EMA"] = (
            df_plot["ClosePrice"]
            .ewm(span=30, adjust=False)
            .mean()
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=df_plot["Date"],
                y=df_plot["ClosePrice"],
                mode="lines",
                name="Close Price",
                line=dict(
                    width=2.5,
                    color="#2563eb"
                )
            )
        )

        fig.add_trace(
            go.Scatter(
                x=df_plot["Date"],
                y=df_plot["30EMA"],
                mode="lines",
                name="30 EMA",
                line=dict(
                    width=2,
                    dash="dash",
                    color="#f59e0b"
                )
            )
        )

        signal_colors = {
            "JACKPOT": "#16a34a",
            "ACC(G-LZ)": "#eab308",
            "BR(G-HZ)": "#dc2626"
        }

        for label, color in signal_colors.items():

            temp = df_plot[
                df_plot["REMARKS"] == label
            ]

            fig.add_trace(
                go.Scatter(
                    x=temp["Date"],
                    y=temp["ClosePrice"],
                    mode="markers",
                    name=label,
                    marker=dict(
                        color=color,
                        size=9,
                        line=dict(
                            color="white",
                            width=1
                        )
                    ),
                    hovertemplate=(
                        "Date: %{x|%d-%b-%Y}"
                        "<br>Price: ₹%{y:.2f}"
                        "<extra>" + label + "</extra>"
                    )
                )
            )

        fig.update_layout(
            title=f"{NAME} – Close Price, 30 EMA & Signals",
            template="plotly_white",
            height=520,
            hovermode="x unified",
            margin=dict(
                l=15,
                r=15,
                t=55,
                b=15
            ),
            legend=dict(
                orientation="h",
                y=1.08
            ),
            xaxis=dict(
                rangeslider=dict(visible=True)
            ),
            yaxis_title="Price (₹)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ====================================================
        # LAST 50 TRADING DAYS
        # ====================================================

        st.divider()

        st.subheader("📋 Last 50 Trading Days Analysis")

        df_display = df[
            [
                "Date",
                "%chngACT",
                "%chngDEL",
                "REMARKS",
                "ClosePrice",
                "%CHANGE",
                "%DlyQttoTradedQty"
            ]
        ].head(50).copy()

        df_display["Date"] = (
            df_display["Date"].dt.strftime("%d-%b-%Y")
        )

        st.dataframe(
            df_display.style.background_gradient(
                cmap="coolwarm",
                subset=[
                    "%chngACT",
                    "%chngDEL",
                    "%DlyQttoTradedQty"
                ]
            ),
            use_container_width=True,
            hide_index=True
        )

        # ====================================================
        # DEBUG
        # ====================================================

        with st.expander("🔧 NSE Data Debug Information"):

            st.write("nselib version: 2.5.1")
            st.write("Rows received:", len(df))

            st.write(
                "Oldest NSE date:",
                oldest_nse_date.strftime("%d-%b-%Y")
            )

            st.write(
                "Latest NSE date:",
                latest_nse_date.strftime("%d-%b-%Y")
            )

            st.write("Available columns:", df.columns.tolist())

    except Exception as exc:

        st.error(f"⚠️ Error fetching NSE data: {exc}")
        st.exception(exc)


# ============================================================
# 5. GLOBAL THEME
# ============================================================

apply_theme()


# ============================================================
# 6. COLOURFUL TOP NAVIGATION CSS
# ============================================================

st.markdown("""
<style>

/* ==========================================================
   TOP NAVIGATION CONTAINER
   ========================================================== */

[data-testid="stNav"] {
    background: transparent !important;
    padding: 8px 4px 14px 4px !important;
}

/* Navigation links container */

[data-testid="stNav"] [data-testid="stNavLinkContainer"] {
    gap: 9px !important;
}

/* ==========================================================
   COMMON NAVIGATION BUTTON DESIGN
   ========================================================== */

[data-testid="stNav"] [data-testid="stNavLink"] {

    border-radius: 11px !important;

    padding: 10px 15px !important;

    margin: 3px 2px !important;

    min-height: 43px !important;

    border: 1px solid #d5deeb !important;

    background: #edf2f8 !important;

    color: #26364a !important;

    font-weight: 750 !important;

    font-size: 13px !important;

    transition:
        all 0.28s ease-in-out !important;

    box-shadow:
        0 2px 5px rgba(0,0,0,0.06) !important;

}

/* ==========================================================
   INDIVIDUAL TAB COLOURS
   ========================================================== */

/* 1. ANALYZER */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(1) {
    background: #dbeafe !important;
    border-color: #93c5fd !important;
}

/* 2. NEWS */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(2) {
    background: #fce7f3 !important;
    border-color: #f9a8d4 !important;
}

/* 3. STOCK SCANNER */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(3) {
    background: #dcfce7 !important;
    border-color: #86efac !important;
}

/* 4. RSI14 BACKTEST */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(4) {
    background: #fef3c7 !important;
    border-color: #fcd34d !important;
}

/* 5. MINERVINI STAGE */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(5) {
    background: #ede9fe !important;
    border-color: #c4b5fd !important;
}

/* 6. RESISTANCE TO SUPPORT */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(6) {
    background: #ffedd5 !important;
    border-color: #fdba74 !important;
}

/* 7. BJ EXPERT SCAN */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(7) {
    background: #cffafe !important;
    border-color: #67e8f9 !important;
}

/* 8. LONG CONSOLIDATION */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(8) {
    background: #f3e8ff !important;
    border-color: #d8b4fe !important;
}

/* 9. MULTIBAGGER */

[data-testid="stNav"] [data-testid="stNavLink"]:nth-of-type(9) {
    background: #fee2e2 !important;
    border-color: #fca5a5 !important;
}

/* ==========================================================
   HOVER EFFECT
   ========================================================== */

[data-testid="stNav"] [data-testid="stNavLink"]:hover {

    transform: translateY(-4px) scale(1.025) !important;

    box-shadow:
        0 7px 16px rgba(0,0,0,0.16) !important;

    border-color: #2563eb !important;

    filter: brightness(0.96);

}

/* ==========================================================
   SELECTED / ACTIVE NAVIGATION TAB
   ========================================================== */

[data-testid="stNav"] [data-testid="stNavLink"][aria-current="page"],
[data-testid="stNav"] [data-testid="stNavLink"][aria-selected="true"] {

    background: linear-gradient(
        135deg,
        #1565c0,
        #6d28d9,
        #9333ea
    ) !important;

    color: #ffffff !important;

    border: 1px solid #5b21b6 !important;

    font-weight: 800 !important;

    box-shadow:
        0 5px 15px rgba(91,33,182,0.30) !important;

    transform: translateY(-2px) !important;

}

/* Active tab text */

[data-testid="stNav"] [data-testid="stNavLink"][aria-current="page"] *,
[data-testid="stNav"] [data-testid="stNavLink"][aria-selected="true"] * {

    color: #ffffff !important;

}

/* ==========================================================
   ICON STYLING
   ========================================================== */

[data-testid="stNav"] [data-testid="stNavLink"] svg {

    width: 17px !important;
    height: 17px !important;

    margin-right: 5px !important;

}

/* ==========================================================
   NAVIGATION TEXT
   ========================================================== */

[data-testid="stNav"] [data-testid="stNavLink"] p {

    font-size: 13px !important;

    font-weight: 750 !important;

    margin: 0 !important;

}

/* ==========================================================
   RESPONSIVE DESIGN
   ========================================================== */

@media (max-width: 1100px) {

    [data-testid="stNav"] [data-testid="stNavLink"] {

        padding: 8px 10px !important;

        font-size: 12px !important;

    }

}

@media (max-width: 650px) {

    [data-testid="stNav"] [data-testid="stNavLink"] {

        padding: 7px 9px !important;

        margin: 3px !important;

        font-size: 11px !important;

    }

}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 7. CENTRAL HORIZONTAL NAVIGATION
# ============================================================

pages = [

    st.Page(
        analyzer_page,
        title="Analyzer",
        icon="🏠",
        default=True
    ),

    st.Page(
        "pages/9_Stock_News_Analyzer.py",
        title="News",
        icon="📰"
    ),

    st.Page(
        "pages/2_Stock_Scanner.py",
        title="Stock Scanner",
        icon="📊"
    ),

    st.Page(
        "pages/3_RSI14_Backtest.py",
        title="RSI14 Backtest",
        icon="📈"
    ),

    st.Page(
        "pages/4_Minervini_Stage.py",
        title="Minervini Stage",
        icon="🚀"
    ),

    st.Page(
        "pages/5_Resistance_Became_Support.py",
        title="Resistance → Support",
        icon="🎯"
    ),

    st.Page(
        "pages/6_BJ_Expert_Scan.py",
        title="BJ Expert Scan",
        icon="💎"
    ),

    st.Page(
        "pages/8_Long_Consolidation_Breakout.py",
        title="Long Consolidation",
        icon="🧱"
    ),

    st.Page(
        "pages/7_🚀 Multibagger_Early_Detector.py",
        title="Multibagger Detector",
        icon="🌱"
    )

]


# ============================================================
# 8. RUN NAVIGATION
# ============================================================

pg = st.navigation(
    pages,
    position="top"
)

pg.run()


# ============================================================
# END OF APPLICATION
# DEVELOPED BY SUJOY ROY
# ============================================================
