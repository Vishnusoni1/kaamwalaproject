from data_fetcher_fixed import StockDataFetcher
from analysis import TechnicalAnalysis
from gpt_analysis import GPTStockAnalysis
from exness_data import ExnessDataFetcher
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

def main():
    st.set_page_config(page_title="Stock Analysis System", layout="wide")
    st.title("Stock Market Analysis System")

    # Sidebar for inputs
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # OpenAI API Key input
        api_key = st.text_input("OpenAI API Key (optional)", type="password", 
                               help="Enter your OpenAI API key for AI-powered analysis")
        
        st.header("📊 Market Analysis")
        
        # Analysis type selection
        analysis_type = st.selectbox("Select Analysis Type", 
                                   ["Stock Analysis", "Forex Analysis", "Metals Analysis", "Crypto Analysis"])
        
        if analysis_type == "Stock Analysis":
            ticker = st.text_input("Enter Stock Symbol (e.g., RELIANCE, AAPL)").upper()
            period = st.selectbox("Select Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"])
            
            # AI Analysis toggle
            enable_ai = st.checkbox("🤖 Enable AI Analysis", value=True, 
                                   help="Use GPT for comprehensive stock analysis")
            
            if st.button("🚀 Analyze Stock", type="primary"):
                if ticker:
                    analyze_stock(ticker, period, api_key, enable_ai)
                else:
                    st.error("Please enter a stock symbol")
        
        else:
            # For forex, metals, crypto
            if st.button(f"🚀 Analyze {analysis_type}", type="primary"):
                analyze_market_data(analysis_type, api_key)

def analyze_stock(ticker, period, api_key=None, enable_ai=True):
    # Initialize data fetcher
    fetcher = StockDataFetcher(ticker)
    data = fetcher.get_historical_data(period=period)
    
    if len(data) == 0:
        st.error("No data available for the selected stock")
        return

    # Get current price info
    current_price, price_change = fetcher.get_current_price()
    
    if current_price is None:
        st.error("Could not fetch current price data")
        return
    
    # Display current price metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Current Price", f"${current_price:.2f}", f"{price_change:.2f}%")
    with col2:
        st.metric("52W High", f"${float(data['High'].max()):.2f}")
    with col3:
        st.metric("52W Low", f"${float(data['Low'].min()):.2f}")
    
    # Technical Analysis
    ta = TechnicalAnalysis(data)
    
    # Create plots
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, 
                       vertical_spacing=0.05,
                       row_heights=[0.6, 0.2, 0.2])

    # Candlestick chart
    fig.add_trace(go.Candlestick(x=data.index,
                                open=data['Open'],
                                high=data['High'],
                                low=data['Low'],
                                close=data['Close'],
                                name='OHLC'), row=1, col=1)

    # Add SMA
    sma20 = ta.calculate_sma(20)
    if sma20 is not None:
        fig.add_trace(go.Scatter(x=data.index, y=sma20,
                                name='SMA 20',
                                line=dict(color='orange')), row=1, col=1)

    # RSI
    rsi = ta.calculate_rsi()
    if rsi is not None:
        fig.add_trace(go.Scatter(x=data.index, y=rsi,
                                name='RSI',
                                line=dict(color='blue')), row=2, col=1)
        
        # Add RSI levels
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

    # MACD
    macd_data = ta.calculate_macd()
    if macd_data is not None:
        fig.add_trace(go.Scatter(x=data.index, y=macd_data['MACD'],
                                name='MACD',
                                line=dict(color='blue')), row=3, col=1)
        fig.add_trace(go.Scatter(x=data.index, y=macd_data['Signal'],
                                name='Signal',
                                line=dict(color='orange')), row=3, col=1)

    # Update layout
    fig.update_layout(
        title=f'{ticker} Technical Analysis',
        yaxis_title="Price",
        yaxis2_title="RSI",
        yaxis3_title="MACD",
        xaxis_rangeslider_visible=False,
        height=800
    )

    st.plotly_chart(fig, use_container_width=True)

    # Generate and display signals
    signals = ta.generate_signals()
    
    # Create tabs for different analysis views
    tab1, tab2, tab3 = st.tabs(["📊 Technical Signals", "🤖 AI Analysis", "📈 Market Overview"])
    
    with tab1:
        st.subheader("Trading Signals")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("RSI Signal", signals['RSI_Signal'].iloc[-1])
        with col2:
            st.metric("MACD Signal", signals['MACD_Signal'].iloc[-1])
        
        # Display signal details
        st.subheader("Signal Details")
        st.dataframe(signals.tail(10))
    
    with tab2:
        if enable_ai:
            if api_key:
                # Initialize GPT analysis
                gpt_analyzer = GPTStockAnalysis(api_key)
                
                # Prepare technical indicators data
                technical_indicators = {
                    'rsi': rsi.tolist() if rsi is not None else [],
                    'macd': macd_data.to_dict() if macd_data is not None else {},
                    'sma': sma20.tolist() if sma20 is not None else []
                }
                
                # Generate comprehensive analysis
                with st.spinner("🤖 Generating AI analysis..."):
                    ai_analysis = gpt_analyzer.analyze_stock_data(
                        ticker, data, current_price, price_change, technical_indicators
                    )
                
                st.markdown("### 🧠 AI-Powered Stock Analysis")
                st.markdown(ai_analysis)
                
                # Generate signal analysis
                with st.spinner("🔍 Analyzing trading signals..."):
                    signal_analysis = gpt_analyzer.generate_trading_signals_analysis({
                        'rsi': signals['RSI_Signal'].iloc[-1],
                        'macd': signals['MACD_Signal'].iloc[-1]
                    })
                
                st.markdown("### 📋 Signal Interpretation")
                st.markdown(signal_analysis)
                
            else:
                st.warning("⚠️ Please enter your OpenAI API key in the sidebar to enable AI analysis.")
                st.info("💡 You can get an API key from [OpenAI](https://platform.openai.com/api-keys)")
        else:
            st.info("🤖 AI Analysis is disabled. Enable it in the sidebar to get AI-powered insights.")
    
    with tab3:
        st.subheader("Market Overview")
        
        # Price statistics
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Average Volume", f"{float(data['Volume'].mean()):,.0f}")
            st.metric("Price Volatility", f"{float(data['Close'].std()):.2f}")
        with col2:
            st.metric("Total Return", f"{((float(data['Close'].iloc[-1]) - float(data['Close'].iloc[0])) / float(data['Close'].iloc[0]) * 100):.2f}%")
            st.metric("Max Drawdown", f"{((float(data['Close'].max()) - float(data['Close'].min())) / float(data['Close'].max()) * 100):.2f}%")
        
        # Recent price data
        st.subheader("Recent Price Data")
        st.dataframe(data.tail(10)[['Open', 'High', 'Low', 'Close', 'Volume']])

