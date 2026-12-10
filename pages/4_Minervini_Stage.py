
# ============================================================
# 📊 MINERVINI / WEINSTEIN STAGE ANALYZER
# Developed by SUJOY ROY
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import yfinance as yf


# ============================================================
# TITLE
# ============================================================

st.title("📊 Minervini / Weinstein Stage Analyzer")

st.caption(
    "NSE Stock Analysis • Weekly Price Data • "
    "30-Week Moving Average • Stage 1–4 Classification"
)

st.markdown(
    """
    Analyze an NSE stock using weekly price data,
    30-week moving average and moving-average slope.
    """
)


# ============================================================
# ANALYSIS SETTINGS
# ============================================================

with st.expander("⚙️ Analysis Settings", expanded=True):

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        symbol = st.text_input(
            "NSE Stock Symbol",
            value="CCL",
            placeholder="Example: RELIANCE, TCS, INFY, CCL",
            key="minervini_symbol"
        ).strip().upper()

    with col2:
        period = st.selectbox(
            "Historical Period",
            ["1y", "2y", "3y", "5y", "10y"],
            index=1,
            key="minervini_period"
        )

    with col3:
        st.write("")
        st.write("")
        analyze = st.button(
            "🔍 ANALYZE STOCK",
            type="primary",
            use_container_width=True,
            key="minervini_analyze"
        )


# ============================================================
# ROBUST CLOSE EXTRACTION
# ============================================================

def get_close(data):

    if data is None or data.empty:
        return None

    try:

        if isinstance(data.columns, pd.MultiIndex):

            close_positions = []

            for i, col in enumerate(data.columns):

                values = [
                    str(x).strip().lower()
                    for x in col
                ]

                if "close" in values:
                    close_positions.append(i)

            if not close_positions:
                return None

            close_data = data.iloc[:, close_positions[0]]

        else:

            close_column = next(
                (
                    col for col in data.columns
                    if str(col).strip().lower() == "close"
                ),
                None
            )

            if close_column is None:
                return None

            close_data = data[close_column]

        if isinstance(close_data, pd.DataFrame):

            if close_data.shape[1] == 0:
                return None

            close_data = close_data.iloc[:, 0]

        values = np.asarray(
            close_data,
            dtype="float64"
        ).reshape(-1)

        if len(values) != len(data.index):
            return None

        result = pd.Series(
            values,
            index=data.index,
            name="Close",
            dtype="float64"
        )

        result = result.replace(
            [np.inf, -np.inf],
            np.nan
        ).dropna()

        return result

    except Exception as e:

        st.error(
            f"Unable to extract Close price: {e}"
        )

        return None


# ============================================================
# PREPARE DATA
# ============================================================

def prepare_data(data):

    close = get_close(data)

    if close is None or close.empty:
        return pd.DataFrame()

    stock = pd.DataFrame({
        "Close": close
    })

    stock.index = pd.to_datetime(
        stock.index
    )

    stock = stock.sort_index()

    stock["MA30"] = (
        stock["Close"]
        .rolling(
            window=30,
            min_periods=30
        )
        .mean()
    )

    stock["MA_Slope"] = (
        stock["MA30"].diff()
    )

    stock["MA_Slope_%"] = (
        stock["MA30"].pct_change() * 100
    )

    stock["Price_vs_MA_%"] = (
        (stock["Close"] - stock["MA30"])
        / stock["Close"]
        * 100
    )

    return stock


# ============================================================
# STAGE CLASSIFICATION
# ============================================================

def classify_stage(row):

    price = row["Close"]
    ma = row["MA30"]
    slope = row["MA_Slope"]

    if pd.isna(ma) or pd.isna(slope):
        return "Indeterminate"

    # STAGE 1 — BASING

    if (
        abs(slope) < 0.1
        and abs(price - ma) < 0.05 * price
    ):
        return "Stage 1: Basing"

    # STAGE 2 — ADVANCING

    if (
        slope >= 0.1
        and price > ma
    ):
        return "Stage 2: Advancing"

    # STAGE 4 — DECLINING

    if (
        slope <= -0.1
        and price < ma
    ):
        return "Stage 4: Declining"

    # STAGE 3 — TOPPING

    if abs(slope) < 0.1:
        return "Stage 3: Topping"

    return "Indeterminate"


