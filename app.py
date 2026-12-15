
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf

st.set_page_config(
    page_title="NOVA AI Trading",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 NOVA AI")
st.subheader("Intelligent Trading Analysis System")

st.success("NOVA AI Quantitative Engine initialized")

st.divider()

MARKETS = {
    "Gold (XAUUSD)": "GC=F",
    "Bitcoin (BTC)": "BTC-USD",
    "Ethereum (ETH)": "ETH-USD"
}

TIMEFRAMES = {
    "5 Minutes": ("5m", "5d"),
    "15 Minutes": ("15m", "5d"),
    "1 Hour": ("1h", "30d"),
    "4 Hours": ("1h", "60d")
}

col1, col2 = st.columns(2)

with col1:
    market = st.selectbox(
        "Select Market",
        list(MARKETS.keys())
    )

with col2:
    timeframe = st.selectbox(
        "Timeframe",
        list(TIMEFRAMES.keys())
    )

def calculate_indicators(df):
    df = df.copy()

    df["EMA20"] = df["Close"].ewm(
        span=20, adjust=False
    ).mean()

    df["EMA50"] = df["Close"].ewm(
        span=50, adjust=False
    ).mean()

    delta = df["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14, min_periods=14, adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14, min_periods=14, adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df["RSI"] = 100 - (100 / (1 + rs))

    ema12 = df["Close"].ewm(
        span=12, adjust=False
    ).mean()

    ema26 = df["Close"].ewm(
        span=26, adjust=False
    ).mean()

    df["MACD"] = ema12 - ema26

    df["Signal"] = df["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    previous_close = df["Close"].shift(1)

    true_range = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - previous_close).abs(),
        (df["Low"] - previous_close).abs()
    ], axis=1).max(axis=1)

    df["ATR"] = true_range.ewm(
        alpha=1/14, min_periods=14, adjust=False
    ).mean()

    return df


def quantitative_analysis(df):
    latest = df.iloc[-1]

    score = 0

    if latest["EMA20"] > latest["EMA50"]:
        score += 1
    elif latest["EMA20"] < latest["EMA50"]:
        score -= 1

    if latest["RSI"] > 50:
        score += 1
    elif latest["RSI"] < 50:
        score -= 1

    if latest["MACD"] > latest["Signal"]:
        score += 1
    elif latest["MACD"] < latest["Signal"]:
        score -= 1

    if score >= 3:
        decision = "BULLISH BIAS"
    elif score <= -3:
        decision = "BEARISH BIAS"
    else:
        decision = "WAIT"

    return decision, score


st.divider()
st.subheader("Market Analysis")

if st.button("🔍 Analyze Market", use_container_width=True):

    interval, period = TIMEFRAMES[timeframe]

    with st.spinner("NOVA AI analyzing market data..."):

        try:
            ticker = MARKETS[market]

            data = yf.download(
                ticker,
                period=period,
                interval=interval,
                progress=False,
                auto_adjust=True
            )

            if data.empty or len(data) < 60:
                st.error(
                    "Insufficient market data. "
                    "No analysis generated."
                )

            else:
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(0)

                data = data[
                    ["Open", "High", "Low", "Close", "Volume"]
                ].dropna()

                analyzed = calculate_indicators(data)

                latest = analyzed.iloc[-1]

                decision, score = quantitative_analysis(
                    analyzed.dropna(subset=[
                        "EMA20", "EMA50", "RSI",
                        "MACD", "Signal", "ATR"
                    ])
                )

                st.success("Market data retrieved")

                a, b, c = st.columns(3)

                a.metric(
                    "Latest Price",
                    f"{latest['Close']:.4f}"
                )

                b.metric(
                    "RSI (14)",
                    f"{latest['RSI']:.2f}"
                )

                c.metric(
                    "ATR (14)",
                    f"{latest['ATR']:.4f}"
                )

                st.subheader("Quantitative Analysis")

                st.metric(
                    "Market Bias",
                    decision,
                    f"Score: {score}/3"
                )

                if decision == "WAIT":
                    st.warning(
                        "No strong directional agreement. WAIT."
                    )
                else:
                    st.info(
                        "Directional bias detected. "
                        "This is research output, not a trade instruction."
                    )

                st.subheader("Technical Indicators")

                st.dataframe(
                    analyzed[
                        ["Close", "EMA20", "EMA50",
                         "RSI", "MACD", "Signal", "ATR"]
                    ].tail(10),
                    use_container_width=True
                )

                st.subheader("Price Chart")

                st.line_chart(
                    analyzed[["Close", "EMA20", "EMA50"]]
                )

                st.caption(
                    "Data source: Yahoo Finance | "
                    "Market data may be delayed or incomplete."
                )

        except Exception as e:
            st.error(
                f"Market analysis unavailable: {e}"
            )

st.divider()

st.subheader("NOVA AI Engine Modules")

st.write("✅ Quantitative Analysis")
st.write("✅ EMA, RSI, MACD and ATR")
st.write("🔄 Multi-Timeframe Scanner")
st.write("🔄 Market Structure Detection")
st.write("🔄 Historical Backtesting")
st.write("🔄 Probability Calibration")
st.write("🔄 Simulated Paper Trading")

st.caption(
    "NOVA AI | Research & Paper Trading Platform"
)
