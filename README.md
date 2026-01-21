# CryptoTest

A simple backtesting framework for crypto trading strategies using Python.

## Structure

- `binance_data.py`: Downloads historical Bitcoin data from Binance
- `indicators.py`: Technical indicators (SMA, EMA, MACD, Bollinger Bands, RSI)
- `strategy.py`: Signal generation logic
- `backtest.py`: Trade simulation and profit calculation
- `main.py`: Runs the full pipeline and plots results

## Usage

1. Install requirements:  
   `pip install -r requirements.txt`
2. Run the main script:  
   `python main.py`

## Data Source

This project fetches the latest Bitcoin price data directly from the [Binance API](https://binance.com). The project is not finished yet