# ============================================================
# DISPLAY CURRENT STAGE
# ============================================================

def show_stage(stage):

    if stage == "Stage 1: Basing":

        st.info(
            """
            ## 🔵 STAGE 1
            ### Basing / Accumulation

            **Classification:** Stage 1: Basing
            """
        )

    elif stage == "Stage 2: Advancing":

        st.success(
            """
            ## 🟢 STAGE 2
            ### Advancing / Uptrend

            **Classification:** Stage 2: Advancing
            """
        )

    elif stage == "Stage 3: Topping":

        st.warning(
            """
            ## 🟠 STAGE 3
            ### Topping / Distribution

            **Classification:** Stage 3: Topping
            """
        )

    elif stage == "Stage 4: Declining":

        st.error(
            """
            ## 🔴 STAGE 4
            ### Declining / Downtrend

            **Classification:** Stage 4: Declining
            """
        )

    else:

        st.info(
            """
            ## ⚪ INDETERMINATE
            ### No clear stage

            The current conditions do not satisfy
            the defined Stage 1–4 rules.
            """
        )


# ============================================================
# DOWNLOAD FUNCTION
# ============================================================

@st.cache_data(ttl=1800, show_spinner=False)
def download_weekly_data(ticker, selected_period):

    return yf.download(
        ticker,
        period=selected_period,
        interval="1wk",
        auto_adjust=False,
        progress=False,
        threads=False
    )


# ============================================================
# MAIN ANALYSIS
# ============================================================

