from openai import OpenAI
import pandas as pd
import streamlit as st
from typing import Dict, Any, Optional

class GPTStockAnalysis:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize GPT analysis with OpenAI API key
        If no API key provided, will use environment variable OPENAI_API_KEY
        """
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # Try to get from environment or use a placeholder
            import os
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
            else:
                st.warning("⚠️ OpenAI API key not found. Please set OPENAI_API_KEY environment variable or provide API key.")
                self.client = None
    
    def analyze_stock_data(self, ticker: str, data: pd.DataFrame, 
                          current_price: float, price_change: float,
                          technical_indicators: Dict[str, Any]) -> str:
        """
        Generate comprehensive stock analysis using GPT
        """
        if not self.client:
            return "❌ OpenAI API key not configured. Please set your API key to enable AI analysis."
        
        try:
            # Prepare data summary
            latest_data = data.tail(5)
            price_summary = f"""
            Current Price: ${current_price:.2f}
            Price Change: {price_change:.2f}%
            Recent High: ${data['High'].max():.2f}
            Recent Low: ${data['Low'].min():.2f}
            Volume (avg): {data['Volume'].mean():,.0f}
            """
            
            # Technical indicators summary
            rsi = technical_indicators.get('rsi', [])
            macd = technical_indicators.get('macd', {})
            sma = technical_indicators.get('sma', [])
            
            indicators_summary = f"""
            RSI (14): {rsi[-1] if rsi else 'N/A'}
            MACD: {macd.get('MACD', [])[-1] if macd.get('MACD') else 'N/A'}
            Signal: {macd.get('Signal', [])[-1] if macd.get('Signal') else 'N/A'}
            SMA (20): {sma[-1] if sma else 'N/A'}
            """
            
            # Create prompt for GPT
            prompt = f"""
            As a professional stock market analyst, provide a comprehensive analysis for {ticker} stock.
            
            Current Market Data:
            {price_summary}
            
            Technical Indicators:
            {indicators_summary}
            
            Recent Price Action (last 5 days):
            {latest_data[['Open', 'High', 'Low', 'Close', 'Volume']].to_string()}
            
            Please provide:
            1. **Technical Analysis**: Current trend, support/resistance levels, key technical patterns
            2. **Momentum Analysis**: RSI interpretation, MACD signals, volume analysis
            3. **Risk Assessment**: Volatility, potential risks, market conditions
            4. **Trading Recommendation**: Buy/Sell/Hold with reasoning and target levels
            5. **Key Levels**: Important support and resistance levels to watch
            
            Keep the analysis professional, data-driven, and actionable. Format with clear sections and bullet points.
            """
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional stock market analyst with 20+ years of experience. Provide detailed, accurate, and actionable stock analysis."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"❌ Error generating AI analysis: {str(e)}"
    
    def generate_trading_signals_analysis(self, signals: Dict[str, str]) -> str:
        """
        Analyze trading signals and provide recommendations
        """
        if not self.client:
            return "❌ OpenAI API key not configured."
        
        try:
            prompt = f"""
            Analyze these trading signals for a stock:
            
            RSI Signal: {signals.get('rsi', 'N/A')}
            MACD Signal: {signals.get('macd', 'N/A')}
            
            Provide:
            1. Signal interpretation
            2. Confidence level (High/Medium/Low)
            3. Recommended action
            4. Risk factors to consider
            5. Time horizon for the signal
            
            Keep it concise and actionable.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a trading signal analyst. Provide clear, actionable interpretations of technical signals."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.2
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"❌ Error analyzing signals: {str(e)}"
    
    def get_market_sentiment(self, ticker: str, news_data: list = None) -> str:
        """
        Analyze market sentiment based on news and technical data
        """
        if not self.client:
            return "❌ OpenAI API key not configured."
        
        try:
            news_summary = ""
            if news_data:
                news_summary = f"Recent News: {', '.join([news.get('title', '') for news in news_data[:3]])}"
            
            prompt = f"""
            Analyze the market sentiment for {ticker} stock.
            
            {news_summary}
            
            Provide:
            1. Overall sentiment (Bullish/Bearish/Neutral)
            2. Key factors driving sentiment
            3. Market outlook
            4. Potential catalysts to watch
            
            Keep it concise and professional.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a market sentiment analyst. Provide objective sentiment analysis based on available data."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"❌ Error analyzing sentiment: {str(e)}"
