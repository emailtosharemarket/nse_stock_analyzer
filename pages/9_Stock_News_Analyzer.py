
# ============================================================
# NSE STOCK ANALYZER - STOCK NEWS INTELLIGENCE
# Developed by SUJOY ROY
# ============================================================

import streamlit as st
import pandas as pd
import requests
import feedparser
import re
import html
import urllib.parse

from datetime import datetime, timedelta, timezone


# ============================================================
# 1. PAGE HEADER
# ============================================================

st.markdown("""
<style>
.news-title {
    font-size: 34px;
    font-weight: 800;
    color: #2563eb;
}
.news-subtitle {
    color: #64748b;
    font-size: 15px;
}
.news-card {
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #dbeafe;
    margin-bottom: 12px;
    background: rgba(59,130,246,0.04);
}
.positive {
    color: #16a34a;
    font-weight: bold;
}
.negative {
    color: #dc2626;
    font-weight: bold;
}
.neutral {
    color: #d97706;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="news-title">📰 STOCK NEWS INTELLIGENCE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="news-subtitle">'
    'Internet News Collection • Sentiment Analysis • '
    'Corporate Developments • Investment Research'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# 2. SENTIMENT KEYWORDS
# ============================================================

POSITIVE_WORDS = [
    "profit growth",
    "profit rises",
    "profit jumps",
    "revenue growth",
    "strong results",
    "record profit",
    "record revenue",
    "order win",
    "major order",
    "new contract",
    "debt reduction",
    "debt free",
    "upgrade",
    "buy rating",
    "positive outlook",
    "dividend",
    "expansion",
    "capacity expansion",
    "strong demand",
    "growth",
    "surge",
    "rises",
    "jumps",
    "beats estimates",
    "outperform",
    "approval",
    "acquisition",
    "partnership"
]

NEGATIVE_WORDS = [
    "fraud",
    "scam",
    "investigation",
    "accounting irregularities",
    "default",
    "bankruptcy",
    "insolvency",
    "loss",
    "profit falls",
    "profit declines",
    "revenue declines",
    "debt crisis",
    "downgrade",
    "sell rating",
    "regulatory action",
    "penalty",
    "fine",
    "lawsuit",
    "resignation",
    "management exit",
    "plant shutdown",
    "production halt",
    "weak results",
    "negative outlook",
    "decline",
    "falls",
    "drops",
    "crash",
    "warning",
    "probe",
    "raids",
    "ban",
    "rejection"
]

SEVERE_RISK_WORDS = [
    "fraud",
    "scam",
    "bankruptcy",
    "insolvency",
    "default",
    "accounting irregularities"
]


# ============================================================
# 3. NEWS SENTIMENT ANALYSIS
# ============================================================

def analyse_sentiment(text):

    text = str(text).lower()

    positive_score = sum(
        1 for word in POSITIVE_WORDS
        if word in text
    )

    negative_score = sum(
        1 for word in NEGATIVE_WORDS
        if word in text
    )

    severe_risk = any(
        word in text
        for word in SEVERE_RISK_WORDS
    )

    if positive_score > negative_score:
        sentiment = "POSITIVE"

    elif negative_score > positive_score:
        sentiment = "NEGATIVE"

    else:
        sentiment = "NEUTRAL"

    return {
        "sentiment": sentiment,
        "positive_score": positive_score,
        "negative_score": negative_score,
        "severe_risk": severe_risk
    }


# ============================================================
# 4. CLEAN NEWS TEXT
# ============================================================

def clean_text(text):

    text = html.unescape(str(text))

    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# 5. FETCH GOOGLE NEWS RSS
# ============================================================

@st.cache_data(ttl=900, show_spinner=False)
def fetch_stock_news(stock_name, days):

    query = (
        f'"{stock_name}" '
        f'(stock OR shares OR NSE OR BSE OR company) '
        f'when:{days}d'
    )

    encoded_query = urllib.parse.quote(query)

    url = (
        "https://news.google.com/rss/search?"
        f"q={encoded_query}"
        "&hl=en-IN&gl=IN&ceid=IN:en"
    )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 "
            "(Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "Chrome/120.0 Safari/537.36"
        )
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=25
    )

    response.raise_for_status()

    feed = feedparser.parse(response.content)

    news_list = []

    cutoff = (
        datetime.now(timezone.utc)
        - timedelta(days=days)
    )

    for entry in feed.entries:

        title = clean_text(
            entry.get("title", "")
        )

        summary = clean_text(
            entry.get("summary", "")
        )

        link = entry.get("link", "")

        published = entry.get("published", "")

        published_date = pd.to_datetime(
            published,
            errors="coerce",
            utc=True
        )

        if pd.notna(published_date):

            if published_date.to_pydatetime() < cutoff:
                continue

        source = entry.get("source", {})

        if isinstance(source, dict):
            source_name = source.get(
                "title",
                "Google News"
            )
        else:
            source_name = "Google News"

        combined_text = (
            title + " " + summary
        )

        sentiment_data = analyse_sentiment(
            combined_text
        )

        news_list.append({

            "Date": (
                published_date.strftime(
                    "%d-%b-%Y %H:%M UTC"
                )
                if pd.notna(published_date)
                else "Date unavailable"
            ),

            "Title": title,

            "Summary": summary,

            "Source": source_name,

            "Link": link,

            "Sentiment": sentiment_data["sentiment"],

            "Positive Score": sentiment_data[
                "positive_score"
            ],

            "Negative Score": sentiment_data[
                "negative_score"
            ],

            "Severe Risk": sentiment_data[
                "severe_risk"
            ]
        })

    # Remove duplicate headlines

    unique_news = {}
    
    for item in news_list:

        key = re.sub(
            r"[^a-z0-9]",
            "",
            item["Title"].lower()
        )

        if key and key not in unique_news:
            unique_news[key] = item

    result = list(unique_news.values())

    result.sort(
        key=lambda x: (
            pd.to_datetime(
                x["Date"],
                format="%d-%b-%Y %H:%M UTC",
                errors="coerce",
                utc=True
            )
            if x["Date"] != "Date unavailable"
            else pd.Timestamp.min.tz_localize("UTC")
        ),
        reverse=True
    )

    return result


# ============================================================
# 6. FINAL NEWS RECOMMENDATION
# ============================================================

def generate_recommendation(news):

    total = len(news)

    if total == 0:

        return {
            "recommendation": "INSUFFICIENT DATA",
            "score": 50,
            "reason": "No news articles were collected."
        }

    positive = sum(
        x["Sentiment"] == "POSITIVE"
        for x in news
    )

    negative = sum(
        x["Sentiment"] == "NEGATIVE"
        for x in news
    )

    neutral = sum(
        x["Sentiment"] == "NEUTRAL"
        for x in news
    )

    severe_risk = any(
        x["Severe Risk"]
        for x in news
    )

    positive_ratio = positive / total
    negative_ratio = negative / total

    score = round(
        50 + (
            50 * (positive - negative) / total
        )
    )

    score = max(0, min(100, score))

    if severe_risk:

        recommendation = "AVOID"

        reason = (
            "Potentially serious negative news detected. "
            "Verify the underlying reports and company disclosures."
        )

    elif negative_ratio >= 0.40:

        recommendation = "AVOID"

        reason = (
            "High proportion of negative news. "
            "Further investigation is required."
        )

    elif (
        total >= 3
        and positive_ratio >= 0.65
        and negative_ratio <= 0.15
    ):

        recommendation = "BUY"

        reason = (
            "News sentiment is strongly positive. "
            "Check price trend, valuation and technical confirmation "
            "before considering an investment."
        )

    else:

        recommendation = "WATCH"

        reason = (
            "News sentiment is mixed or insufficiently strong. "
            "Wait for further confirmation."
        )

    return {
        "recommendation": recommendation,
        "score": score,
        "reason": reason,
        "positive": positive,
        "negative": negative,
        "neutral": neutral
    }


# ============================================================
# 7. NEWS SEARCH FORM
# ============================================================

st.subheader("🔎 Search Stock News")

with st.form("stock_news_form"):

    c1, c2 = st.columns([3, 1])

    with c1:

        stock_name = st.text_input(
            "Enter Stock Name / NSE Symbol",
            placeholder="RELIANCE, TCS, INFY, HDFCBANK"
        ).strip()

    with c2:

        days = st.selectbox(
            "News Period",
            [7, 15, 30],
            index=0,
            format_func=lambda x: f"Last {x} Days"
        )

    analyse_button = st.form_submit_button(
        "🔍 ANALYSE STOCK NEWS",
        use_container_width=True
    )


# ============================================================
# 8. EXECUTE ANALYSIS
# ============================================================

if analyse_button:

    if not stock_name:

        st.warning(
            "Please enter a stock name or NSE symbol."
        )

    else:

        try:

            with st.spinner(
                f"Collecting news for {stock_name}..."
            ):

                news = fetch_stock_news(
                    stock_name,
                    days
                )

            st.session_state["stock_news_results"] = news
            st.session_state["stock_news_name"] = stock_name
            st.session_state["stock_news_days"] = days

        except Exception as exc:

            st.error(
                f"Unable to collect news: {exc}"
            )


# ============================================================
# 9. DISPLAY ANALYSIS
# ============================================================

if "stock_news_results" in st.session_state:

    news = st.session_state["stock_news_results"]

    stock_name = st.session_state["stock_news_name"]

    st.divider()

    st.subheader(
        f"📊 News Analysis: {stock_name.upper()}"
    )

    if not news:

        st.warning(
            "No matching news articles found. "
            "Try the company name instead of its NSE symbol."
        )

    else:

        result = generate_recommendation(news)

        total = len(news)

        positive = result["positive"]
        negative = result["negative"]
        neutral = result["neutral"]

        # ----------------------------------------------------
        # SUMMARY METRICS
        # ----------------------------------------------------

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total News",
            total
        )

        c2.metric(
            "🟢 Positive",
            positive
        )

        c3.metric(
            "🔴 Negative",
            negative
        )

        c4.metric(
            "🟡 Neutral",
            neutral
        )

        st.divider()

        # ----------------------------------------------------
        # SENTIMENT CHART
        # ----------------------------------------------------

        st.subheader("📈 News Sentiment Distribution")

        sentiment_fig = {
            "Positive": positive,
            "Negative": negative,
            "Neutral": neutral
        }

        import plotly.graph_objects as go

        fig = go.Figure(
            data=[
                go.Pie(
                    labels=list(sentiment_fig.keys()),
                    values=list(sentiment_fig.values()),
                    hole=0.55,
                    marker=dict(
                        colors=[
                            "#16a34a",
                            "#dc2626",
                            "#eab308"
                        ]
                    ),
                    textinfo="label+percent"
                )
            ]
        )

        fig.update_layout(
            height=350,
            template="plotly_white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ----------------------------------------------------
        # NEWS SENTIMENT SCORE
        # ----------------------------------------------------

        st.subheader("🎯 Overall News Sentiment Score")

        st.progress(
            result["score"] / 100
        )

        st.metric(
            "Sentiment Score",
            f"{result['score']}/100"
        )

        # ----------------------------------------------------
        # FINAL RECOMMENDATION
        # ----------------------------------------------------

        st.divider()

        st.subheader("🤖 Stock News Recommendation")

        recommendation = result["recommendation"]

        if recommendation == "BUY":

            st.success(
                f"🟢 BUY CANDIDATE — {stock_name.upper()}"
            )

        elif recommendation == "AVOID":

            st.error(
                f"🔴 AVOID — {stock_name.upper()}"
            )

        else:

            st.warning(
                f"🟡 WATCH — {stock_name.upper()}"
            )

        st.info(result["reason"])

        st.caption(
            "This is a preliminary keyword-based news signal, "
            "not an AI-verified investment recommendation. "
            "News sentiment alone cannot establish whether a stock "
            "is suitable to buy."
        )

        # ----------------------------------------------------
        # INDIVIDUAL NEWS ARTICLES
        # ----------------------------------------------------

        st.divider()

        st.subheader("📰 Latest News Headlines")

        sentiment_filter = st.selectbox(
            "Filter News",
            [
                "ALL",
                "POSITIVE",
                "NEGATIVE",
                "NEUTRAL"
            ]
        )

        for item in news:

            if (
                sentiment_filter != "ALL"
                and item["Sentiment"] != sentiment_filter
            ):
                continue

            if item["Sentiment"] == "POSITIVE":
                sentiment_color = "#16a34a"
                sentiment_icon = "🟢"

            elif item["Sentiment"] == "NEGATIVE":
                sentiment_color = "#dc2626"
                sentiment_icon = "🔴"

            else:
                sentiment_color = "#d97706"
                sentiment_icon = "🟡"

            st.markdown(
                f"""
                <div class="news-card">

                <div style="font-size:12px;color:#64748b;">
                {item['Date']} | {item['Source']}
                </div>

                <h4>{html.escape(item['Title'])}</h4>

                <div style="color:{sentiment_color};
                            font-weight:bold;">
                {sentiment_icon} {item['Sentiment']}
                </div>

                <p>{html.escape(item['Summary'][:500])}</p>

                </div>
                """,
                unsafe_allow_html=True
            )

            if item["Link"]:

                st.markdown(
                    f"[🔗 Read Original News Article]({item['Link']})"
                )

        # ----------------------------------------------------
        # DOWNLOAD NEWS REPORT
        # ----------------------------------------------------

        st.divider()

        st.subheader("📥 Download News Report")

        report_df = pd.DataFrame(news)

        csv = report_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "⬇️ Download News Analysis CSV",
            data=csv,
            file_name=(
                f"{stock_name}_News_Analysis.csv"
            ),
            mime="text/csv",
            use_container_width=True
        )


# ============================================================
# 10. FOOTER
# ============================================================

st.divider()

st.caption(
    "NSE STOCK ANALYZER | STOCK NEWS INTELLIGENCE"
)

st.caption(
    "Developed by SUJOY ROY"
)
