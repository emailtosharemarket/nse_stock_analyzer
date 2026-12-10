"""Long Consolidation Breakout engine for NSE cash equities.

Signals are calculated using completed daily bars. A base window excludes the
signal day, so a breakout is measured against resistance known before that day.
Historical returns enter at the next session's Open to avoid same-close lookahead.
"""
from __future__ import annotations

import io
import time
from typing import Iterable

import numpy as np
import pandas as pd
import requests
import yfinance as yf

NSE_EQUITY_CSV = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
NSE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
    "Accept": "text/csv,*/*",
    "Referer": "https://www.nseindia.com/",
}
EXCLUDED_SERIES = {"BE", "BZ", "SM", "ST", "SZ", "IT", "IV"}


def get_nse_universe(include_etfs: bool = False) -> pd.DataFrame:
    """Download NSE's current equity master; retain EQ series by default."""
    session = requests.Session()
    session.headers.update(NSE_HEADERS)
    # NSE often expects a session cookie before serving archive files.
    try:
        session.get("https://www.nseindia.com/", timeout=20)
    except requests.RequestException:
        pass
    response = session.get(NSE_EQUITY_CSV, timeout=30)
    if response.status_code in (401, 403, 404):
        fallback_url = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
        response = session.get(fallback_url, timeout=30)
    response.raise_for_status()
    raw = pd.read_csv(io.StringIO(response.text))
    raw.columns = [str(c).strip().upper() for c in raw.columns]
    if "SYMBOL" not in raw.columns or "SERIES" not in raw.columns:
        raise ValueError(f"Unexpected NSE equity master columns: {raw.columns.tolist()}")
    raw["SYMBOL"] = raw["SYMBOL"].astype(str).str.strip().str.upper()
    raw["SERIES"] = raw["SERIES"].astype(str).str.strip().str.upper()
    if not include_etfs:
        raw = raw[raw["SERIES"].eq("EQ")]
    raw = raw[raw["SYMBOL"].ne("") & raw["SYMBOL"].ne("NAN")]
    return raw.drop_duplicates("SYMBOL").sort_values("SYMBOL").reset_index(drop=True)


def _clean_ohlcv(frame: pd.DataFrame) -> pd.DataFrame:
    if frame is None or frame.empty:
        return pd.DataFrame()
    df = frame.copy()
    if isinstance(df.columns, pd.MultiIndex):
        # A single-ticker download can still arrive with a MultiIndex.
        df.columns = df.columns.get_level_values(0)
    df.columns = [str(c).title() for c in df.columns]
    required = ["Open", "High", "Low", "Close", "Volume"]
    if not set(required).issubset(df.columns):
        return pd.DataFrame()
    df = df[required].apply(pd.to_numeric, errors="coerce").dropna(subset=["Open", "High", "Low", "Close"])
    idx = pd.to_datetime(df.index)
    try:
        idx = idx.tz_localize(None)
    except (TypeError, AttributeError):
        pass
    df.index = idx.normalize()
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df["Volume"] = df["Volume"].fillna(0)
    return df


def download_batch(symbols: Iterable[str], period: str = "2y") -> dict[str, pd.DataFrame]:
    """Download a batch of NSE tickers through Yahoo Finance."""
    symbols = list(dict.fromkeys(str(s).strip().upper() for s in symbols if str(s).strip()))
    if not symbols:
        return {}
    tickers = [f"{s}.NS" for s in symbols]
    data = yf.download(
        tickers=tickers,
        period=period,
        interval="1d",
        auto_adjust=True,
        group_by="ticker",
        threads=True,
        progress=False,
        actions=False,
    )
    result: dict[str, pd.DataFrame] = {}
    if data is None or data.empty:
        return result
    if isinstance(data.columns, pd.MultiIndex):
        level0 = set(data.columns.get_level_values(0))
        for symbol, ticker in zip(symbols, tickers):
            if ticker in level0:
                part = data[ticker].copy()
            elif symbol in level0:
                part = data[symbol].copy()
            else:
                continue
            clean = _clean_ohlcv(part)
            if len(clean) >= 150:
                result[symbol] = clean
    else:
        # yfinance returns flat columns when only one symbol is requested.
        clean = _clean_ohlcv(data)
        if len(clean) >= 150:
            result[symbols[0]] = clean
    return result


def _atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    prev = df["Close"].shift(1)
    tr = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - prev).abs(),
        (df["Low"] - prev).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / period, adjust=False, min_periods=period).mean()


def _weekly_filter(df: pd.DataFrame) -> pd.Series:
    weekly = df.resample("W-FRI").agg({
        "Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"
    }).dropna(subset=["Close"])
    ema10 = weekly["Close"].ewm(span=10, adjust=False, min_periods=10).mean()
    rising = ema10 > ema10.shift(2)
    ok = (weekly["Close"] > ema10) & rising
    # Map the last completed weekly value to daily dates. The weekly label is Friday;
    # values are only available on/after that label, avoiding use of future weeks.
    return ok.reindex(df.index.union(ok.index)).sort_index().ffill().reindex(df.index).fillna(False)


