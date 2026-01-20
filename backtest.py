import pandas as pd
import numpy as np

def write_trade_logs_xlsx(trade_logs, file_path="trade_log.xlsx"):
    # Require XlsxWriter for nice formatting
    import pkgutil
    if pkgutil.find_loader("xlsxwriter") is None:
        raise RuntimeError("XlsxWriter not installed. Install with: py -m pip install XlsxWriter")

    df_log = pd.DataFrame(trade_logs)

    # Ensure expected columns exist
    for col in [
        'Type','EntryTime','EntryPrice','EntryNotionalUSD','SizeBTC',
        'EntryRSI','EntryMACD','EntryMACD_Signal','EntryVWAP','EntryEMA9','EntryEMA21','Entry5m_EMA9', 
        'Entry5m_EMA21','Entry15m_EMA9','Entry15m_EMA21','Entry1h_EMA9','Entry1h_EMA21','Entry5m_VWAP',
        'Entry15m_VWAP', 'Entry1h_VWAP', 'EntryVolume','EntryReason',
        'ExitTime','ExitPrice','ExitRSI','ExitMACD','ExitMACD_Signal','ExitVWAP','ExitEMA9','ExitEMA21',
        'Exit5m_EMA9','Exit5m_EMA21','Exit15m_EMA9','Exit15m_EMA21','Exit1h_EMA9','Exit1h_EMA21', 
        'Exit5m_VWAP', 'Exit15m_VWAP', 'Exit1h_VWAP', 'ExitVolume','ExitReason','Profit'
    ]:
        if col not in df_log.columns:
            df_log[col] = np.nan

    # Clean/convenience columns
    df_log['Direction'] = df_log['Type'].map({'Buy': 'Long', 'Short': 'Short'}).fillna(df_log['Type'])
    df_log['EntryTime'] = pd.to_datetime(df_log['EntryTime'], errors='coerce')
    df_log['ExitTime'] = pd.to_datetime(df_log['ExitTime'], errors='coerce')
    df_log['PnL_USD'] = df_log['Profit']
    df_log['PnL_%'] = np.where(
        (df_log['PnL_USD'].notna()) & (df_log['EntryNotionalUSD'].notna()) & (df_log['EntryNotionalUSD'] != 0),
        df_log['PnL_USD'] / df_log['EntryNotionalUSD'],
        np.nan
    )

    # Final, very clear column order
    df_out = pd.DataFrame({
        'Trade #': range(1, len(df_log) + 1),
        'Direction': df_log['Direction'],
        'Entry Time': df_log['EntryTime'],
        'Entry Price': df_log['EntryPrice'],
        'Entry Notional (USD)': df_log['EntryNotionalUSD'],
        'Size (BTC)': df_log['SizeBTC'],
        'Entry RSI': df_log['EntryRSI'],
        'Entry MACD': df_log['EntryMACD'],
        'Entry MACD Signal': df_log['EntryMACD_Signal'],
        'Entry VWAP': df_log['EntryVWAP'],
        'Entry EMA9': df_log['EntryEMA9'],
        'Entry EMA21': df_log['EntryEMA21'],
        'Entry 5m EMA9': df_log['Entry5m_EMA9'],
        'Entry 5m EMA21': df_log['Entry5m_EMA21'],
        'Entry 15m EMA9': df_log['Entry15m_EMA9'],
        'Entry 15m EMA21': df_log['Entry15m_EMA21'],
        'Entry 1h EMA9': df_log['Entry1h_EMA9'],
        'Entry 1h EMA21': df_log['Entry1h_EMA21'],
        'Entry 5m VWAP': df_log['Entry5m_VWAP'],
        'Entry 15m VWAP': df_log['Entry15m_VWAP'],
        'Entry 1h VWAP': df_log['Entry1h_VWAP'],
        'Entry Volume': df_log['EntryVolume'],
        'Entry Reason': df_log['EntryReason'],
        'Exit Time': df_log['ExitTime'],
        'Exit Price': df_log['ExitPrice'],
        'Exit RSI': df_log['ExitRSI'],
        'Exit MACD': df_log['ExitMACD'],
        'Exit MACD Signal': df_log['ExitMACD_Signal'],
        'Exit VWAP': df_log['ExitVWAP'],
        'Exit EMA9': df_log['ExitEMA9'],
        'Exit EMA21': df_log['ExitEMA21'],
        'Exit 5m EMA9': df_log['Exit5m_EMA9'],
        'Exit 5m EMA21': df_log['Exit5m_EMA21'],
        'Exit 15m EMA9': df_log['Exit15m_EMA9'],
        'Exit 15m EMA21': df_log['Exit15m_EMA21'],
        'Exit 1h EMA9': df_log['Exit1h_EMA9'],
        'Exit 1h EMA21': df_log['Exit1h_EMA21'],
        'Exit 5m VWAP': df_log['Exit5m_VWAP'],
        'Exit 15m VWAP': df_log['Exit15m_VWAP'],
        'Exit 1h VWAP': df_log['Exit1h_VWAP'],
        'Exit Volume': df_log['ExitVolume'],
        'Exit Reason': df_log['ExitReason'],
        'PnL (USD)': df_log['PnL_USD'],
        'PnL (%)': df_log['PnL_%'],
    })

    with pd.ExcelWriter(file_path, engine='xlsxwriter', datetime_format='yyyy-mm-dd hh:mm:ss', date_format='yyyy-mm-dd') as writer:
        df_out.to_excel(writer, sheet_name='Trades', index=False)
        wb = writer.book
        ws = writer.sheets['Trades']

        # Formats
        header_fmt = wb.add_format({'bold': True, 'bg_color': '#D9E1F2', 'align': 'center', 'valign': 'vcenter'})
        money_fmt = wb.add_format({'num_format': '[$$-409]#,##0.00;[Red]-[$$-409]#,##0.00'})
        price_fmt = wb.add_format({'num_format': '#,##0.00'})
        btc_fmt = wb.add_format({'num_format': '0.00000000'})
        dec2_fmt = wb.add_format({'num_format': '0.00'})
        int_fmt = wb.add_format({'num_format': '0'})
        pct_fmt = wb.add_format({'num_format': '0.00%'})

        # Rewrite header row with style
        for c, name in enumerate(df_out.columns):
            ws.write(0, c, name, header_fmt)

        # Freeze header and add filter
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, df_out.shape[0], df_out.shape[1] - 1)

        # Set widths and formats by column name
        col_idx = {name: i for i, name in enumerate(df_out.columns)}
        def set_col(name, width, fmt=None):
            ws.set_column(col_idx[name], col_idx[name], width, fmt)

        set_col('Trade #', 8, int_fmt)
        set_col('Direction', 10)
        set_col('Entry Time', 19)
        set_col('Entry Price', 12, price_fmt)
        set_col('Entry Notional (USD)', 18, money_fmt)
        set_col('Size (BTC)', 14, btc_fmt)
        for name in ['Entry RSI','Entry MACD','Entry MACD Signal','Entry VWAP','Entry EMA9','Entry EMA21',
                     'Entry 5m EMA9','Entry 5m EMA21','Entry 15m EMA9','Entry 15m EMA21',
                     'Entry 1h EMA9','Entry 1h EMA21', 'Entry 5m VWAP', 'Entry 15m VWAP', 'Entry 1h VWAP']:
            set_col(name, 14, dec2_fmt)
        set_col('Entry Volume', 12, int_fmt)
        set_col('Entry Reason', 24)
        set_col('Exit Time', 19)
        set_col('Exit Price', 12, price_fmt)
        for name in ['Exit RSI','Exit MACD','Exit MACD Signal','Exit VWAP','Exit EMA9','Exit EMA21',
                     'Exit 5m EMA9','Exit 5m EMA21','Exit 15m EMA9','Exit 15m EMA21',
                     'Exit 1h EMA9','Exit 1h EMA21', 'Exit 5m VWAP', 'Exit 15m VWAP', 'Exit 1h VWAP']:
            set_col(name, 14, dec2_fmt)
        set_col('Exit Volume', 12, int_fmt)
        set_col('Exit Reason', 24)
        set_col('PnL (USD)', 14, money_fmt)
        set_col('PnL (%)', 10, pct_fmt)

