import pandas as pd
import ta
import numpy as np

class TechnicalAnalysis:
    def __init__(self, data):
        if data is None or len(data) == 0:
            raise ValueError("No data available for the given ticker")
        self.data = data

    def calculate_sma(self, period=20):
        try:
            if len(self.data) < period:
                raise ValueError(f"Not enough data points for {period} period SMA")
            close_prices = pd.Series(self.data['Close'].values.flatten())
            return ta.trend.sma_indicator(close_prices, window=period).values
        except Exception as e:
            print(f"Error calculating SMA: {str(e)}")
            return None

    def calculate_rsi(self, period=14):
        try:
            close_prices = pd.Series(self.data['Close'].values.flatten())
            rsi = ta.momentum.rsi(close_prices, window=period)
            return rsi.values
        except Exception as e:
            print(f"Error calculating RSI: {str(e)}")
            return None

    def calculate_macd(self):
        try:
            close_prices = pd.Series(self.data['Close'].values.flatten())
            macd = ta.trend.MACD(close_prices)
            return pd.DataFrame({
                'MACD': macd.macd().values,
                'Signal': macd.macd_signal().values,
                'Histogram': macd.macd_diff().values
            })
        except Exception as e:
            print(f"Error calculating MACD: {str(e)}")
            return None

    def generate_signals(self):
        signals = pd.DataFrame(index=self.data.index)
        
        # RSI signals
        rsi = self.calculate_rsi()
        signals['RSI_Signal'] = 'Hold'
        if rsi is not None:
            rsi_series = pd.Series(rsi, index=self.data.index)
            signals.loc[rsi_series > 70, 'RSI_Signal'] = 'Sell'
            signals.loc[rsi_series < 30, 'RSI_Signal'] = 'Buy'

        # MACD signals
        macd = self.calculate_macd()
        signals['MACD_Signal'] = 'Hold'
        if macd is not None:
            macd_series = pd.Series(macd['MACD'], index=self.data.index)
            signal_series = pd.Series(macd['Signal'], index=self.data.index)
            signals.loc[macd_series > signal_series, 'MACD_Signal'] = 'Buy'
            signals.loc[macd_series < signal_series, 'MACD_Signal'] = 'Sell'

        return signals