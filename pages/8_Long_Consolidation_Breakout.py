
import time

import pandas as pd
import streamlit as st
from download_utils import download_filename
from breakout_engine import (
    analyse_latest,
    backtest_events,
    download_batch,
    get_nse_universe,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Long Consolidation Breakout",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 Long Consolidation Breakout Scanner")
st.caption(
    "Full NSE EQ universe • Daily + Weekly confirmation • "
    "90–120 trading-day bases"
)


# ============================================================
# METHODOLOGY
# ============================================================

with st.expander("Scanner methodology", expanded=False):
    st.markdown(
        """
        - Base window: 90–120 completed daily candles, excluding the signal candle.
        - Range: (highest base high / lowest base low − 1) × 100; default maximum 25%.
        - Resistance: highest high in the base; at least two separated tests within 1.5%.
        - Pre-breakout: close is below resistance and within 5% of it.
        - Confirmed breakout: close exceeds prior resistance by 0.3% and volume is at least the configured multiple of the prior 20-day average. A price break on weak volume is labelled separately.
        - Weekly filter: latest available completed weekly close above its 10-week EMA, with EMA rising versus two weeks earlier.
        - Backtest entry: next session open; exits: close after 5/10/20/30 trading sessions.

        The thresholds are screening defaults, not universal market laws.

        Yahoo Finance may omit or delay symbols and is not an exchange-grade execution feed.
        """
    )


# ============================================================
# SCANNER SETTINGS
# ============================================================

with st.sidebar:
    st.header("Scanner settings")

    min_days = st.number_input(
        "Minimum base days",
        min_value=60,
        max_value=150,
        value=90,
        step=5
    )

    max_days = st.number_input(
        "Maximum base days",
        min_value=int(min_days),
        max_value=180,
        value=max(120, int(min_days)),
        step=5
    )

    max_range = st.slider(
        "Maximum base range (%)",
        8.0, 40.0, 25.0, 1.0
    )

    near_pct = st.slider(
        "Near resistance threshold (%)",
        1.0, 10.0, 5.0, 0.5
    )

    breakout_vol = st.slider(
        "Breakout volume multiple",
        1.0, 3.0, 1.5, 0.1
    )

    weekly_filter = st.checkbox(
        "Require weekly trend confirmation",
        value=True
    )

    batch_size = st.select_slider(
        "Download batch size",
        options=[20, 30, 40, 50, 75],
        value=40
    )

    period = st.selectbox(
        "Historical data period",
        ["2y", "3y", "5y"],
        index=1
    )

    include_etfs = st.checkbox(
        "Include ETFs / non-EQ series",
        value=False
    )


# ============================================================
# TABS
# ============================================================

scan_tab, backtest_tab, help_tab = st.tabs(
    [
        "🔎 Live Scanner",
        "🧪 Historical Backtest",
        "📘 How to use"
    ]
)


# ============================================================
# CACHED DATA FUNCTIONS
# ============================================================

@st.cache_data(ttl=3600, show_spinner=False)
def cached_universe(include_non_eq):
    return get_nse_universe(include_non_eq)


@st.cache_data(ttl=1800, show_spinner=False)
def cached_download(symbols_tuple, period_value):
    return download_batch(
        list(symbols_tuple),
        period=period_value
    )


# ============================================================
# FETCH PRICE DATA
# ============================================================

def fetch_all_prices(symbols, period_value, batch):

    collected = {}

    chunks = [
        symbols[i:i + batch]
        for i in range(0, len(symbols), batch)
    ]

    progress = st.progress(0)
    status = st.empty()

    for n, chunk in enumerate(chunks, 1):

        status.info(
            f"Downloading batch {n}/{len(chunks)} "
            f"({len(chunk)} symbols)…"
        )

        try:

            data = cached_download(
                tuple(chunk),
                period_value
            )

            collected.update(data)

        except Exception as exc:

            st.warning(
                f"Batch {n} could not be downloaded: {exc}"
            )

        progress.progress(
            n / max(1, len(chunks))
        )

        time.sleep(0.15)

    status.empty()
    progress.empty()

    return collected


# ============================================================
# LIVE SCANNER TAB
# ============================================================

