import pandas as pd

# Load your trade log
file_path = "trade_log.xlsx"  # update path if needed
df = pd.read_excel(file_path, sheet_name="Trades")

# Separate wins and losses
wins = df[df["PnL (USD)"] > 0]
losses = df[df["PnL (USD)"] <= 0]

def indicator_summary(df):
    return {
        "RSI mean": df["Entry RSI"].mean(),
        "RSI median": df["Entry RSI"].median(),
        "RSI < 30 (%)": (df["Entry RSI"] < 30).mean() * 100,
        "RSI > 70 (%)": (df["Entry RSI"] > 70).mean() * 100,

        "MACD mean": df["Entry MACD"].mean(),
        "MACD > Signal (%)": (df["Entry MACD"] > df["Entry MACD Signal"]).mean() * 100,

        "Price above VWAP (%)": (df["Entry Price"] > df["Entry VWAP"]).mean() * 100,

        "EMA9 > EMA21 (%)": (df["Entry EMA9"] > df["Entry EMA21"]).mean() * 100,

        "Volume mean": df["Entry Volume"].mean(),
    }

summary_wins = indicator_summary(wins)
summary_losses = indicator_summary(losses)

print("\n📈 Winning Trades Indicators")
for k, v in summary_wins.items():
    print(f"{k}: {v:.2f}")

print("\n📉 Losing Trades Indicators")
for k, v in summary_losses.items():
    print(f"{k}: {v:.2f}")

comparison = pd.DataFrame({
    "Wins": summary_wins,
    "Losses": summary_losses
})
print("\n🔍 Comparison:\n", comparison)