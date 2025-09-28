import yfinance as yf
import pandas as pd
from newspaper import Article
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

class StockDataFetcher:
    def __init__(self, ticker):
        # Add .NS suffix for Indian stocks if not present
        if ticker.upper() in ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK'] and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
        self.ticker = ticker
        self.stock = yf.Ticker(ticker)

    def get_historical_data(self, period="1y"):
        try:
            # Suppress yfinance warnings
            import warnings
            warnings.filterwarnings("ignore", category=FutureWarning)
            
            # Download data
            data = yf.download(self.ticker, period=period, progress=False, auto_adjust=True)
            
            # Handle different return types from yfinance
            if isinstance(data, tuple):
                data = data[0]  # Take the first element if it's a tuple
            
            # Check if we got valid data
            if data is None:
                print(f"No data found for ticker {self.ticker}")
                return pd.DataFrame()
            
            # Convert to DataFrame if it's not already
            if not isinstance(data, pd.DataFrame):
                print(f"Invalid data type for ticker {self.ticker}")
                return pd.DataFrame()
            
            # Check if DataFrame is empty
            if data.empty:
                print(f"Empty data for ticker {self.ticker}")
                return pd.DataFrame()
            
            # Check if we have required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in data.columns for col in required_cols):
                print(f"Missing required columns for ticker {self.ticker}")
                return pd.DataFrame()
            
            # Fill any missing values
            data = data.ffill().bfill()
            
            # Final validation
            if data['Close'].isnull().any():
                print(f"Warning: Missing data points for {self.ticker}")
                return pd.DataFrame()
                
            return data
            
        except Exception as e:
            print(f"Error fetching data for {self.ticker}: {str(e)}")
            return pd.DataFrame()

    def get_current_price(self):
        try:
            # Suppress yfinance warnings
            import warnings
            warnings.filterwarnings("ignore", category=FutureWarning)
            
            data = self.stock.history(period="1d", auto_adjust=True)
            
            if data is not None and not data.empty and data.shape[0] > 0:
                current_price = float(data['Close'].iloc[-1])
                price_change = float(((current_price - data['Open'].iloc[0]) / data['Open'].iloc[0]) * 100)
                return current_price, price_change
            return None, None
        except Exception as e:
            print(f"Error fetching current price for {self.ticker}: {str(e)}")
            return None, None

class NewsDataFetcher:
    def __init__(self, api_key="YOUR_NEWS_API_KEY"):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"

    def get_stock_news(self, company_name, days=7):
        params = {
            'q': company_name,
            'from': (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d'),
            'sortBy': 'publishedAt',
            'apiKey': self.api_key,
            'language': 'en'
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            if response.status_code == 200:
                return response.json()['articles'][:5]
            return []
        except Exception as e:
            print(f"Error fetching news: {e}")
            return []