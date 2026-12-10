
# ============================================================
# 📈 NSE STOCK ANALYZER
# Jackpot / ACC / BR Signals
# ============================================================
# 👤 Developed by SUJOY ROY
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from datetime import datetime, timedelta
from nselib import capital_market

from ui_theme import apply_theme, render_navigation, render_hero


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
# 2. COMMON THEME AND NAVIGATION
# ============================================================

apply_theme()

render_navigation(active="Analyzer")


# ============================================================
# 3. HERO SECTION
# ============================================================

render_hero(
    "📊 NSE STOCK ANALYZER",
    "Market signals • Technical screening • Backtesting • Breakout research"
)


# ============================================================
# 4. SIGNAL LOGIC
# ============================================================

with st.container(border=True):

    st.markdown("### 📌 Signal Logic")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.success("🟢 JACKPOT")
        st.caption("Delivery ↑ + ACTION ↑")

    with col2:
        st.warning("🟡 ACC (G-LZ)")
        st.caption("Delivery ↑ + ACTION ↓")

    with col3:
        st.error("🔴 BR (G-HZ)")
        st.caption("Delivery ↓ + ACTION ↑")

    with col4:
        st.info("⚪ NA")
        st.caption("Delivery ↓ + ACTION ↓")


# ============================================================
# 5. STOCK SYMBOL INPUT
# ============================================================

st.markdown("### 🔎 Stock Analysis")

NAME = st.text_input(
    "**Enter NSE Stock Symbol:**",
    placeholder="e.g. TCS, INFY, RELIANCE"
).strip().upper()


# ============================================================
# 6. NSE DATA FETCHING FUNCTION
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

        except Exception as e:

            st.warning(
                f"⚠️ NSE request failed for "
                f"{from_date} → {to_date}: {e}"
            )

        current_start = current_end + timedelta(days=1)

    if not all_data:
        return pd.DataFrame()

    df = pd.concat(
        all_data,
        ignore_index=True
    )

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
# 7. MAIN ANALYSIS
# ============================================================