def _count_resistance_tests(highs: pd.Series, resistance: float, tolerance: float = 0.015) -> int:
    near = highs >= resistance * (1 - tolerance)
    # Count separated touches, not every adjacent candle in one touch cluster.
    positions = np.flatnonzero(near.to_numpy())
    if len(positions) == 0:
        return 0
    groups = 1 + int(np.sum(np.diff(positions) >= 5))
    return groups


def analyse_latest(
    df: pd.DataFrame,
    symbol: str,
    min_days: int = 90,
    max_days: int = 120,
    max_range_pct: float = 25.0,
    near_resistance_pct: float = 5.0,
    breakout_volume_multiple: float = 1.5,
    weekly_filter: bool = True,
) -> dict | None:
    """Return the latest candidate, or None. Base is prior to latest bar."""
    df = _clean_ohlcv(df)
    if len(df) < max_days + 30:
        return None
    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"]
    atr_pct = (_atr(df) / close) * 100
    wk_ok = _weekly_filter(df) if weekly_filter else pd.Series(True, index=df.index)

    # Search the configured base lengths, preferring the longest valid base.
    candidates = []
    for window in range(max_days, min_days - 1, -1):
        base = df.iloc[-window-1:-1]  # exclude signal candle
        if len(base) != window:
            continue
        support = float(base["Low"].min())
        resistance = float(base["High"].max())
        if support <= 0 or resistance <= support:
            continue
        range_pct = (resistance / support - 1) * 100
        if range_pct > max_range_pct:
            continue
        tests = _count_resistance_tests(base["High"], resistance)
        if tests < 2:
            continue
        current = float(close.iloc[-1])
        distance_pct = (resistance - current) / resistance * 100
        vol20 = float(volume.iloc[-21:-1].mean()) if len(volume) >= 21 else np.nan
        vol60 = float(volume.iloc[-81:-21].mean()) if len(volume) >= 81 else np.nan
        current_vol = float(volume.iloc[-1])
        vol_ratio = current_vol / vol20 if vol20 and vol20 > 0 else np.nan
        if current > resistance * 1.003 and pd.notna(vol_ratio) and vol_ratio >= breakout_volume_multiple:
            status = "CONFIRMED BREAKOUT"
        elif current > resistance * 1.003:
            status = "BREAKOUT - LOW VOLUME"
        elif 0 <= distance_pct <= near_resistance_pct:
            status = "PRE-BREAKOUT"
        else:
            continue
        contraction_ratio = vol20 / vol60 if vol60 and vol60 > 0 else np.nan
        atr_now = float(atr_pct.iloc[-1]) if pd.notna(atr_pct.iloc[-1]) else np.nan
        atr_20ago = float(atr_pct.iloc[-21]) if len(atr_pct) >= 21 and pd.notna(atr_pct.iloc[-21]) else np.nan
        atr_contract = (1 - atr_now / atr_20ago) * 100 if atr_20ago and atr_20ago > 0 else np.nan
        weekly_ok = bool(wk_ok.iloc[-1])

        # Transparent 100-point ranking score.
        score = 0
        score += 15 if range_pct <= 15 else (10 if range_pct <= 20 else 5)
        score += 10 if tests >= 4 else (7 if tests == 3 else 4)
        score += 10 if pd.notna(contraction_ratio) and contraction_ratio <= 0.75 else (5 if pd.notna(contraction_ratio) and contraction_ratio <= 0.9 else 0)
        score += 10 if pd.notna(atr_contract) and atr_contract >= 10 else (5 if pd.notna(atr_contract) and atr_contract > 0 else 0)
        score += 15 if status == "CONFIRMED BREAKOUT" and pd.notna(vol_ratio) and vol_ratio >= breakout_volume_multiple else (10 if status == "PRE-BREAKOUT" and distance_pct <= 2 else 5)
        score += 10 if weekly_ok else 0
        score += 10 if 0 <= distance_pct <= near_resistance_pct else (10 if status == "CONFIRMED BREAKOUT" else 0)
        score += 10 if float(close.iloc[-1]) > float(close.rolling(50).mean().iloc[-1]) else 0
        score += 10 if pd.notna(vol_ratio) and vol_ratio >= breakout_volume_multiple else 0
        candidates.append({
            "Symbol": symbol,
            "Signal Date": df.index[-1].strftime("%Y-%m-%d"),
            "Status": status,
            "Score": int(min(score, 100)),
            "Close": round(current, 2),
            "Base Days": window,
            "Base Range %": round(range_pct, 2),
            "Support": round(support, 2),
            "Resistance": round(resistance, 2),
            "Distance to Resistance %": round(distance_pct, 2),
            "Resistance Tests": tests,
            "Volume Ratio": round(vol_ratio, 2) if pd.notna(vol_ratio) else np.nan,
            "Volume Contraction (20/60)": round(contraction_ratio, 2) if pd.notna(contraction_ratio) else np.nan,
            "ATR %": round(atr_now, 2) if pd.notna(atr_now) else np.nan,
            "ATR Contraction %": round(atr_contract, 2) if pd.notna(atr_contract) else np.nan,
            "Weekly Trend OK": weekly_ok,
            "Breakout Volume OK": bool(pd.notna(vol_ratio) and vol_ratio >= breakout_volume_multiple),
        })
    if not candidates:
        return None
    # Prefer the candidate with best score, then longest base.
    return sorted(candidates, key=lambda x: (x["Score"], x["Base Days"]), reverse=True)[0]