with scan_tab:

    left, right = st.columns([1, 2])

    with left:

        scan_scope = st.radio(
            "Universe",
            ["Full NSE EQ", "Enter symbols"],
            index=0
        )

    with right:

        manual_symbols = st.text_input(
            "Symbols (only for Enter symbols)",
            placeholder="RELIANCE,TCS,INFY,HDFCBANK,ICICIBANK"
        )

    run_scan = st.button(
        "🚀 RUN FULL NSE SCAN",
        type="primary",
        use_container_width=True
    )

    # --------------------------------------------------------
    # RUN SCAN
    # --------------------------------------------------------

    if run_scan:

        try:

            if scan_scope == "Enter symbols":

                symbols = list(
                    dict.fromkeys(
                        x.strip().upper().replace(".NS", "")
                        for x in manual_symbols.replace("\n", ",").split(",")
                        if x.strip()
                    )
                )

                if not symbols:

                    st.warning(
                        "Please enter at least one NSE symbol."
                    )

                    st.stop()

            else:

                with st.spinner(
                    "Loading current NSE equity universe…"
                ):

                    universe = cached_universe(include_etfs)

                symbols = universe["SYMBOL"].tolist()

            st.info(
                f"Symbols queued: {len(symbols):,}. "
                "Data is fetched in batches; failed/unsupported tickers are skipped."
            )

            price_data = fetch_all_prices(
                symbols,
                period,
                int(batch_size)
            )

            results = []
            errors = []

            progress = st.progress(0)
            status = st.empty()

            for i, (symbol, frame) in enumerate(
                price_data.items(), 1
            ):

                try:

                    item = analyse_latest(
                        frame,
                        symbol,
                        int(min_days),
                        int(max_days),
                        float(max_range),
                        float(near_pct),
                        float(breakout_vol),
                        bool(weekly_filter)
                    )

                    if item:
                        results.append(item)

                except Exception as exc:

                    errors.append({
                        "Symbol": symbol,
                        "Error": str(exc)
                    })

                progress.progress(
                    i / max(1, len(price_data))
                )

                if i % 25 == 0:

                    status.info(
                        f"Analysed {i:,}/{len(price_data):,} "
                        "downloaded symbols…"
                    )

            progress.empty()
            status.empty()

            result_df = pd.DataFrame(results)

            if not result_df.empty:

                result_df = result_df.sort_values(
                    ["Score", "Status", "Base Days"],
                    ascending=[False, True, False]
                ).reset_index(drop=True)

                st.session_state["lcb_scan_results"] = result_df

                st.success(
                    f"Found {len(result_df)} qualifying setups "
                    f"from {len(price_data):,} downloaded symbols."
                )

            else:

                st.session_state["lcb_scan_results"] = pd.DataFrame()

                st.warning(
                    "No stocks matched the current filters. "
                    "Try widening the range or reviewing the weekly filter."
                )

            st.session_state["lcb_scan_errors"] = errors

        except Exception as exc:

            st.error(f"Scanner failed: {exc}")
            st.exception(exc)

    # --------------------------------------------------------
    # DISPLAY SCAN RESULTS
    # --------------------------------------------------------

    results = st.session_state.get(
        "lcb_scan_results",
        pd.DataFrame()
    )

    if not results.empty:

        pre = int(
            (results["Status"] == "PRE-BREAKOUT").sum()
        )

        confirmed = int(
            (results["Status"] == "CONFIRMED BREAKOUT").sum()
        )

        a, b, c = st.columns(3)

        a.metric("Qualifying stocks", len(results))
        b.metric("Pre-breakout", pre)
        c.metric("Confirmed breakouts", confirmed)

        selected_status = st.multiselect(
            "Show setup type",
            ["PRE-BREAKOUT", "CONFIRMED BREAKOUT"],
            default=["PRE-BREAKOUT", "CONFIRMED BREAKOUT"]
        )

        view = results[
            results["Status"].isin(selected_status)
        ]

        st.dataframe(
            view,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------------
        # DOWNLOAD SCANNER RESULTS
        # Filename: lon_con_br_DDMMYYYYHHMMSS.csv
        # ----------------------------------------------------

        st.download_button(
            "⬇️ Download scanner results CSV",
            data=view.to_csv(index=False).encode("utf-8"),
            file_name=download_filename(
                "lon_con_br.csv"
            ),
            mime="text/csv"
        )

    errors = st.session_state.get(
        "lcb_scan_errors",
        []
    )

    if errors:

        with st.expander(
            f"Skipped symbols / download errors ({len(errors)})"
        ):

            st.dataframe(
                pd.DataFrame(errors),
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# HISTORICAL BACKTEST TAB
# ============================================================

with backtest_tab:

    st.subheader("Historical event-study backtest")

    st.caption(
        "Tests historical pre-breakout and confirmed-breakout signals separately. "
        "Entry is the next trading session open; returns are measured "
        "at the close after each horizon."
    )

    bt_scope = st.radio(
        "Backtest universe",
        ["Current scan results", "Enter symbols"],
        horizontal=True,
        key="bt_scope"
    )

    bt_symbols_text = st.text_input(
        "Backtest symbols",
        placeholder="RELIANCE,TCS,INFY,HDFCBANK,ICICIBANK",
        key="bt_symbols"
    )

    bt_run = st.button(
        "🧪 RUN HISTORICAL BACKTEST",
        type="primary",
        use_container_width=True
    )

    if bt_run:

        if bt_scope == "Current scan results":

            scan_results = st.session_state.get(
                "lcb_scan_results",
                pd.DataFrame()
            )

            bt_symbols = (
                scan_results["Symbol"].dropna().unique().tolist()
                if not scan_results.empty
                else []
            )

        else:

            bt_symbols = list(
                dict.fromkeys(
                    x.strip().upper().replace(".NS", "")
                    for x in bt_symbols_text.replace("\n", ",").split(",")
                    if x.strip()
                )
            )

        if not bt_symbols:

            st.warning(
                "No symbols available. Run the scanner first or enter symbols."
            )

        else:

            try:

                with st.spinner(
                    f"Downloading {period} history for "
                    f"{len(bt_symbols)} symbols and testing signals…"
                ):

                    bt_data = fetch_all_prices(
                        bt_symbols,
                        period,
                        int(batch_size)
                    )

                    trades, summary = backtest_events(
                        bt_data,
                        int(min_days),
                        int(max_days),
                        float(max_range),
                        float(near_pct),
                        float(breakout_vol),
                        bool(weekly_filter)
                    )

                st.session_state["lcb_bt_trades"] = trades
                st.session_state["lcb_bt_summary"] = summary

                if trades.empty:

                    st.warning(
                        "No historical signals were found "
                        "for these symbols and settings."
                    )

                else:

                    st.success(
                        f"Backtest generated {len(trades)} historical events."
                    )

            except Exception as exc:

                st.error(f"Backtest failed: {exc}")
                st.exception(exc)

    summary = st.session_state.get(
        "lcb_bt_summary",
        pd.DataFrame()
    )

    trades = st.session_state.get(
        "lcb_bt_trades",
        pd.DataFrame()
    )

    if not summary.empty:

        st.subheader("Performance summary")

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------------
        # DOWNLOAD BACKTEST SUMMARY
        # ----------------------------------------------------

        st.download_button(
            "⬇️ Download backtest summary CSV",
            data=summary.to_csv(index=False).encode("utf-8"),
            file_name=download_filename(
                "lon_con_br_summary.csv"
            ),
            mime="text/csv"
        )

        st.subheader("Historical trades")

        st.dataframe(
            trades,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------------
        # DOWNLOAD HISTORICAL TRADES
        # ----------------------------------------------------

        st.download_button(
            "⬇️ Download historical trades CSV",
            data=trades.to_csv(index=False).encode("utf-8"),
            file_name=download_filename(
                "lon_con_br_trades.csv"
            ),
            mime="text/csv"
        )


# ============================================================
# HELP TAB
# ============================================================

with help_tab:

    st.markdown(
        """
        ### Interpretation

        - **PRE-BREAKOUT** means the close is within the configured distance below resistance. It is a watchlist signal, not an entry instruction.
        - **CONFIRMED BREAKOUT** means the close is above prior-base resistance. The breakout-volume condition is also required for historical events; live results display the volume flag for review.
        - **Score** ranks base quality and confirmation features. It is not a probability of success.
        - **Weekly Trend OK** means weekly trend filter passed. Turn off the checkbox to see setups without that confirmation.

        ### Important limitations

        - NSE equity master supplies the symbol universe; Yahoo Finance supplies OHLCV history. Not every NSE security has a Yahoo ticker or complete history.
        - Full NSE scanning can take several minutes and may be throttled by data providers. Use smaller batches if requests fail.
        - Backtest is a simple event study, not a portfolio simulator: it does not model taxes, brokerage, slippage, liquidity, corporate actions beyond adjusted prices, or overlapping capital allocation.
        - Past performance does not predict future returns.
        """
    )