if NAME:

    try:

        with st.spinner(f"Fetching NSE data for {NAME}..."):

            df = fetch_nse_data(NAME)

        if df.empty:

            st.error("❌ No NSE data received.")
            st.stop()

        # ----------------------------------------------------
        # DATE CLEANING
        # ----------------------------------------------------

        if "Date" in df.columns:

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

        latest_nse_date = df["Date"].max()
        oldest_nse_date = df["Date"].min()

        st.info(
            f"📅 NSE data received: "
            f"{oldest_nse_date.strftime('%d-%b-%Y')} → "
            f"{latest_nse_date.strftime('%d-%b-%Y')}"
        )

        # ----------------------------------------------------
        # COLUMN CLEANING
        # ----------------------------------------------------

        df.columns = (
            df.columns.astype(str)
            .str.replace(" ", "", regex=True)
            .str.strip()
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
                "❌ Total traded quantity column "
                "was not found in NSE response."
            )

            st.write(
                "Available columns:",
                df.columns.tolist()
            )

            st.stop()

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
                f"❌ Missing required NSE columns: {missing_cols}"
            )

            st.write(
                "Available columns:",
                df.columns.tolist()
            )

            st.stop()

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
                df[col].astype(str)
                .str.replace(",", "", regex=False)
            )

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

        df = df.dropna(
            subset=["Date", "ClosePrice"]
        )

        df = df.sort_values(
            "Date",
            ascending=False
        ).reset_index(drop=True)

        df["No.ofTrades"] = (
            df["No.ofTrades"].replace(0, np.nan)
        )

        # ====================================================
        # 8. ACTION CALCULATION
        # ====================================================

        df["ACTION"] = (
            df["TotalTradedQuantity"] /
            df["No.ofTrades"]
        ).round(2)

        avgACTION = df["ACTION"].mean(skipna=True)

        avgDEL = df["%DlyQttoTradedQty"].mean(
            skipna=True
        )

        df["avgACTION"] = round(avgACTION, 2)

        df["avg%DEL"] = round(avgDEL, 2)

        # ====================================================
        # 9. PERCENTAGE CHANGE CALCULATION
        # ====================================================

        df["%chngACT"] = (

            (
                (df["ACTION"] - avgACTION) /
                avgACTION * 100
            ).round(2)

            if pd.notna(avgACTION) and avgACTION != 0
            else np.nan
        )

        df["%chngDEL"] = (

            (
                (
                    df["%DlyQttoTradedQty"] - avgDEL
                ) / avgDEL * 100
            ).round(2)

            if pd.notna(avgDEL) and avgDEL != 0
            else np.nan
        )

        # ====================================================
        # 10. PRICE CHANGE CALCULATION
        # ====================================================

        df["SHIFT"] = df["ClosePrice"].shift(1)

        df["%iCHANGE"] = (

            (
                (
                    df["SHIFT"] - df["ClosePrice"]
                ) / df["ClosePrice"] * 100
            ).round(2)

        )

        df["%CHANGE"] = (
            df["%iCHANGE"].shift(-1).round(2)
        )

        # ====================================================
        # 11. JACKPOT / ACC / BR SIGNAL GENERATION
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
        # 12. LATEST TRADING DAY
        # ====================================================

        if df.empty:
            st.error("No valid trading records available.")
            st.stop()

        current = df.iloc[0]

        current_date = current["Date"]

        st.markdown("---")

        st.subheader("📌 Latest NSE Trading Day")

        st.success(
            f"📅 {current_date.strftime('%d-%b-%Y')}"
        )

        # ----------------------------------------------------
        # METRIC CARDS
        # ----------------------------------------------------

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
        # SIGNAL DISPLAY
        # ----------------------------------------------------

        signal = current["REMARKS"]

        if signal == "JACKPOT":

            st.success(
                f"🟢 JACKPOT — {NAME}"
            )

        elif signal == "ACC(G-LZ)":

            st.warning(
                f"🟡 ACCUMULATION — {NAME}"
            )

        elif signal == "BR(G-HZ)":

            st.error(
                f"🔴 BR / DISTRIBUTION — {NAME}"
            )

        else:

            st.info(
                f"⚪ SIGNAL: {signal}"
            )

        # ====================================================
        # 13. DETAILED LATEST DAY ANALYSIS
        # ====================================================

        st.markdown("---")

        st.subheader(
            "📊 Latest Trading Day Detailed Analysis"
        )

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
        # 14. PRICE, 30 EMA AND SIGNAL CHART
        # ====================================================

        st.markdown("---")

        st.subheader(
            "📈 Price, 30 EMA & Signals"
        )

        df_plot = df.sort_values(
            "Date"
        ).copy()

        df_plot["30EMA"] = (
            df_plot["ClosePrice"]
            .ewm(span=30, adjust=False)
            .mean()
        )

        fig = go.Figure()

        # CLOSE PRICE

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

        # 30 EMA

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

        # SIGNAL COLORS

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
                rangeslider=dict(
                    visible=True
                )
            ),

            yaxis_title="Price (₹)"

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ====================================================
        # 15. LAST 50 TRADING DAYS ANALYSIS
        # ====================================================

        st.markdown("---")

        st.subheader(
            "📋 Last 50 Trading Days Analysis"
        )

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
        # 16. DEBUG INFORMATION
        # ====================================================

        with st.expander(
            "🔧 NSE Data Debug Information"
        ):

            st.write(
                "nselib version: 2.5.1"
            )

            st.write(
                "Rows received:",
                len(df)
            )

            st.write(
                "Oldest NSE date:",
                oldest_nse_date.strftime("%d-%b-%Y")
            )

            st.write(
                "Latest NSE date:",
                latest_nse_date.strftime("%d-%b-%Y")
            )

            st.write(
                "Available columns:",
                df.columns.tolist()
            )

    except Exception as e:

        st.error(
            f"⚠️ Error fetching NSE data: {e}"
        )

        st.exception(e)

else:

    st.info(
        "Please enter a valid NSE stock symbol to begin."
    )