if analyze:

    if not symbol:

        st.warning(
            "Please enter an NSE stock symbol."
        )

        st.stop()

    ticker = symbol + ".NS"

    try:

        with st.spinner(
            f"📥 Downloading weekly data for {symbol}..."
        ):

            data = download_weekly_data(
                ticker,
                period
            )

    except Exception as e:

        st.error(
            f"Download failed: {e}"
        )

        st.stop()

    if data is None or data.empty:

        st.error(
            f"No data found for {symbol}. "
            "Please check the NSE stock symbol."
        )

        st.stop()

    stock = prepare_data(data)

    if stock.empty:

        st.error(
            "Unable to prepare stock data."
        )

        st.stop()

    stock["Stage"] = stock.apply(
        classify_stage,
        axis=1
    )

    valid = stock.dropna(
        subset=["MA30", "MA_Slope"]
    ).copy()

    if valid.empty:

        st.error(
            "Not enough weekly data to calculate "
            "the 30-week moving average."
        )

        st.stop()

    latest = valid.iloc[-1]

    latest_date = valid.index[-1]

    close = float(latest["Close"])
    ma30 = float(latest["MA30"])
    slope = float(latest["MA_Slope"])
    slope_pct = float(latest["MA_Slope_%"])
    price_vs_ma = float(latest["Price_vs_MA_%"])

    stage = latest["Stage"]

    # ========================================================
    # CURRENT STAGE
    # ========================================================

    st.markdown("---")

    st.subheader(
        f"📈 {symbol} — Current Stage"
    )

    show_stage(stage)

    st.caption(
        f"📅 Latest weekly data: "
        f"**{latest_date.strftime('%d-%m-%Y')}**"
    )

    # ========================================================
    # TECHNICAL METRICS
    # ========================================================

    st.markdown("### 📊 Current Technical Data")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Weekly Close",
        f"₹{close:,.2f}"
    )

    c2.metric(
        "30-Week MA",
        f"₹{ma30:,.2f}"
    )

    c3.metric(
        "MA Slope",
        f"{slope:.3f}"
    )

    c4.metric(
        "MA Slope %",
        f"{slope_pct:.2f}%"
    )

    c5.metric(
        "Price vs MA",
        f"{price_vs_ma:.2f}%"
    )

    # ========================================================
    # PRICE CHART
    # ========================================================

    st.markdown("---")

    st.subheader(
        "📈 Weekly Price vs 30-Week Moving Average"
    )

    chart_data = valid.sort_index(
        ascending=True
    )

    fig, ax = plt.subplots(
        figsize=(14, 7)
    )

    ax.plot(
        chart_data.index,
        chart_data["Close"],
        label="Weekly Close",
        linewidth=2
    )

    ax.plot(
        chart_data.index,
        chart_data["MA30"],
        label="30-Week MA",
        linewidth=2
    )

    ax.scatter(
        chart_data.index[-1],
        chart_data["Close"].iloc[-1],
        s=80,
        zorder=5
    )

    ax.set_title(
        f"{symbol} — Minervini / Weinstein Stage"
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Price (₹)")

    ax.grid(
        True,
        alpha=0.3
    )

    ax.legend()

    fig.autofmt_xdate()

    st.pyplot(
        fig,
        use_container_width=True
    )

    plt.close(fig)

    # ========================================================
    # STAGE HISTORY
    # ========================================================

    st.markdown("---")

    st.subheader("📊 Stage History")

    stage_order = [
        "Stage 1: Basing",
        "Stage 2: Advancing",
        "Stage 3: Topping",
        "Stage 4: Declining",
        "Indeterminate"
    ]

    stage_counts = (
        valid["Stage"]
        .value_counts()
        .reindex(stage_order, fill_value=0)
    )

    history = pd.DataFrame({
        "Stage": stage_counts.index,
        "Weeks": stage_counts.values
    })

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True
    )

    fig2, ax2 = plt.subplots(
        figsize=(10, 5)
    )

    ax2.bar(
        history["Stage"],
        history["Weeks"]
    )

    ax2.set_title(
        "Weeks Spent in Each Stage"
    )

    ax2.set_ylabel("Number of Weeks")

    ax2.tick_params(
        axis="x",
        rotation=25
    )

    ax2.grid(
        axis="y",
        alpha=0.3
    )

    fig2.tight_layout()

    st.pyplot(
        fig2,
        use_container_width=True
    )

    plt.close(fig2)

    # ========================================================
    # RECENT WEEKLY DATA
    # ========================================================

    st.markdown("---")

    st.subheader(
        "📅 Weekly Data — Latest First"
    )

    recent = (
        valid.tail(20)
        .sort_index(ascending=False)
        .copy()
    )

    recent_display = recent[
        [
            "Close",
            "MA30",
            "MA_Slope",
            "MA_Slope_%",
            "Price_vs_MA_%",
            "Stage"
        ]
    ].copy()

    recent_display.insert(
        0,
        "Date",
        recent_display.index.strftime("%d-%m-%Y")
    )

    recent_display = recent_display.reset_index(
        drop=True
    )

    st.dataframe(
        recent_display.style.format({
            "Close": "₹{:.2f}",
            "MA30": "₹{:.2f}",
            "MA_Slope": "{:.3f}",
            "MA_Slope_%": "{:.2f}%",
            "Price_vs_MA_%": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    # ========================================================
    # DOWNLOAD CSV
    # ========================================================

    st.markdown("---")

    st.subheader("💾 Download Analysis")

    csv_df = (
        valid.sort_index(ascending=False)
        .copy()
    )

    csv_df.index.name = "Date"

    csv_df = csv_df.reset_index()

    csv = csv_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download Full Stage Analysis CSV",
        data=csv,
        file_name=f"{symbol}_Minervini_Stage.csv",
        mime="text/csv",
        use_container_width=True
    )


# ============================================================
# INITIAL INFORMATION
# ============================================================

else:

    st.info(
        "Enter an NSE stock symbol in Analysis Settings "
        "and click ANALYZE STOCK."
    )

    st.markdown("---")

    st.subheader("📚 Stage Definitions")

    definitions = pd.DataFrame({
        "Stage": [
            "Stage 1",
            "Stage 2",
            "Stage 3",
            "Stage 4",
            "Indeterminate"
        ],
        "Description": [
            "Basing / Accumulation",
            "Advancing / Uptrend",
            "Topping / Distribution",
            "Declining / Downtrend",
            "No clear stage"
        ],
        "Rule": [
            "Flat MA + price near MA",
            "Rising MA + price above MA",
            "Flat MA + price away from MA",
            "Declining MA + price below MA",
            "Other combination"
        ]
    })

    st.dataframe(
        definitions,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.caption(
        """
        ⚠️ Stage classification is based on the mathematical
        rules implemented in this scanner. It is a technical
        analysis classification, not a prediction of future prices.
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "📊 NSE STOCK ANALYZER BY SUJOY ROY | "
    "Minervini / Weinstein Stage Analyzer"
)
