import yfinance as yf
import pandas as pd
from newspaper import Article
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import warnings

# Suppress all warnings
warnings.filterwarnings("ignore")

class StockDataFetcher:
    def __init__(self, ticker):
        # Add .NS suffix for Indian stocks if not present
        if ticker.upper() in ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK'] and not ticker.endswith('.NS'):
            ticker = f"{ticker}.NS"
        self.ticker = ticker
        self.stock = yf.Ticker(ticker)

    def get_historical_data(self, period="1y"):
        try:
            print(f"Fetching data for {self.ticker}...")
            
            # Download data with explicit parameters
            data = yf.download(
                self.ticker, 
                period=period, 
                progress=False, 
                auto_adjust=True,
                prepost=False,
                threads=True
            )
            
            print(f"Raw data type: {type(data)}")
            print(f"Raw data shape: {data.shape if hasattr(data, 'shape') else 'No shape'}")
            
            # Handle different return types from yfinance
            if isinstance(data, tuple):
                data = data[0]
                print("Extracted first element from tuple")
            
            # Check if we got valid data
            if data is None:
                print(f"No data found for ticker {self.ticker}")
                return pd.DataFrame()
            
            # Convert to DataFrame if it's not already
            if not isinstance(data, pd.DataFrame):
                print(f"Converting to DataFrame from {type(data)}")
                data = pd.DataFrame(data)
            
            # Check if DataFrame is empty
            if data.empty:
                print(f"Empty DataFrame for ticker {self.ticker}")
                return pd.DataFrame()
            
            # Check if we have required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_cols if col not in data.columns]
            if missing_cols:
                print(f"Missing columns for {self.ticker}: {missing_cols}")
                return pd.DataFrame()
            
            # Fill any missing values
            data = data.ffill().bfill()
            
            # Final validation - check for null values in Close column
            try:
                null_count = data['Close'].isnull().sum()
                print(f"Null count in Close column: {null_count}")
                if null_count > 0:
                    print(f"Warning: Missing data points for {self.ticker}")
                    return pd.DataFrame()
            except Exception as e:
                print(f"Error during null check: {e}")
                pass
            
            print(f"Successfully fetched {len(data)} rows for {self.ticker}")
            return data
            
        except Exception as e:
            print(f"Error fetching data for {self.ticker}: {str(e)}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()

    def get_current_price(self):
        try:
            print(f"Fetching current price for {self.ticker}...")
            
            data = self.stock.history(period="1d", auto_adjust=True)
            
            if data is not None and not data.empty and data.shape[0] > 0:
                current_price = float(data['Close'].iloc[-1])
                price_change = float(((current_price - data['Open'].iloc[0]) / data['Open'].iloc[0]) * 100)
                print(f"Current price for {self.ticker}: ${current_price:.2f} ({price_change:.2f}%)")
                return current_price, price_change
            else:
                print(f"No current price data for {self.ticker}")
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
