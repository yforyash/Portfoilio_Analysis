import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
import seaborn as sns

print("=== Professional Portfolio Analysis Tool ===\n")

# User Inputs
tickers_input = input("Enter stock tickers (comma separated): ")
tickers = [t.strip().upper() for t in tickers_input.split(",")]

weights_input = input("Enter weights (comma separated, sum=1): ")
weights = [float(w.strip()) for w in weights_input.split(",")]

# Validate weights
if round(sum(weights), 2) != 1.0:
    print("\n❌ Error: Weights must sum to 1.")
    exit()

# Download stock data
print("\nDownloading stock data...\n")

raw = yf.download(
    tickers,
    period="2y",
    auto_adjust=True,
    progress=False,
    group_by='ticker'
)

# Extract Close prices
if len(tickers) == 1:
    data = raw[['Close']].rename(columns={'Close': tickers[0]})
else:
    data = pd.DataFrame()

    for ticker in tickers:
        data[ticker] = raw[ticker]['Close']

# Calculate daily returns
returns = data.pct_change().dropna()

print(f"✅ Data downloaded for {len(tickers)} stocks.")

# Portfolio Calculations
portfolio_returns = returns.dot(weights)

portfolio_return = portfolio_returns.mean() * 252
portfolio_vol = portfolio_returns.std() * np.sqrt(252)

sharpe_ratio = (
    portfolio_return / portfolio_vol
    if portfolio_vol != 0 else 0
)

# Correlation Matrix
correlation_matrix = returns.corr()

# Portfolio Statistics Table
stats_df = pd.DataFrame({
    "Metric": [
        "Annual Return",
        "Annual Volatility",
        "Sharpe Ratio"
    ],
    "Value": [
        f"{portfolio_return:.2%}",
        f"{portfolio_vol:.2%}",
        f"{sharpe_ratio:.2f}"
    ]
})

# Display Results
print("\n========== Portfolio Statistics ==========\n")

print(f"Portfolio Annual Return : {portfolio_return:.2%}")
print(f"Portfolio Risk (Vol)    : {portfolio_vol:.2%}")
print(f"Sharpe Ratio            : {sharpe_ratio:.2f}")

print("\n========== Correlation Matrix ==========\n")
print(correlation_matrix)

# Save Excel Report
with pd.ExcelWriter("portfolio_report.xlsx") as writer:
    stats_df.to_excel(writer, sheet_name="Statistics", index=False)
    correlation_matrix.to_excel(writer, sheet_name="Correlation")

print("\n✅ Excel report saved as 'portfolio_report.xlsx'")

# Optional Correlation Heatmap
plt.figure(figsize=(8, 6))
sns.heatmap(correlation_matrix, annot=True, cmap="coolwarm")
plt.title("Portfolio Correlation Matrix")
plt.tight_layout()
plt.show()

print("\n✅ Professional Portfolio Analysis Completed Successfully!")