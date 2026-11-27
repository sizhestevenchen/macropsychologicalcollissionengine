import yfinance as yf
import pandas as pd
import numpy as np
import warnings

# Suppress warnings for clean output
warnings.filterwarnings("ignore")

# --- 1. THE WATCHLIST ---
# The most liquid, explosive stocks in the market
tickers = ['NVDA', 'TSLA', 'AAPL', 'AMD', 'MSFT', 'AMZN', 'GOOG']

print(f"--- INITIATING UNIVERSAL TENSION SCANNER (Scanning {len(tickers)} Assets) ---")
print("Searching for High-Probability Volatility Events...\n")

print(f"{'TICKER':<10} {'PRICE':<10} {'TENSION (Psi)':<15} {'STATUS':<20}")
print("-" * 60)

for symbol in tickers:
    try:
        # A. Fetch Live Data (1 Year is enough for recent context)
        stock = yf.Ticker(symbol)
        df = stock.history(period="1y")
        
        if df.empty:
            continue

        # B. Calculate Analyst Uncertainty (The "Steering Wheel")
        # If data is missing, we assume a baseline uncertainty
        try:
            info = stock.info
            targets = [info.get('targetLowPrice'), info.get('targetMeanPrice'), info.get('targetHighPrice')]
            targets = [t for t in targets if t is not None] # Filter None
            if len(targets) > 1:
                uncertainty = np.std(targets)
            else:
                uncertainty = df['Close'].mean() * 0.05 # Default to 5% estimation
        except:
            uncertainty = df['Close'].mean() * 0.05

        # C. Calculate Crowd Velocity (The "Engine Speed")
        # We use Volume Z-Score
        df['Vol_Mean'] = df['Volume'].rolling(20).mean()
        df['Vol_Std'] = df['Volume'].rolling(20).std()
        
        # Current (Most Recent) Values
        current_vol = df['Volume'].iloc[-1]
        vol_mean = df['Vol_Mean'].iloc[-1]
        vol_std = df['Vol_Std'].iloc[-1]
        
        if vol_std == 0: velocity = 0
        else: velocity = (current_vol - vol_mean) / vol_std
        
        # D. THE TENSION FORMULA (Psi)
        # Tension = Velocity * Uncertainty
        # We create a normalized score (0-100 scale for readability)
        raw_tension = velocity * uncertainty
        
        # To make it readable, we normalize against the stock's own history
        df['Raw_Tension'] = ((df['Volume'] - df['Vol_Mean']) / df['Vol_Std']) * uncertainty
        tension_mean = df['Raw_Tension'].mean()
        tension_std = df['Raw_Tension'].std()
        
        current_psi = (raw_tension - tension_mean) / tension_std
        
        # E. The Verdict
        price = df['Close'].iloc[-1]
        
        if current_psi > 2.0:
            status = ">>> COLLISION <<<" # > 2 Sigma
        elif current_psi > 1.5:
            status = "WARNING (High)"   # > 1.5 Sigma
        elif current_psi < -1.0:
            status = "Asleep (Low Vol)"
        else:
            status = "Normal"

        print(f"{symbol:<10} ${price:<9.2f} {current_psi:<15.2f} {status:<20}")

    except Exception as e:
        print(f"{symbol:<10} ERROR: {e}")

print("-" * 60)
print("SCAN COMPLETE. Stocks marked '>>> COLLISION <<<' are primed for a massive move.")