import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

# 1. Page Configuration & Title
st.set_page_config(page_title="Market vs. News Explainer", page_icon="📈", layout="wide")

st.title("📈 Market vs. News Explainer & AI Insight Hub")
st.write("Explore live financial data, track historical trends, and analyze recent market drivers.")

# 2. Sidebar Controls for User Customization
st.sidebar.header("Dashboard Controls")
ticker_input = st.sidebar.text_input("Enter Ticker Symbol:", value="AAPL")
ticker_symbol = ticker_input.strip().upper()

time_period = st.sidebar.selectbox(
    "Select Time Period:",
    options=["1mo", "3mo", "6mo", "1y", "ytd"],
    format_func=lambda x: {"1mo": "1 Month", "3mo": "3 Months", "6mo": "6 Months", "1y": "1 Year", "ytd": "Year to Date"}[x]
)

if ticker_symbol:
    stock = yf.Ticker(ticker_symbol)
    
    # Try fetching company basic info
    try:
        info = stock.info
        company_name = info.get('longName', ticker_symbol)
        sector = info.get('sector', 'N/A')
        market_cap = info.get('marketCap', None)
        market_cap_str = f"${market_cap:,.0f}" if market_cap else "N/A"
    except Exception:
        company_name = ticker_symbol
        sector = "N/A"
        market_cap_str = "N/A"

    # Display Company Header Stats in Columns
    st.header(f"📊 {company_name} ({ticker_symbol})")
    col1, col2, col3 = st.columns(3)
    col1.metric("Sector", sector)
    col2.metric("Market Cap", market_cap_str)
    col3.metric("Selected View", time_period.upper())

    # 3. Get Price History
    history = stock.history(period=time_period)

    if not history.empty:
        # Calculate recent change
        start_price = history['Close'].iloc[0]
        end_price = history['Close'].iloc[-1]
        price_change = end_price - start_price
        pct_change = (price_change / start_price) * 100
        
        # Display price change metric
        st.metric(
            label="Period Price Movement", 
            value=f"${end_price:.2f}", 
            delta=f"{pct_change:.2f}%"
        )

        # Draw Price Chart
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=history.index, 
            y=history['Close'], 
            mode='lines', 
            name='Closing Price',
            line=dict(color='#00ffcc' if pct_change >= 0 else '#ff4d4d', width=2),
            fill='tozeroy'
        ))
        fig.update_layout(
            title=f"{ticker_symbol} Price Trend ({time_period})",
            xaxis_title="Date",
            yaxis_title="Price ($ USD)",
            template="plotly_dark",
            height=450
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error(f"Could not load price data for symbol '{ticker_symbol}'. Check if the ticker is correct.")

    # 4. News Headlines & Analysis Hub
    st.header("📰 Recent News & Sentiment Drivers")
    
    try:
        news_items = stock.news
        if news_items and len(news_items) > 0:
            # Create a container for news
            for item in news_items[:5]:
                content = item.get('content', item) if isinstance(item, dict) else {}
                title = content.get('title') or item.get('title') or "Headline unavailable"
                
                click_url = "#"
                if isinstance(content.get('clickThroughUrl'), dict):
                    click_url = content['clickThroughUrl'].get('url', '#')
                elif isinstance(content.get('canonicalUrl'), dict):
                    click_url = content['canonicalUrl'].get('url', '#')
                else:
                    click_url = item.get('link', '#')
                
                provider = content.get('provider', {})
                publisher = provider.get('displayName') if isinstance(provider, dict) else item.get('publisher', 'Financial Source')
                
                # Render clean markdown for each article
                with st.expander(f"📌 {publisher}: {title[:75]}..."):
                    st.markdown(f"**Full Headline:** {title}")
                    st.markdown(f"🔗 [Read Full Article on {publisher}]({click_url})")
        else:
            st.info("No recent headlines found for this stock symbol.")
    except Exception:
        st.info("Unable to load headlines at this moment.")

else:
    st.warning("Please enter a valid ticker symbol in the sidebar.")
    