import requests
import pandas as pd
import time

def get_binance_btc(interval="1h", total_candles=2000):
    url = "https://api.binance.com/api/v3/klines"
    all_data = []
    limit = 1000
    end_time = None

    while len(all_data) < total_candles:
        params = {
            "symbol": "BTCUSDT",
            "interval": interval,
            "limit": min(limit, total_candles - len(all_data))
        }
        if end_time:
            params["endTime"] = end_time

        response = requests.get(url, params=params)
        data = response.json()
        if not isinstance(data, list) or not data:
            print("Error or empty data from Binance:", data)
            break
        all_data = data + all_data 

        end_time = data[0][0] - 1

        time.sleep(0.2)

    df = pd.DataFrame(all_data, columns=[
        "Open time", "Open", "High", "Low", "Close", "Volume",
        "Close time", "Quote asset volume", "Number of trades",
        "Taker buy base asset volume", "Taker buy quote asset volume", "Ignore"
    ])
    df["Open time"] = pd.to_datetime(df["Open time"], unit="ms")
    df.set_index("Open time", inplace=True) 
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = df[col].astype(float)
    return df

