# 📈 Sammy's Portfolio Intelligence

A professional-grade stock portfolio tracker with real-time data, quant analysis, and Monte Carlo simulation.

## Features
- ✅ Real-time stock prices (updates every 5 min)
- ✅ Add / remove stocks anytime
- ✅ Portfolio performance dashboard
- ✅ Quantitative metrics (Sharpe, Beta, VaR, Volatility)
- ✅ Correlation matrix
- ✅ Horizontal & Vertical analysis
- ✅ Monte Carlo stress testing
- ✅ Candlestick charts with volume
- ✅ Sector allocation breakdown

## Setup & Deploy (Free)

### Step 1 — Push to GitHub
1. Go to github.com → New Repository → Name it `portfolio-tracker`
2. Upload both files: `app.py` and `requirements.txt`

### Step 2 — Deploy on Streamlit Cloud
1. Go to share.streamlit.io
2. Sign in with your GitHub account
3. Click "New app"
4. Select your `portfolio-tracker` repo
5. Set main file path to `app.py`
6. Click Deploy!

Your app will be live at:
`https://[your-username]-portfolio-tracker-app-[hash].streamlit.app`

## How to Use
- **Add stocks**: Use the sidebar → "Add Stock"
- **Remove stocks**: Sidebar → "Edit Holdings" → select stock → Remove
- **Set your shares + avg cost**: Edit Holdings section
- **Run Monte Carlo**: Go to Monte Carlo tab → configure → Run Simulation
- **Deep dive**: Deep Analysis tab → select any stock

## Notes on Foreign Stocks
Tokyo Electron (6857.T), Shin-Etsu (4063.T), SUMCO (3436.T), 
Panasonic (6752.T), LG Energy (373220.KS), CATL (300750.SZ)
Use these ticker formats in yfinance for foreign stocks.