def run_backtest(df, starting_cash=1000.0):
    trade_logs = []
    trades = []
    position = 0  # 0 = out, 1 = long, -1 = short
    cash = starting_cash
    btc_amount = 0.0
    entry_price = None
    stop_loss = None
    take_profit = None

    # --- Calculate spike candles ---
    df['Return'] = df['Close'].pct_change().fillna(0)
    df['Spike'] = (df['Return'].abs() > 2 * df['Return'].rolling(20).std().fillna(0))
    df['Spike'] = df['Spike'].astype(int)
    # Track how many candles since last spike
    df['SinceSpike'] = (~df['Spike'].astype(bool)).cumsum() - (~df['Spike'].astype(bool)).cumsum().where(df['Spike'].astype(bool)).ffill().fillna(0).astype(int)

    for idx, row in df.iterrows():
        signal = int(row['Signal'].item() if hasattr(row['Signal'], "item") else row['Signal'])
        price = float(row['Close'])
        
        # --- Avoid entries for 2 candles after a spike ---
        if position == 0 and signal != 0:
            since_spike = int(row['SinceSpike'])
            # If this or previous 2 candles were a spike, skip entry
            idx_pos = df.index.get_loc(idx)
            recent_spikes = df['Spike'].iloc[max(0, idx_pos-2):idx_pos+1].sum()
            if recent_spikes > 0:
                continue

        # Entry: Go long
        if signal == 1 and position == 0:
            entry_price = price
            btc_amount = cash / price
            stop_loss = entry_price - 0.01 * starting_cash / btc_amount  # 1% of account as price move
            take_profit = entry_price + 3 * (entry_price - stop_loss) # 3R target
            trades.append({'Type': 'Buy', 'Time': idx, 'Price': entry_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': None, 'Stop': stop_loss, 'TP': take_profit})
            position = 1
            entry_notional = cash  # capture for logs before zeroing cash
            cash = 0.0 
            entry_reason = "Buy Signal long"

            trade_logs.append({
                'Type': 'Buy',
                'EntryTime': idx,
                'EntryPrice': entry_price,
                'EntryNotionalUSD': entry_notional,
                'SizeBTC': btc_amount,
                'EntryRSI': row.get('RSI', float('nan')),
                'EntryMACD': row.get('MACD', float('nan')),
                'EntryMACD_Signal': row.get('MACD_Signal', float('nan')),
                'EntryVWAP': row.get('VWAP', float('nan')),
                'EntryEMA9': row.get('EMA9', float('nan')),
                'EntryEMA21': row.get('EMA21', float('nan')),
                'Entry5m_EMA9': row.get('5m_EMA9', float('nan')),
                'Entry5m_EMA21': row.get('5m_EMA21', float('nan')),
                'Entry15m_EMA9': row.get('15m_EMA9', float('nan')),
                'Entry15m_EMA21': row.get('15m_EMA21', float('nan')),
                'Entry1h_EMA9': row.get('1h_EMA9', float('nan')),
                'Entry1h_EMA21': row.get('1h_EMA21', float('nan')),
                'Entry5m_VWAP': row.get('5m_VWAP', float('nan')),
                'Entry15m_VWAP': row.get('15m_VWAP', float('nan')),
                'Entry1h_VWAP': row.get('1h_VWAP', float('nan')),
                'EntryVolume': row.get('Volume', float('nan')),
                'EntryReason': entry_reason,
                'ExitTime': None,
                'ExitPrice': None,
                'ExitRSI': None,
                'ExitMACD': None,
                'ExitMACD_Signal': None,
                'ExitVWAP': None,
                'ExitEMA9': None,
                'ExitEMA21': None,
                'Exit5m_EMA9': None,
                'Exit5m_EMA21': None,
                'Exit15m_EMA9': None,
                'Exit15m_EMA21': None,
                'Exit1h_EMA9': None,
                'Exit1h_EMA21': None,
                'Exit5m_VWAP': None,
                'Exit15m_VWAP': None,
                'Exit1h_VWAP': None,
                'ExitVolume': None,
                'ExitReason': None,
                'Profit': None
            })

        # While in long position, check for stop-loss or take-profit
        elif position == 1:
            # Stop-loss hit
            if row['Low'] <= stop_loss:
                exit_price = stop_loss
                cash = btc_amount * exit_price
                profit = cash - trades[-1]['Cash']
                trades.append({'Type': 'Sell', 'Time': idx, 'Price': exit_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': '1% StopLoss'})
                for trade in reversed(trade_logs):
                    if trade['ExitTime'] is None and trade['Type'] == 'Buy':
                        trade.update({
                            'ExitTime': idx,
                            'ExitPrice': exit_price,
                            'ExitRSI': row.get('RSI', float('nan')),
                            'ExitMACD': row.get('MACD', float('nan')),
                            'ExitMACD_Signal': row.get('MACD_Signal', float('nan')),
                            'ExitVWAP': row.get('VWAP', float('nan')),
                            'ExitEMA9': row.get('EMA9', float('nan')),
                            'ExitEMA21': row.get('EMA21', float('nan')),
                            'Exit5m_EMA9': row.get('5m_EMA9', float('nan')),
                            'Exit5m_EMA21': row.get('5m_EMA21', float('nan')),
                            'Exit15m_EMA9': row.get('15m_EMA9', float('nan')),
                            'Exit15m_EMA21': row.get('15m_EMA21', float('nan')),
                            'Exit1h_EMA9': row.get('1h_EMA9', float('nan')),
                            'Exit1h_EMA21': row.get('1h_EMA21', float('nan')),
                            'Exit5m_VWAP': row.get('5m_VWAP', float('nan')),
                            'Exit15m_VWAP': row.get('15m_VWAP', float('nan')),
                            'Exit1h_VWAP': row.get('1h_VWAP', float('nan')),
                            'ExitVolume': row.get('Volume', float('nan')),
                            'ExitReason': '1% StopLoss',
                            'Profit': profit
                    })
                    break
                position = 0
                btc_amount = 0.0
                entry_price = None
                stop_loss = None
                take_profit = None
                continue
            # Take-profit hit
            elif row['High'] >= take_profit:
                exit_price = take_profit
                cash = btc_amount * exit_price
                profit = cash - trades[-1]['Cash']
                trades.append({'Type': 'Sell', 'Time': idx, 'Price': exit_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': '2R TakeProfit'})
                for trade in reversed(trade_logs):
                    if trade['ExitTime'] is None and trade['Type'] == 'Buy':
                        trade.update({
                            'ExitTime': idx,
                            'ExitPrice': exit_price,
                            'ExitRSI': row.get('RSI', float('nan')),
                            'ExitMACD': row.get('MACD', float('nan')),
                            'ExitMACD_Signal': row.get('MACD_Signal', float('nan')),
                            'ExitVWAP': row.get('VWAP', float('nan')),
                            'ExitEMA9': row.get('EMA9', float('nan')),
                            'ExitEMA21': row.get('EMA21', float('nan')),
                            'Exit5m_EMA9': row.get('5m_EMA9', float('nan')),
                            'Exit5m_EMA21': row.get('5m_EMA21', float('nan')),
                            'Exit15m_EMA9': row.get('15m_EMA9', float('nan')),
                            'Exit15m_EMA21': row.get('15m_EMA21', float('nan')),
                            'Exit1h_EMA9': row.get('1h_EMA9', float('nan')),
                            'Exit1h_EMA21': row.get('1h_EMA21', float('nan')),
                            'Exit5m_VWAP': row.get('5m_VWAP', float('nan')),
                            'Exit15m_VWAP': row.get('15m_VWAP', float('nan')),
                            'Exit1h_VWAP': row.get('1h_VWAP', float ('nan')),
                            'ExitVolume': row.get('Volume', float('nan')),
                            'ExitReason': '2R TakeProfit',
                            'Profit': profit
                    })
                    break
                position = 0
                btc_amount = 0.0
                entry_price = None
                stop_loss = None
                take_profit = None
                continue
            # Normal exit signal
            elif signal == -1:
                exit_price = price
                cash = btc_amount * exit_price
                profit = cash - trades[-1]['Cash']
                trades.append({'Type': 'Sell', 'Time': idx, 'Price': exit_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': 'SignalExit'})
                for trade in reversed(trade_logs):
                    if trade['ExitTime'] is None and trade['Type'] == 'Buy':
                        trade.update({
                            'ExitTime': idx,
                            'ExitPrice': exit_price,
                            'ExitRSI': row.get('RSI', float('nan')),
                            'ExitMACD': row.get('MACD', float('nan')),
                            'ExitMACD_Signal': row.get('MACD_Signal', float('nan')),
                            'ExitVWAP': row.get('VWAP', float('nan')),
                            'ExitEMA9': row.get('EMA9', float('nan')),
                            'ExitEMA21': row.get('EMA21', float('nan')),
                            'Exit5m_EMA9': row.get('5m_EMA9', float('nan')),
                            'Exit5m_EMA21': row.get('5m_EMA21', float('nan')),
                            'Exit15m_EMA9': row.get('15m_EMA9', float('nan')),
                            'Exit15m_EMA21': row.get('15m_EMA21', float('nan')),
                            'Exit1h_EMA9': row.get('1h_EMA9', float('nan')),
                            'Exit1h_EMA21': row.get('1h_EMA21', float('nan')),
                            'Exit5m_VWAP': row.get('5m_VWAP', float('nan')),
                            'Exit15m_VWAP': row.get('15m_VWAP', float('nan')),
                            'Exit1h_VWAP': row.get('1h_VWAP', float('nan')),
                            'ExitVolume': row.get('Volume', float('nan')),
                            'ExitReason': 'SignalExit',
                            'Profit': profit
                    })
                    break
                position = 0
                btc_amount = 0.0
                entry_price = None
                stop_loss = None
                take_profit = None

        # Entry: Go short
        if signal == -1 and position == 0:
            entry_price = price
            btc_amount = -cash / price
            stop_loss = entry_price + 0.01 * starting_cash / abs(btc_amount)  # 1% of account as price move
            take_profit = entry_price - 3 * (stop_loss - entry_price)         # 3R target
            trades.append({'Type': 'Short', 'Time': idx, 'Price': entry_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': None, 'Stop': stop_loss, 'TP': take_profit})
            position = -1
            entry_notional = cash  # capture for logs before zeroing cash
            cash = 0.0
            entry_reason = "Sell Signal short"
            trade_logs.append({
                'Type': 'Short',
                'EntryTime': idx,
                'EntryPrice': entry_price,
                'EntryNotionalUSD': entry_notional,
                'SizeBTC': btc_amount,
                'EntryRSI': row.get('RSI', float('nan')),
                'EntryMACD': row.get('MACD', float('nan')),
                'EntryMACD_Signal': row.get('MACD_Signal', float('nan')),
                'EntryVWAP': row.get('VWAP', float('nan')),
                'EntryEMA9': row.get('EMA9', float('nan')),
                'EntryEMA21': row.get('EMA21', float('nan')),
                'Entry5m_EMA9': row.get('5m_EMA9', float('nan')),
                'Entry5m_EMA21': row.get('5m_EMA21', float('nan')),
                'Entry15m_EMA9': row.get('15m_EMA9', float('nan')),
                'Entry15m_EMA21': row.get('15m_EMA21', float('nan')),
                'Entry1h_EMA9': row.get('1h_EMA9', float('nan')),
                'Entry1h_EMA21': row.get('1h_EMA21', float('nan')),
                'Entry5m_VWAP': row.get('5m_VWAP', float('nan')),
                'Entry15m_VWAP': row.get('15m_VWAP', float('nan')),
                'Entry1h_VWAP': row.get('1h_VWAP', float('nan')),
                'EntryVolume': row.get('Volume', float('nan')),
                'EntryReason': entry_reason,
                'ExitTime': None,
                'ExitPrice': None,
                'ExitRSI': None,
                'ExitMACD': None,
                'ExitMACD_Signal': None,
                'ExitVWAP': None,
                'ExitEMA9': None,
                'ExitEMA21': None,
                'Exit5m_EMA9': None,
                'Exit5m_EMA21': None,
                'Exit15m_EMA9': None,
                'Exit15m_EMA21': None,
                'Exit1h_EMA9': None,
                'Exit1h_EMA21': None,
                'Exit5m_VWAP': None,
                'Exit15m_VWAP': None,
                'Exit1h_VWAP': None,
                'ExitVolume': None,
                'ExitReason': None,
                'Profit': None
            })

        # While in short position, check for stop-loss or take-profit
        elif position == -1:
            # Stop-loss hit
            if row['High'] >= stop_loss:
                exit_price = stop_loss
                profit = (entry_price - exit_price) * abs(btc_amount)
                cash = trades[-1]['Cash'] + profit
                trades.append({'Type': 'Cover', 'Time': idx, 'Price': exit_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': '1% StopLoss'})
                for trade in reversed(trade_logs):
                    if trade['ExitTime'] is None and trade['Type'] == 'Short':
                        trade.update({
                            'ExitTime': idx,
                            'ExitPrice': exit_price,
                            'ExitRSI': row.get('RSI', float('nan')),
                            'ExitMACD': row.get('MACD', float('nan')),
                            'ExitMACD_Signal': row.get('MACD_Signal', float('nan')),
                            'ExitVWAP': row.get('VWAP', float('nan')),
                            'ExitEMA9': row.get('EMA9', float('nan')),
                            'ExitEMA21': row.get('EMA21', float('nan')),
                            'Exit5m_EMA9': row.get('5m_EMA9', float('nan')),
                            'Exit5m_EMA21': row.get('5m_EMA21', float('nan')),
                            'Exit15m_EMA9': row.get('15m_EMA9', float('nan')),
                            'Exit15m_EMA21': row.get('15m_EMA21', float('nan')),
                            'Exit1h_EMA9': row.get('1h_EMA9', float('nan')),
                            'Exit1h_EMA21': row.get('1h_EMA21', float('nan')),
                            'Exit5m_VWAP': row.get('5m_VWAP', float('nan')),
                            'Exit15m_VWAP': row.get('15m_VWAP', float('nan')),
                            'Exit1h_VWAP': row.get('1h_VWAP', float('nan')),
                            'ExitVolume': row.get('Volume', float('nan')),
                            'ExitReason': '1% StopLoss',
                            'Profit': profit
                    })
                    break
                position = 0
                btc_amount = 0.0
                entry_price = None
                stop_loss = None
                take_profit = None
                continue
            # Take-profit hit
            elif row['Low'] <= take_profit:
                exit_price = take_profit
                profit = (entry_price - exit_price) * abs(btc_amount)
                cash = trades[-1]['Cash'] + profit
                trades.append({'Type': 'Cover', 'Time': idx, 'Price': exit_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': '2R TakeProfit'})
                for trade in reversed(trade_logs):
                    if trade['ExitTime'] is None and trade['Type'] == 'Short':
                        trade.update({
                            'Type': 'Cover',
                            'ExitTime': idx,
                            'ExitPrice': exit_price,
                            'ExitRSI': row.get('RSI', float('nan')),
                            'ExitMACD': row.get('MACD', float('nan')),
                            'ExitMACD_Signal': row.get('MACD_Signal', float('nan')),
                            'ExitVWAP': row.get('VWAP', float('nan')),
                            'ExitEMA9': row.get('EMA9', float('nan')),
                            'ExitEMA21': row.get('EMA21', float('nan')),
                            'Exit5m_EMA9': row.get('5m_EMA9', float('nan')),
                            'Exit5m_EMA21': row.get('5m_EMA21', float('nan')),
                            'Exit15m_EMA9': row.get('15m_EMA9', float('nan')),
                            'Exit15m_EMA21': row.get('15m_EMA21', float('nan')),
                            'Exit1h_EMA9': row.get('1h_EMA9', float('nan')),
                            'Exit1h_EMA21': row.get('1h_EMA21', float('nan')),
                            'Exit5m_VWAP': row.get('5m_VWAP', float('nan')),
                            'Exit15m_VWAP': row.get('15m_VWAP', float('nan')),
                            'Exit1h_VWAP': row.get('1h_VWAP', float('nan')),
                            'ExitVolume': row.get('Volume', float('nan')),
                            'ExitReason': '2R TakeProfit',
                            'Profit': profit
                    })
                    break
                position = 0
                btc_amount = 0.0
                entry_price = None
                stop_loss = None
                take_profit = None
                continue
            # Normal exit signal
            elif signal == 1:
                exit_price = price
                profit = (entry_price - exit_price) * abs(btc_amount)
                cash = trades[-1]['Cash'] + profit
                trades.append({'Type': 'Cover', 'Time': idx, 'Price': exit_price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': 'SignalExit'})
                for trade in reversed(trade_logs):
                    if trade['ExitTime'] is None and trade['Type'] == 'Short':
                        trade.update({
                            'Type': 'Cover',
                            'ExitTime': idx,
                            'ExitPrice': exit_price,
                            'ExitRSI': row.get('RSI', float('nan')),
                            'ExitMACD': row.get('MACD', float('nan')),
                            'ExitMACD_Signal': row.get('MACD_Signal', float('nan')),
                            'ExitVWAP': row.get('VWAP', float('nan')),
                            'ExitEMA9': row.get('EMA9', float('nan')),
                            'ExitEMA21': row.get('EMA21', float('nan')),
                            'Exit5m_EMA9': row.get('5m_EMA9', float('nan')),
                            'Exit5m_EMA21': row.get('5m_EMA21', float('nan')),
                            'Exit15m_EMA9': row.get('15m_EMA9', float('nan')),
                            'Exit15m_EMA21': row.get('15m_EMA21', float('nan')),
                            'Exit1h_EMA9': row.get('1h_EMA9', float('nan')),
                            'Exit1h_EMA21': row.get('1h_EMA21', float('nan')),
                            'Exit5m_VWAP': row.get('5m_VWAP', float('nan')),
                            'Exit15m_VWAP': row.get('15m_VWAP', float('nan')),
                            'Exit1h_VWAP': row.get('1h_VWAP', float('nan')),
                            'ExitVolume': row.get('Volume', float('nan')),
                            'ExitReason': 'SignalExit',
                            'Profit': profit
                    })
                    break
                position = 0
                btc_amount = 0.0
                entry_price = None
                stop_loss = None
                take_profit = None

    # Close any open position at the end
    if position == 1:
        price = float(df['Close'].iloc[-1])
        cash = btc_amount * price
        profit = cash - trades[-1]['Cash']
        trades.append({'Type': 'Sell', 'Time': df.index[-1], 'Price': price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': 'EOD'})
        for trade in reversed(trade_logs):
            if trade['ExitTime'] is None and trade['Type'] == 'Buy':
                trade.update({
                    'ExitTime': df.index[-1],
                    'ExitPrice': price,
                    'ExitRSI': df['RSI'].iloc[-1] if 'RSI' in df else float('nan'),
                    'ExitMACD': df['MACD'].iloc[-1] if 'MACD' in df else float('nan'),
                    'ExitMACD_Signal': df['MACD_Signal'].iloc[-1] if 'MACD_Signal' in df else float('nan'),
                    'ExitVWAP': df['VWAP'].iloc[-1] if 'VWAP' in df else float('nan'),
                    'ExitEMA9': df['EMA9'].iloc[-1] if 'EMA9' in df else float('nan'),
                    'ExitEMA21': df['EMA21'].iloc[-1] if 'EMA21' in df else float('nan'),
                    'Exit5m_EMA9': df['5m_EMA9'].iloc[-1] if '5m_EMA9' in df else float('nan'),
                    'Exit5m_EMA21': df['5m_EMA21'].iloc[-1] if '5m_EMA21' in df else float('nan'),
                    'Exit15m_EMA9': df['15m_EMA9'].iloc[-1] if '15m_EMA9' in df else float('nan'),
                    'Exit15m_EMA21': df['15m_EMA21'].iloc[-1] if '15m_EMA21' in df else float('nan'),
                    'Exit1h_EMA9': df['1h_EMA9'].iloc[-1] if '1h_EMA9' in df else float('nan'),
                    'Exit1h_EMA21': df['1h_EMA21'].iloc[-1] if '1h_EMA21' in df else float('nan'),
                    'Exit5m_VWAP': df['5m_VWAP'].iloc[-1] if '5m_VWAP' in df else float('nan'),
                    'Exit15m_VWAP': df['15m_VWAP'].iloc[-1] if '15m_VWAP' in df else float('nan'),
                    'Exit1h_VWAP': df['1h_VWAP'].iloc[-1] if '1h_VWAP' in df else float('nan'),
                    'ExitVolume': df['Volume'].iloc[-1] if 'Volume' in df else float('nan'),
                    'ExitReason': 'EOD',
                    'Profit': profit
            })
            break
    elif position == -1:
        entry_price = trades[-1]['Price']
        price = float(df['Close'].iloc[-1])
        profit = (entry_price - price) * abs(btc_amount)
        cash = trades[-1]['Cash'] + profit
        trades.append({'Type': 'Cover', 'Time': df.index[-1], 'Price': price, 'BTC': btc_amount, 'Cash': cash, 'Profit': profit, 'Reason': 'EOD'})
        for trade in reversed(trade_logs):
            if trade['ExitTime'] is None and trade['Type'] == 'Short':
                trade.update({
                    'ExitTime': df.index[-1],
                    'ExitPrice': price,
                    'ExitRSI': df['RSI'].iloc[-1] if 'RSI' in df else float('nan'),
                    'ExitMACD': df['MACD'].iloc[-1] if 'MACD' in df else float('nan'),
                    'ExitMACD_Signal': df['MACD_Signal'].iloc[-1] if 'MACD_Signal' in df else float('nan'),
                    'ExitVWAP': df['VWAP'].iloc[-1] if 'VWAP' in df else float('nan'),
                    'ExitEMA9': df['EMA9'].iloc[-1] if 'EMA9' in df else float('nan'),
                    'ExitEMA21': df['EMA21'].iloc[-1] if 'EMA21' in df else float('nan'),
                    'Exit5m_EMA9': df['5m_EMA9'].iloc[-1] if '5m_EMA9' in df else float('nan'),
                    'Exit5m_EMA21': df['5m_EMA21'].iloc[-1] if '5m_EMA21' in df else float('nan'),
                    'Exit15m_EMA9': df['15m_EMA9'].iloc[-1] if '15m_EMA9' in df else float('nan'),
                    'Exit15m_EMA21': df['15m_EMA21'].iloc[-1] if '15m_EMA21' in df else float('nan'),
                    'Exit1h_EMA9': df['1h_EMA9'].iloc[-1] if '1h_EMA9' in df else float('nan'),
                    'Exit1h_EMA21': df['1h_EMA21'].iloc[-1] if '1h_EMA21' in df else float('nan'),
                    'Exit5m_VWAP': df['5m_VWAP'].iloc[-1] if '5m_VWAP' in df else float('nan'),
                    'Exit15m_VWAP': df['15m_VWAP'].iloc[-1] if '15m_VWAP' in df else float('nan'),
                    'Exit1h_VWAP': df['1h_VWAP'].iloc[-1] if '1h_VWAP' in df else float('nan'),
                    'ExitVolume': df['Volume'].iloc[-1] if 'Volume' in df else float('nan'),
                    'ExitReason': 'EOD',
                    'Profit': profit
            })
            break

    # Write clear Excel workbook instead of CSV
    write_trade_logs_xlsx(trade_logs, "trade_log.xlsx")
    return pd.DataFrame(trades)

def backtest_stats(trades):
    # Only completed trades (those with a Profit value)
    completed = trades.dropna(subset=['Profit'])
    wins = completed[completed['Profit'] > 0]
    losses = completed[completed['Profit'] <= 0]
    win_rate = len(wins) / len(completed) if len(completed) > 0 else 0
    avg_win = wins['Profit'].mean() if not wins.empty else 0
    avg_loss = losses['Profit'].mean() if not losses.empty else 0
    profit_factor = wins['Profit'].sum() / abs(losses['Profit'].sum()) if not losses.empty else np.inf

    # Equity curve for drawdown and Sharpe
    equity = completed['Cash']
    returns = equity.pct_change().dropna()
    sharpe = (returns.mean() / returns.std()) * np.sqrt(252*24*60) if returns.std() > 0 else 0  # 1m bars, annualized

    # Max drawdown
    roll_max = equity.cummax()
    drawdown = (equity - roll_max) / roll_max
    max_drawdown = drawdown.min()

    expectancy = (win_rate * avg_win) + ((1 - win_rate) * avg_loss)

    print(f"Win rate: {win_rate*100:.2f}%")
    print(f"Average win: {avg_win:.2f}")
    print(f"Average loss: {avg_loss:.2f}")
    print(f"Profit factor: {profit_factor:.2f}")
    print(f"Sharpe ratio: {sharpe:.2f}")
    print(f"Max drawdown: {max_drawdown*100:.2f}%")
    print(f"Expectancy: {expectancy:.2f}")