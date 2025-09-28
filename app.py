from flask import Flask, render_template, request, jsonify
from data_fetcher import StockDataFetcher, NewsDataFetcher
from analysis import TechnicalAnalysis
from charts import ChartGenerator
import plotly
import json
import pandas as pd

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        ticker = request.form.get('ticker')
        if not ticker:
            return jsonify({'error': 'Please enter a ticker symbol'})
        
        # Initialize fetchers
        stock_fetcher = StockDataFetcher(ticker)
        
        # Get data
        historical_data = stock_fetcher.get_historical_data()
        if historical_data is None or len(historical_data) == 0:
            return jsonify({'error': f'No data found for ticker {ticker}'})

        current_price, price_change = stock_fetcher.get_current_price()
        if current_price is None:
            return jsonify({'error': 'Could not fetch current price'})

        # Technical Analysis
        ta = TechnicalAnalysis(historical_data)
        indicators = {
            'SMA': ta.calculate_sma().fillna(0).tolist(),
            'RSI': ta.calculate_rsi().fillna(0).tolist()
        }
        
        # Create chart
        chart_gen = ChartGenerator(historical_data)
        chart = chart_gen.create_candlestick_chart(indicators)
        
        # Convert chart to JSON
        chart_json = json.dumps(chart, cls=plotly.utils.PlotlyJSONEncoder)
        
        # Get news (without API key for now)
        news = [
            {"title": "Market Update", "description": "Latest market movements for " + ticker}
        ]

        return jsonify({
            'ticker': ticker,
            'current_price': float(current_price),
            'price_change': float(price_change),
            'signals': {
                'rsi': 'Hold',
                'macd': 'Hold'
            },
            'chart': chart_json,
            'news': news
        })
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)