def detect_historical_signals(
    df: pd.DataFrame,
    symbol: str,
    min_days: int = 90,
    max_days: int = 120,
    max_range_pct: float = 25.0,
    near_resistance_pct: float = 5.0,
    breakout_volume_multiple: float = 1.5,
    weekly_filter: bool = True,
) -> pd.DataFrame:
    """Generate pre-breakout and breakout events across historical daily bars."""
    df = _clean_ohlcv(df)
    if len(df) < max_days + 35:
        return pd.DataFrame()
    atr_pct = (_atr(df) / df["Close"]) * 100
    wk_ok = _weekly_filter(df) if weekly_filter else pd.Series(True, index=df.index)
    events = []
    last_event_position = {}
    # Each signal is evaluated using data available at that close only.
    # Suppress repeated same-type alerts for one base for max_days sessions.
    for i in range(max_days + 30, len(df) - 1):
        row = None
        for window in range(max_days, min_days - 1, -1):
            base = df.iloc[i-window:i]
            if len(base) != window:
                continue
            support = float(base["Low"].min())
            resistance = float(base["High"].max())
            if support <= 0 or resistance <= support:
                continue
            range_pct = (resistance / support - 1) * 100
            if range_pct > max_range_pct or _count_resistance_tests(base["High"], resistance) < 2:
                continue
            close_now = float(df["Close"].iloc[i])
            distance = (resistance - close_now) / resistance * 100
            if close_now > resistance * 1.003:
                status = "CONFIRMED BREAKOUT"
            elif 0 <= distance <= near_resistance_pct:
                status = "PRE-BREAKOUT"
            else:
                continue
            vol20 = float(df["Volume"].iloc[i-20:i].mean())
            vol_ratio = float(df["Volume"].iloc[i] / vol20) if vol20 > 0 else np.nan
            if status == "CONFIRMED BREAKOUT" and (pd.isna(vol_ratio) or vol_ratio < breakout_volume_multiple):
                continue
            if weekly_filter and not bool(wk_ok.iloc[i]):
                continue
            if status in last_event_position and i - last_event_position[status] < max_days:
                continue
            events.append({
                "Symbol": symbol,
                "Signal Date": df.index[i],
                "Status": status,
                "Base Days": window,
                "Base Range %": range_pct,
                "Resistance": resistance,
                "Signal Close": close_now,
                "Entry Date": df.index[i+1],
                "Entry Price": float(df["Open"].iloc[i+1]),
                "Volume Ratio": vol_ratio,
            })
            last_event_position[status] = i
            break
    return pd.DataFrame(events)


def backtest_events(
    price_data: dict[str, pd.DataFrame],
    min_days: int = 90,
    max_days: int = 120,
    max_range_pct: float = 25.0,
    near_resistance_pct: float = 5.0,
    breakout_volume_multiple: float = 1.5,
    weekly_filter: bool = True,
    horizons: tuple[int, ...] = (5, 10, 20, 30),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Event study; entry at next day's open, exit at close N sessions later."""
    all_events = []
    for symbol, frame in price_data.items():
        events = detect_historical_signals(
            frame, symbol, min_days, max_days, max_range_pct,
            near_resistance_pct, breakout_volume_multiple, weekly_filter
        )
        if events.empty:
            continue
        clean = _clean_ohlcv(frame)
        for _, event in events.iterrows():
            entry_date = event["Entry Date"]
            try:
                entry_pos = clean.index.get_loc(entry_date)
            except KeyError:
                continue
            entry_price = float(clean["Open"].iloc[entry_pos])
            if entry_price <= 0:
                continue
            record = event.to_dict()
            record["Entry Price"] = entry_price
            for h in horizons:
                exit_pos = entry_pos + h - 1
                if exit_pos < len(clean):
                    exit_price = float(clean["Close"].iloc[exit_pos])
                    record[f"Return {h}D %"] = (exit_price / entry_price - 1) * 100
                else:
                    record[f"Return {h}D %"] = np.nan
            all_events.append(record)
    trades = pd.DataFrame(all_events)
    if trades.empty:
        return trades, pd.DataFrame()
    summary_rows = []
    for status, group in trades.groupby("Status"):
        for h in horizons:
            col = f"Return {h}D %"
            values = pd.to_numeric(group[col], errors="coerce").dropna()
            if values.empty:
                continue
            summary_rows.append({
                "Setup": status,
                "Horizon": f"{h} trading days",
                "Trades": int(len(values)),
                "Win Rate %": round(float((values > 0).mean() * 100), 2),
                "Average Return %": round(float(values.mean()), 2),
                "Median Return %": round(float(values.median()), 2),
                "Best %": round(float(values.max()), 2),
                "Worst %": round(float(values.min()), 2),
            })
    return trades, pd.DataFrame(summary_rows)
