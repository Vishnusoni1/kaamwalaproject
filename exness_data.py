import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
from datetime import datetime, timedelta
import time

class ExnessDataFetcher:
    def __init__(self):
        self.base_url = "https://www.exness.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_forex_rates(self):
        """Get current forex rates from Exness"""
        try:
            # Exness API endpoint for rates
            url = "https://www.exness.com/api/v1/public/rates"
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self._parse_forex_data(data)
            else:
                print(f"Failed to fetch forex data: {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error fetching forex data: {e}")
            return pd.DataFrame()
    
    def _parse_forex_data(self, data):
        """Parse forex data from Exness API"""
        try:
            rates = []
            if 'data' in data:
                for symbol, rate_data in data['data'].items():
                    if isinstance(rate_data, dict) and 'bid' in rate_data and 'ask' in rate_data:
                        rates.append({
                            'Symbol': symbol,
                            'Bid': float(rate_data['bid']),
                            'Ask': float(rate_data['ask']),
                            'Spread': float(rate_data['ask']) - float(rate_data['bid']),
                            'Timestamp': datetime.now()
                        })
            
            return pd.DataFrame(rates)
            
        except Exception as e:
            print(f"Error parsing forex data: {e}")
            return pd.DataFrame()
    
    def get_metals_rates(self):
        """Get precious metals rates from Exness"""
        try:
            # Common metals symbols
            metals_symbols = ['XAUUSD', 'XAGUSD', 'XPTUSD', 'XPDUSD']
            rates = []
            
            for symbol in metals_symbols:
                try:
                    # Try to get individual metal rate
                    url = f"https://www.exness.com/api/v1/public/rates/{symbol}"
                    response = self.session.get(url, timeout=5)
                    
                    if response.status_code == 200:
                        data = response.json()
                        if 'data' in data and symbol in data['data']:
                            rate_data = data['data'][symbol]
                            rates.append({
                                'Symbol': symbol,
                                'Bid': float(rate_data['bid']),
                                'Ask': float(rate_data['ask']),
                                'Spread': float(rate_data['ask']) - float(rate_data['bid']),
                                'Timestamp': datetime.now()
                            })
                    
                    time.sleep(0.1)  # Small delay to avoid rate limiting
                    
                except Exception as e:
                    print(f"Error fetching {symbol}: {e}")
                    continue
            
            return pd.DataFrame(rates)
            
        except Exception as e:
            print(f"Error fetching metals data: {e}")
            return pd.DataFrame()
    
    def get_crypto_rates(self):
        """Get cryptocurrency rates from Exness"""
        try:
            # Common crypto symbols
            crypto_symbols = ['BTCUSD', 'ETHUSD', 'LTCUSD', 'XRPUSD']
            rates = []
            
            for symbol in crypto_symbols:
                try:
                    url = f"https://www.exness.com/api/v1/public/rates/{symbol}"
                    response = self.session.get(url, timeout=5)
                    
                    if response.status_code == 200:
                        data = response.json()
                        if 'data' in data and symbol in data['data']:
                            rate_data = data['data'][symbol]
                            rates.append({
                                'Symbol': symbol,
                                'Bid': float(rate_data['bid']),
                                'Ask': float(rate_data['ask']),
                                'Spread': float(rate_data['ask']) - float(rate_data['bid']),
                                'Timestamp': datetime.now()
                            })
                    
                    time.sleep(0.1)
                    
                except Exception as e:
                    print(f"Error fetching {symbol}: {e}")
                    continue
            
            return pd.DataFrame(rates)
            
        except Exception as e:
            print(f"Error fetching crypto data: {e}")
            return pd.DataFrame()
    
    def get_market_analysis(self, symbol):
        """Get market analysis for a specific symbol"""
        try:
            # This would typically require a more sophisticated approach
            # For now, we'll return basic market info
            analysis = {
                'symbol': symbol,
                'timestamp': datetime.now(),
                'analysis': f"Market analysis for {symbol} - Data from Exness",
                'trend': 'Neutral',
                'support': 'N/A',
                'resistance': 'N/A'
            }
            
            return analysis
            
        except Exception as e:
            print(f"Error getting market analysis: {e}")
            return None
    
    def get_all_rates(self):
        """Get all available rates (forex, metals, crypto)"""
        try:
            all_data = {}
            
            # Get forex rates
            forex_data = self.get_forex_rates()
            if not forex_data.empty:
                all_data['forex'] = forex_data
            
            # Get metals rates
            metals_data = self.get_metals_rates()
            if not metals_data.empty:
                all_data['metals'] = metals_data
            
            # Get crypto rates
            crypto_data = self.get_crypto_rates()
            if not crypto_data.empty:
                all_data['crypto'] = crypto_data
            
            return all_data
            
        except Exception as e:
            print(f"Error getting all rates: {e}")
            return {}
