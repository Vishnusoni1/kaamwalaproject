import mplfinance as mpf
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class ChartGenerator:
    def __init__(self, data):
        self.data = data

    def create_candlestick_chart(self, indicators):
        """Create interactive candlestick chart with indicators"""
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                           vertical_spacing=0.03, subplot_titles=('Price', 'Indicators'),
                           row_width=[0.7, 0.3])

        # Candlestick chart
        fig.add_trace(go.Candlestick(x=self.data.index,
                                    open=self.data['Open'],
                                    high=self.data['High'],
                                    low=self.data['Low'],
                                    close=self.data['Close'],
                                    name='OHLC'),
                     row=1, col=1)

        # Add indicators
        if 'SMA' in indicators:
            fig.add_trace(go.Scatter(x=self.data.index, 
                                   y=indicators['SMA'],
                                   name='SMA',
                                   line=dict(color='blue')),
                         row=1, col=1)

        if 'RSI' in indicators:
            fig.add_trace(go.Scatter(x=self.data.index,
                                   y=indicators['RSI'],
                                   name='RSI',
                                   line=dict(color='purple')),
                         row=2, col=1)

        fig.update_layout(
            title='Stock Analysis Chart',
            yaxis_title='Stock Price',
            yaxis2_title='RSI',
            xaxis_rangeslider_visible=False
        )

        return fig