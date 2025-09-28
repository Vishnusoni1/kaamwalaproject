# Stock, Forex, Metals & Crypto Analysis System

A powerful Streamlit web app for analyzing stocks, forex, metals, and cryptocurrencies with technical indicators and GPT-powered AI insights.

## Features
- **Stock Analysis**: Fetches historical data, calculates technical indicators (SMA, RSI, MACD), and provides AI-powered analysis using OpenAI GPT.
- **Forex, Metals, Crypto**: Shows real-time (dummy) rates for major pairs and assets (Exness API simulation).
- **AI Analysis**: Integrates OpenAI GPT for natural language insights and trading signal explanations.
- **Interactive Charts**: Uses Plotly for dynamic, multi-panel technical charts.
- **Recent Price Data**: Displays latest price table for selected asset.

## Setup

1. **Clone or Download** this repository to your computer.
2. **Install Python 3.8+** (recommended: 3.10+).
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install ta openai yfinance plotly streamlit
   ```
4. **(Optional) Set your OpenAI API key:**
   - You can set the `OPENAI_API_KEY` environment variable, or enter it in the app sidebar when prompted.

## Running the App

```bash
python -m streamlit run main.py
```

- The app will open in your browser (default: http://localhost:8501).
- Use the sidebar to select analysis type, enter stock symbol, time period, and (optionally) your OpenAI API key.

## Usage
- **Stock Analysis**: Enter a stock symbol (e.g., `AAPL`, `RELIANCE`), select a time period, and click "Analyze Stock".
- **Forex/Metals/Crypto**: Select the desired market and click "Analyze". (Rates are simulated/dummy data.)
- **AI Analysis**: Enter your OpenAI API key to enable GPT-powered insights.

## Troubleshooting
- **No Data Available**: Check the stock symbol spelling. For Indian stocks, use names like `RELIANCE`, `TCS`, etc.
- **TypeError: unsupported format string passed to Series.__format__**: This is fixed in the latest code (all metrics are cast to float).
- **ValueError: The truth value of a Series is ambiguous**: This is fixed in the latest code (null checks are handled correctly).
- **OpenAI API Errors**: Make sure your API key is valid and has quota.
- **Exness Data**: Forex, metals, and crypto rates are simulated (dummy data) for demonstration.

## File Structure
- `main.py` — Main Streamlit app
- `data_fetcher_fixed.py` — Stock data fetching (yfinance)
- `analysis.py` — Technical analysis calculations
- `gpt_analysis.py` — OpenAI GPT integration
- `exness_data.py` — Dummy Exness data fetcher
- `charts.py` — Plotly chart utilities
- `requirements.txt` — Python dependencies
- `templates/index.html` — (Optional) HTML template

## License
This project is for educational and demonstration purposes only.