def analyze_market_data(analysis_type, api_key=None):
    """Analyze forex, metals, or crypto data using Exness"""
    st.header(f"🌍 {analysis_type}")
    
    # Initialize Exness data fetcher
    exness_fetcher = ExnessDataFetcher()
    
    with st.spinner(f"Fetching {analysis_type.lower()} data from Exness..."):
        if analysis_type == "Forex Analysis":
            data = exness_fetcher.get_forex_rates()
            title = "💱 Forex Rates"
        elif analysis_type == "Metals Analysis":
            data = exness_fetcher.get_metals_rates()
            title = "🥇 Precious Metals"
        elif analysis_type == "Crypto Analysis":
            data = exness_fetcher.get_crypto_rates()
            title = "₿ Cryptocurrency"
        else:
            st.error("Invalid analysis type")
            return
    
    if data.empty:
        st.error(f"No {analysis_type.lower()} data available")
        return
    
    # Display current rates
    st.subheader(title)
    
    # Create columns for better layout
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Symbols", len(data))
        st.metric("Average Spread", f"{data['Spread'].mean():.5f}")
    
    with col2:
        st.metric("Latest Update", data['Timestamp'].iloc[0].strftime("%H:%M:%S"))
        st.metric("Data Points", len(data))
    
    # Display rates table
    st.subheader("Current Rates")
    st.dataframe(data, use_container_width=True)
    
    # Create a simple chart
    if len(data) > 0:
        fig = go.Figure()
        
        # Add bid and ask bars
        fig.add_trace(go.Bar(
            name='Bid',
            x=data['Symbol'],
            y=data['Bid'],
            marker_color='green'
        ))
        
        fig.add_trace(go.Bar(
            name='Ask',
            x=data['Symbol'],
            y=data['Ask'],
            marker_color='red'
        ))
        
        fig.update_layout(
            title=f"{title} - Bid/Ask Prices",
            xaxis_title="Symbol",
            yaxis_title="Price",
            barmode='group'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # AI Analysis if API key provided
    if api_key and len(data) > 0:
        st.subheader("🤖 AI Market Analysis")
        
        try:
            from gpt_analysis import GPTStockAnalysis
            gpt_analyzer = GPTStockAnalysis(api_key)
            
            # Create a summary for AI analysis
            market_summary = f"""
            {analysis_type} Market Data:
            Total symbols: {len(data)}
            Average spread: {data['Spread'].mean():.5f}
            Price range: {data['Bid'].min():.5f} - {data['Ask'].max():.5f}
            Top symbols: {', '.join(data['Symbol'].head(5).tolist())}
            """
            
            # Generate AI analysis
            with st.spinner("Generating AI market analysis..."):
                # Create a simple prompt for market analysis
                prompt = f"Analyze this {analysis_type.lower()} market data and provide insights on trends, opportunities, and risks."
                
                response = gpt_analyzer.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": f"You are a professional {analysis_type.lower()} market analyst."},
                        {"role": "user", "content": f"{market_summary}\n\n{prompt}"}
                    ],
                    max_tokens=500,
                    temperature=0.3
                )
                
                ai_analysis = response.choices[0].message.content
                st.markdown(ai_analysis)
                
        except Exception as e:
            st.error(f"Error generating AI analysis: {str(e)}")

if __name__ == "__main__":
    main()