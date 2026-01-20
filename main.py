import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from indicators import add_indicators
from strategy import generate_signals
from backtest import run_backtest
from binance_data import get_binance_btc
from backtest import backtest_stats

if __name__ == "__main__":
    """
    btc = get_binance_btc(interval="1m", total_candles=1000)

    train_size = 5000
    test_size = 2000
    step = test_size
    stats_list = []

    for start in range(0, len(btc) - train_size - test_size + 1, step):
        train = btc.iloc[start : start + train_size].copy()
        test = btc.iloc[start + train_size : start + train_size + test_size].copy()

        # (Optional) Tune on train here if you want, but don't use test for tuning!
        train = add_indicators(train)
        train = generate_signals(train)
        run_backtest(train, starting_cash=1000.0)  # Not used for stats, just for tuning

        # Test window
        test = add_indicators(test)
        test = generate_signals(test)
        trades_test = run_backtest(test, starting_cash=1000.0)

        # Collect stats for this window
        print(f"\nWALK-FORWARD WINDOW {start//step + 1}:")
        backtest_stats(trades_test)

        # Save stats for averaging
        completed = trades_test.dropna(subset=['Profit'])
        wins = completed[completed['Profit'] > 0]
        losses = completed[completed['Profit'] <= 0]
        win_rate = len(wins) / len(completed) if len(completed) > 0 else 0
        avg_win = wins['Profit'].mean() if not wins.empty else 0
        avg_loss = losses['Profit'].mean() if not losses.empty else 0
        profit_factor = wins['Profit'].sum() / abs(losses['Profit'].sum()) if not losses.empty else np.inf
        equity = completed['Cash']
        returns = equity.pct_change().dropna()
        sharpe = (returns.mean() / returns.std()) * np.sqrt(252*24*60) if returns.std() > 0 else 0
        roll_max = equity.cummax()
        drawdown = (equity - roll_max) / roll_max
        max_drawdown = drawdown.min()
        stats_list.append([win_rate, avg_win, avg_loss, profit_factor, sharpe, max_drawdown])

    # Average stats across all test windows
    stats_arr = np.array(stats_list)
    print("\n=== WALK-FORWARD AVERAGE STATS ===")
    print(f"Win rate: {np.mean(stats_arr[:,0])*100:.2f}%")
    print(f"Average win: {np.mean(stats_arr[:,1]):.2f}")
    print(f"Average loss: {np.mean(stats_arr[:,2]):.2f}")
    print(f"Profit factor: {np.mean(stats_arr[:,3]):.2f}")
    print(f"Sharpe ratio: {np.mean(stats_arr[:,4]):.2f}")
    print(f"Max drawdown: {np.mean(stats_arr[:,5])*100:.2f}%"
    """
    btc = get_binance_btc(interval="1m", total_candles=100000)
    btc = add_indicators(btc)
    btc = generate_signals(btc, high_volume_threshold=10)
    trades_df = run_backtest(btc, starting_cash=1000.0)
    backtest_stats(trades_df)
    


    # Market cumulative return (buy & hold)
    btc['Market Return'] = btc['Close'].pct_change()
    btc['Cumulative Market'] = (1 + btc['Market Return']).cumprod()

    # Build true equity curve from trades
    # btc['Equity'] = None
    # if not trades_df.empty:
    #     equity = trades_df.set_index('Time')['Cash']
    #     btc.loc[btc.index.isin(equity.index), 'Equity'] = equity
    #     btc['Equity'] = btc['Equity'].ffill().astype(float)
    #     btc['Cumulative Strategy'] = btc['Equity'] / btc['Equity'].iloc[0]
    # else:
    #     btc['Cumulative Strategy'] = 1.0

    # Plot
    plt.figure(figsize=(12,6))
    # Uncomment below if you want to see strategy/market lines:
    # plt.plot(btc['Cumulative Market'], label='Market')
    # plt.plot(btc['Cumulative Strategy'], label='Strategy')

    # Plot price on secondary y-axis
    ax2 = plt.gca().twinx()
    ax2.plot(btc['Close'], color='gray', alpha=0.3, label='BTC Price')

    # ax2.legend(loc='upper right')
    plt.title('BTC-USD Strategy Backtest')

    if not trades_df.empty:
        buy_trades = trades_df[trades_df['Type'] == 'Buy']
        plt.scatter(buy_trades['Time'], buy_trades['Price'], marker='^', color='green', zorder=5, label='Buy')
        sell_trades = trades_df[trades_df['Type'] == 'Sell']
        plt.scatter(sell_trades['Time'], sell_trades['Price'], marker='v', color='red', zorder=5, label='Sell')
        for _, trade in sell_trades.iterrows():
            profit = trade['Profit']
            if isinstance(profit, pd.Series):
                profit = profit.iloc[0]
            if profit is not None and not pd.isna(profit):
                plt.annotate(
                    f"${float(profit):.2f}",
                    (trade['Time'], trade['Price']),
                    textcoords="offset points",
                    xytext=(0, -15),
                    ha='center',
                    fontsize=8,
                    color='red',
                    bbox=dict(boxstyle="round,pad=0.2", fc="yellow", alpha=0.3)
                )

        # Plot short entries (Short) and short exits (Cover)
        short_trades = trades_df[trades_df['Type'] == 'Short']
        plt.scatter(short_trades['Time'], short_trades['Price'], marker='v', color='purple', zorder=5, label='Short')

        cover_trades = trades_df[trades_df['Type'] == 'Cover']
        plt.scatter(cover_trades['Time'], cover_trades['Price'], marker='^', color='orange', zorder=5, label='Cover')

        for _, trade in cover_trades.iterrows():
            profit = trade['Profit']
            if isinstance(profit, pd.Series):
                profit = profit.iloc[0]
            if profit is not None and not pd.isna(profit):
                plt.annotate(
                    f"${float(profit):.2f}",
                    (trade['Time'], trade['Price']),
                    textcoords="offset points",
                    xytext=(0, 15),
                    ha='center',
                    fontsize=8,
                    color='orange',
                    bbox=dict(boxstyle="round,pad=0.2", fc="yellow", alpha=0.3)
                )

        # Calculate and display profits
        long_profit = sell_trades['Profit'].dropna().sum()
        short_profit = cover_trades['Profit'].dropna().sum()
        total_profit = long_profit + short_profit

        plt.gcf().text(
            0.02, 0.96, f"Total Profit: ${total_profit:.2f}", 
            fontsize=12, color='blue', bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7)
        )
        plt.gcf().text(
            0.02, 0.91, f"Long Profit: ${long_profit:.2f}",
            fontsize=12, color='green', bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7)
        )
        plt.gcf().text(
            0.17, 0.91, f"Short Profit: ${short_profit:.2f}",
            fontsize=12, color='purple', bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.7)
        )

    plt.show()