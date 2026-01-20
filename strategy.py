import pandas as pd

def add_5m_trend_to_1m(df_1m):
    # Resample to 5m OHLCV
    df_5m = df_1m.resample('5min').agg({
        'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'
    })
    # Calculate 5m EMAs and VWAP
    df_5m['EMA9'] = df_5m['Close'].ewm(span=9, adjust=False).mean()
    df_5m['EMA21'] = df_5m['Close'].ewm(span=21, adjust=False).mean()
    tp = (df_5m['High'] + df_5m['Low'] + df_5m['Close']) / 3
    df_5m['VWAP'] = (tp * df_5m['Volume']).cumsum() / df_5m['Volume'].cumsum()
    # Forward-fill 5m trend info to 1m
    df_1m['5m_EMA9'] = df_5m['EMA9'].reindex(df_1m.index, method='ffill')
    df_1m['5m_EMA21'] = df_5m['EMA21'].reindex(df_1m.index, method='ffill')
    df_1m['5m_VWAP'] = df_5m['VWAP'].reindex(df_1m.index, method='ffill')
    return df_1m

def add_15m_trend_to_1m(df_1m):
    df_15m = df_1m.resample('15min').agg({
        'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'
    })
    df_15m['EMA21'] = df_15m['Close'].ewm(span=21, adjust=False).mean()
    df_15m['EMA9'] = df_15m['Close'].ewm(span=9, adjust=False).mean()
    tp = (df_15m['High'] + df_15m['Low'] + df_15m['Close']) / 3
    df_15m['VWAP'] = (tp * df_15m['Volume']).cumsum() / df_15m['Volume'].cumsum()
    df_1m['15m_EMA21'] = df_15m['EMA21'].reindex(df_1m.index, method='ffill')
    df_1m['15m_EMA9'] = df_15m['EMA9'].reindex(df_1m.index, method='ffill')
    df_1m['15m_VWAP'] = df_15m['VWAP'].reindex(df_1m.index, method='ffill')
    return df_1m

def add_1h_trend_to_1m(df_1m):
    df_1h = df_1m.resample('1h').agg({
        'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'
    })
    df_1h['EMA21'] = df_1h['Close'].ewm(span=21, adjust=False).mean()
    df_1h['EMA9'] = df_1h['Close'].ewm(span=9, adjust=False).mean()
    tp = (df_1h['High'] + df_1h['Low'] + df_1h['Close']) / 3
    df_1h['VWAP'] = (tp * df_1h['Volume']).cumsum() / df_1h['Volume'].cumsum()
    df_1m['1h_EMA21'] = df_1h['EMA21'].reindex(df_1m.index, method='ffill')
    df_1m['1h_EMA9'] = df_1h['EMA9'].reindex(df_1m.index, method='ffill')
    df_1m['1h_VWAP'] = df_1h['VWAP'].reindex(df_1m.index, method='ffill')
    return df_1m

def is_bullish_engulfing(df):
    prev = df.shift(1)
    return (prev['Close'] < prev['Open']) & (df['Close'] > df['Open']) & (df['Close'] > prev['Open']) & (df['Open'] < prev['Close'])

def is_bearish_engulfing(df):
    prev = df.shift(1)
    return (prev['Close'] > prev['Open']) & (df['Close'] < df['Open']) & (df['Close'] < prev['Open']) & (df['Open'] > prev['Close'])

def calculate_atr(df, period=14):
    high_low = df['High'] - df['Low']
    high_close = (df['High'] - df['Close'].shift()).abs()
    low_close = (df['Low'] - df['Close'].shift()).abs()
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    true_range = ranges.max(axis=1)
    atr = true_range.rolling(window=period).mean()
    return atr

def generate_signals(df, high_volume_threshold=10):
    df = add_5m_trend_to_1m(df)
    df = add_15m_trend_to_1m(df)
    df = add_1h_trend_to_1m(df)
    df['ATR'] = calculate_atr(df)
    df['Signal'] = 0

    """
    # --- 5m, 15m, and 1h Trend Filter (all must agree) ---
    trend_long = (
        (df['5m_EMA9'] > df['5m_EMA21']) & (df['Close'] > df['5m_VWAP']) &
        (df['15m_EMA9'] > df['15m_EMA21']) & (df['Close'] > df['15m_VWAP']) &
        (df['1h_EMA9'] > df['1h_EMA21']) & (df['Close'] > df['1h_VWAP'])
    )
    trend_short = (
        (df['5m_EMA9'] < df['5m_EMA21']) & (df['Close'] < df['5m_VWAP']) &
        (df['15m_EMA9'] < df['15m_EMA21']) & (df['Close'] < df['15m_VWAP']) &
        (df['1h_EMA9'] < df['1h_EMA21']) & (df['Close'] < df['1h_VWAP'])
    )

    # --- 1m Momentum Filter ---
    rsi_ok = (df['RSI'] > 40) & (df['RSI'] < 60)
    macd_long = (df['MACD'] > df['MACD_Signal']) & (df['MACD'] > 0)
    macd_short = (df['MACD'] < df['MACD_Signal']) & (df['MACD'] < 0)

    # --- Entry Trigger ---
    pullback_long = (
        (df['Close'] > df['VWAP']) & (df['Close'] > df['EMA21']) &
        ((df['Close'] - df['VWAP']).abs() / df['VWAP'] < 0.001) &
        ((df['Close'] - df['EMA21']).abs() / df['EMA21'] < 0.001)
    )
    pullback_short = (
        (df['Close'] < df['VWAP']) & (df['Close'] < df['EMA21']) &
        ((df['Close'] - df['VWAP']).abs() / df['VWAP'] < 0.001) &
        ((df['Close'] - df['EMA21']).abs() / df['EMA21'] < 0.001)
    )
    engulf_long = is_bullish_engulfing(df)
    engulf_short = is_bearish_engulfing(df)

    # --- Final Entry Conditions ---
    long_entry = trend_long & rsi_ok & macd_long & pullback_long & engulf_long
    short_entry = trend_short & rsi_ok & macd_short & pullback_short & engulf_short

    df.loc[long_entry, 'Signal'] = 1
    df.loc[short_entry, 'Signal'] = -1
    """

    # --- Exit Rules ---
    exit_long = (
        ((df['RSI'] > 60) & (df['MACD'] < df['MACD_Signal'])) |
        (df['MACD'] < 0) &
        ((df['5m_EMA9'] > df['5m_EMA21']) & (df['Close'] > df['5m_VWAP']) &
         (df['15m_EMA9'] > df['15m_EMA21']) & (df['Close'] > df['15m_VWAP'])) 
    )

    exit_short = (
        ((df['RSI'] < 40) & (df['MACD'] > df['MACD_Signal'])) |
        (df['MACD'] > 0) &
        ((df['5m_EMA9'] < df['5m_EMA21']) & (df['Close'] < df['5m_VWAP']) &
         (df['15m_EMA9'] < df['15m_EMA21']) & (df['Close'] < df['15m_VWAP'])) 
    )
    df.loc[exit_long, 'Signal'] = -1
    df.loc[exit_short, 'Signal'] = 1

    df['Signal'] = df['Signal'].fillna(0).astype(int)
    return df
