import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import datetime
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sammy's Portfolio Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;800&display=swap');

:root {
    --bg: #080c14;
    --surface: #0d1421;
    --surface2: #111827;
    --accent: #00ff9d;
    --accent2: #0ea5e9;
    --danger: #ff4757;
    --warning: #ffd32a;
    --text: #e2e8f0;
    --muted: #64748b;
    --border: #1e293b;
}

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

.stApp { background-color: var(--bg); }

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}

/* Metric cards */
.metric-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    margin: 8px 0;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
    background: var(--accent);
}
.metric-label {
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    font-family: 'Space Mono', monospace;
}
.metric-value {
    font-size: 28px;
    font-weight: 800;
    color: var(--text);
    font-family: 'Space Mono', monospace;
}
.metric-change-pos { color: var(--accent); font-size: 13px; }
.metric-change-neg { color: var(--danger); font-size: 13px; }

/* Stock row */
.stock-row {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 20px;
    margin: 6px 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: all 0.2s;
}
.stock-row:hover { border-color: var(--accent); }

/* Section headers */
.section-header {
    font-size: 11px;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--accent);
    font-family: 'Space Mono', monospace;
    padding: 20px 0 10px 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 16px;
}

/* Tags */
.sector-tag {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 10px;
    letter-spacing: 1px;
    text-transform: uppercase;
    font-family: 'Space Mono', monospace;
    background: rgba(0,255,157,0.1);
    color: var(--accent);
    border: 1px solid rgba(0,255,157,0.2);
}

/* Buttons */
.stButton>button {
    background: transparent;
    border: 1px solid var(--accent);
    color: var(--accent);
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    letter-spacing: 1px;
    transition: all 0.2s;
}
.stButton>button:hover {
    background: var(--accent);
    color: var(--bg);
}

/* Inputs */
.stTextInput>div>div>input,
.stNumberInput>div>div>input,
.stSelectbox>div>div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface);
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: var(--muted);
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    letter-spacing: 1px;
}
.stTabs [aria-selected="true"] {
    background: var(--accent) !important;
    color: var(--bg) !important;
}

/* Plotly charts */
.js-plotly-plot { border-radius: 12px; }

/* Hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* Title */
.main-title {
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -1px;
    background: linear-gradient(135deg, #00ff9d 0%, #0ea5e9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
}
.main-subtitle {
    color: var(--muted);
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 4px;
}

.pos { color: #00ff9d; }
.neg { color: #ff4757; }
</style>
""", unsafe_allow_html=True)

# ── Default portfolio ─────────────────────────────────────────────────────────
DEFAULT_PORTFOLIO = {
    "Semiconductor Equipment": {
        "tickers": ["ASML", "AMAT", "LRCX", "KLAC"],
        "color": "#00ff9d"
    },
    "Semiconductor Materials": {
        "tickers": ["ENTG", "APD", "LIN"],
        "color": "#0ea5e9"
    },
    "Chip Components": {
        "tickers": ["ADI", "TXN", "MRVL", "AVGO"],
        "color": "#a855f7"
    },
    "Battery Materials": {
        "tickers": ["ALB", "SQM"],
        "color": "#f97316"
    },
    "Critical Metals": {
        "tickers": ["BHP"],
        "color": "#eab308"
    }
}

SECTORS = list(DEFAULT_PORTFOLIO.keys())

# ── Session state init ────────────────────────────────────────────────────────
if "portfolio" not in st.session_state:
    st.session_state.portfolio = {
        ticker: {"sector": sector, "shares": 1.0, "avg_cost": 0.0}
        for sector, data in DEFAULT_PORTFOLIO.items()
        for ticker in data["tickers"]
    }

# ── Helpers ───────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def fetch_data(tickers, period="1y"):
    if not tickers:
        return pd.DataFrame()
    try:
        raw = yf.download(tickers, period=period, auto_adjust=True, progress=False)
        if isinstance(raw.columns, pd.MultiIndex):
            close = raw["Close"]
        else:
            close = raw[["Close"]] if "Close" in raw.columns else raw
        return close.dropna(how="all")
    except Exception as e:
        st.error(f"Data fetch error: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=300)
def fetch_current_prices(tickers):
    prices = {}
    changes = {}
    for t in tickers:
        try:
            info = yf.Ticker(t).fast_info
            prices[t] = info.last_price
            prev = info.previous_close
            changes[t] = ((info.last_price - prev) / prev * 100) if prev else 0
        except:
            prices[t] = None
            changes[t] = 0
    return prices, changes

def color_val(val, fmt="+.2f"):
    cls = "pos" if val >= 0 else "neg"
    sign = "+" if val >= 0 else ""
    return f'<span class="{cls}">{sign}{val:{fmt[1:]}}</span>'

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="section-header">⚡ Portfolio Manager</div>', unsafe_allow_html=True)

    with st.expander("➕ Add Stock", expanded=False):
        new_ticker = st.text_input("Ticker Symbol", placeholder="e.g. NVDA").upper().strip()
        new_sector = st.selectbox("Sector", SECTORS + ["Other"])
        new_shares = st.number_input("Shares", min_value=0.001, value=1.0, step=0.1)
        new_cost = st.number_input("Avg Cost ($)", min_value=0.0, value=0.0, step=0.01)
        if st.button("ADD STOCK", use_container_width=True):
            if new_ticker:
                st.session_state.portfolio[new_ticker] = {
                    "sector": new_sector,
                    "shares": new_shares,
                    "avg_cost": new_cost
                }
                st.success(f"✓ {new_ticker} added")
                st.rerun()

    with st.expander("✏️ Edit Holdings", expanded=False):
        if st.session_state.portfolio:
            edit_ticker = st.selectbox("Select Stock", list(st.session_state.portfolio.keys()))
            if edit_ticker:
                cur = st.session_state.portfolio[edit_ticker]
                e_shares = st.number_input("Shares", value=float(cur["shares"]), min_value=0.001, step=0.1, key="e_shares")
                e_cost = st.number_input("Avg Cost ($)", value=float(cur["avg_cost"]), min_value=0.0, step=0.01, key="e_cost")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("SAVE", use_container_width=True):
                        st.session_state.portfolio[edit_ticker]["shares"] = e_shares
                        st.session_state.portfolio[edit_ticker]["avg_cost"] = e_cost
                        st.success("✓ Saved")
                        st.rerun()
                with col2:
                    if st.button("REMOVE", use_container_width=True):
                        del st.session_state.portfolio[edit_ticker]
                        st.warning(f"Removed {edit_ticker}")
                        st.rerun()

    st.markdown('<div class="section-header">📋 Holdings</div>', unsafe_allow_html=True)
    sectors_in_portfolio = {}
    for ticker, info in st.session_state.portfolio.items():
        s = info["sector"]
        sectors_in_portfolio.setdefault(s, []).append(ticker)
    for sector, tickers in sectors_in_portfolio.items():
        st.markdown(f'<div class="sector-tag">{sector}</div>', unsafe_allow_html=True)
        for t in tickers:
            shares = st.session_state.portfolio[t]["shares"]
            st.markdown(f"<small style='color:#94a3b8;font-family:Space Mono,monospace;padding-left:8px'>→ {t} ({shares:.1f} sh)</small>", unsafe_allow_html=True)

    st.markdown("---")
    period = st.select_slider("Chart Period", ["1mo", "3mo", "6mo", "1y", "2y"], value="1y")
    st.markdown(f'<small style="color:#475569;font-family:Space Mono,monospace">Updated every 5 min</small>', unsafe_allow_html=True)

# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">Portfolio Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">Supply Chain · Deep Tech · Real-Time Analytics</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

tickers = list(st.session_state.portfolio.keys())

if not tickers:
    st.info("Add stocks using the sidebar to get started.")
    st.stop()

# Fetch data
with st.spinner("Fetching market data..."):
    prices, changes = fetch_current_prices(tickers)
    hist = fetch_data(tickers, period=period)
    hist_1y = fetch_data(tickers, period="1y")

# ── Portfolio value calc ──────────────────────────────────────────────────────
total_value = 0
total_cost = 0
for t in tickers:
    p = prices.get(t) or 0
    shares = st.session_state.portfolio[t]["shares"]
    cost = st.session_state.portfolio[t]["avg_cost"]
    total_value += p * shares
    total_cost += cost * shares if cost > 0 else p * shares

total_pnl = total_value - total_cost
total_pnl_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0
day_change = sum(
    (prices.get(t, 0) or 0) * st.session_state.portfolio[t]["shares"] * (changes.get(t, 0) / 100)
    for t in tickers
)

# ── KPI Row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Portfolio Value</div>
        <div class="metric-value">${total_value:,.0f}</div>
        <div class="{'metric-change-pos' if day_change>=0 else 'metric-change-neg'}">
            {'▲' if day_change>=0 else '▼'} ${abs(day_change):,.0f} today
        </div>
    </div>""", unsafe_allow_html=True)

with k2:
    pnl_cls = "metric-change-pos" if total_pnl >= 0 else "metric-change-neg"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Total P&L</div>
        <div class="metric-value">{'+'if total_pnl>=0 else ''}{total_pnl_pct:.1f}%</div>
        <div class="{pnl_cls}">{'▲' if total_pnl>=0 else '▼'} ${abs(total_pnl):,.0f}</div>
    </div>""", unsafe_allow_html=True)

with k3:
    best = max(tickers, key=lambda t: changes.get(t, 0)) if tickers else "-"
    best_val = changes.get(best, 0)
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Top Mover Today</div>
        <div class="metric-value">{best}</div>
        <div class="metric-change-pos">▲ +{best_val:.2f}%</div>
    </div>""", unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Holdings</div>
        <div class="metric-value">{len(tickers)}</div>
        <div style="color:#64748b;font-size:13px">{len(sectors_in_portfolio)} sectors</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 DASHBOARD", "📈 PERFORMANCE", "🧮 QUANT ANALYSIS", "🎲 MONTE CARLO", "🔬 DEEP ANALYSIS"
])

# ════════════════════════════════════════════════════════
# TAB 1 — DASHBOARD
# ════════════════════════════════════════════════════════
with tab1:
    c1, c2 = st.columns([3, 2])

    with c1:
        st.markdown('<div class="section-header">Live Prices</div>', unsafe_allow_html=True)
        for sector, stickers in sectors_in_portfolio.items():
            color = next((DEFAULT_PORTFOLIO[s]["color"] for s in DEFAULT_PORTFOLIO if s == sector), "#00ff9d")
            st.markdown(f'<div style="color:{color};font-family:Space Mono,monospace;font-size:11px;letter-spacing:2px;text-transform:uppercase;margin:16px 0 8px 0">{sector}</div>', unsafe_allow_html=True)
            for t in stickers:
                p = prices.get(t)
                chg = changes.get(t, 0)
                shares = st.session_state.portfolio[t]["shares"]
                val = (p or 0) * shares
                pos_color = "#00ff9d" if chg >= 0 else "#ff4757"
                arrow = "▲" if chg >= 0 else "▼"
                price_str = f"${p:,.2f}" if p else "N/A"
                st.markdown(f"""
                <div class="stock-row">
                    <div>
                        <span style="font-weight:700;font-size:16px;font-family:Space Mono,monospace">{t}</span>
                        <span style="color:#64748b;font-size:12px;margin-left:8px">{shares:.1f} sh</span>
                    </div>
                    <div style="text-align:right">
                        <div style="font-family:Space Mono,monospace;font-size:16px;font-weight:700">{price_str}</div>
                        <div style="color:{pos_color};font-size:12px;font-family:Space Mono,monospace">{arrow} {chg:+.2f}%</div>
                    </div>
                    <div style="text-align:right">
                        <div style="color:#94a3b8;font-size:11px">VALUE</div>
                        <div style="font-family:Space Mono,monospace;font-weight:700">${val:,.0f}</div>
                    </div>
                </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-header">Allocation</div>', unsafe_allow_html=True)
        alloc_data = {}
        for t in tickers:
            p = prices.get(t) or 0
            val = p * st.session_state.portfolio[t]["shares"]
            sector = st.session_state.portfolio[t]["sector"]
            alloc_data[sector] = alloc_data.get(sector, 0) + val

        if alloc_data:
            colors_map = {s: DEFAULT_PORTFOLIO.get(s, {}).get("color", "#64748b") for s in alloc_data}
            fig = go.Figure(go.Pie(
                labels=list(alloc_data.keys()),
                values=list(alloc_data.values()),
                hole=0.6,
                marker_colors=[colors_map[s] for s in alloc_data],
                textinfo="label+percent",
                textfont=dict(family="Space Mono", size=11),
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                margin=dict(t=10, b=10, l=10, r=10),
                height=320,
                annotations=[dict(text="ALLOC", x=0.5, y=0.5, font=dict(size=14, color="#64748b", family="Space Mono"), showarrow=False)]
            )
            st.plotly_chart(fig, use_container_width=True)

        # Today's movers
        st.markdown('<div class="section-header">Today\'s Movers</div>', unsafe_allow_html=True)
        sorted_chg = sorted(tickers, key=lambda t: changes.get(t, 0), reverse=True)
        for t in sorted_chg[:8]:
            chg = changes.get(t, 0)
            bar_color = "#00ff9d" if chg >= 0 else "#ff4757"
            bar_w = min(abs(chg) * 8, 100)
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:10px;margin:6px 0">
                <span style="font-family:Space Mono,monospace;font-size:12px;width:50px;color:#e2e8f0">{t}</span>
                <div style="flex:1;background:#1e293b;border-radius:4px;height:8px">
                    <div style="width:{bar_w}%;background:{bar_color};height:8px;border-radius:4px"></div>
                </div>
                <span style="font-family:Space Mono,monospace;font-size:12px;color:{bar_color};width:60px;text-align:right">{chg:+.2f}%</span>
            </div>""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════
# TAB 2 — PERFORMANCE
# ════════════════════════════════════════════════════════
with tab2:
    if not hist.empty:
        # Normalize to 100
        valid_tickers = [t for t in tickers if t in hist.columns]
        if valid_tickers:
            normalized = (hist[valid_tickers] / hist[valid_tickers].iloc[0] * 100)

            fig = go.Figure()
            sector_colors = {}
            for sector, data in DEFAULT_PORTFOLIO.items():
                for t in data["tickers"]:
                    sector_colors[t] = data["color"]

            for t in valid_tickers:
                color = sector_colors.get(t, "#64748b")
                fig.add_trace(go.Scatter(
                    x=normalized.index,
                    y=normalized[t],
                    name=t,
                    line=dict(color=color, width=1.5),
                    hovertemplate=f"<b>{t}</b><br>%{{y:.1f}}<extra></extra>"
                ))

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(13,20,33,0.8)",
                font=dict(family="Space Mono", color="#94a3b8", size=11),
                xaxis=dict(gridcolor="#1e293b", showgrid=True),
                yaxis=dict(gridcolor="#1e293b", showgrid=True, title="Indexed (100 = start)"),
                legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10)),
                height=450,
                margin=dict(t=20, b=20),
                hovermode="x unified"
            )
            st.plotly_chart(fig, use_container_width=True)

            # Returns table
            st.markdown('<div class="section-header">Returns Summary</div>', unsafe_allow_html=True)
            returns_data = []
            for t in valid_tickers:
                series = hist[t].dropna()
                if len(series) >= 2:
                    ret_total = (series.iloc[-1] / series.iloc[0] - 1) * 100
                    ret_1m = (series.iloc[-1] / series.iloc[-min(21, len(series))] - 1) * 100
                    daily_ret = series.pct_change().dropna()
                    vol = daily_ret.std() * np.sqrt(252) * 100
                    returns_data.append({
                        "Ticker": t,
                        "Sector": st.session_state.portfolio.get(t, {}).get("sector", "-"),
                        f"Period Return": f"{ret_total:+.1f}%",
                        "1M Return": f"{ret_1m:+.1f}%",
                        "Ann. Volatility": f"{vol:.1f}%",
                        "Current": f"${prices.get(t, 0):,.2f}" if prices.get(t) else "N/A"
                    })
            if returns_data:
                df_ret = pd.DataFrame(returns_data)
                st.dataframe(df_ret, use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════
# TAB 3 — QUANT ANALYSIS
# ════════════════════════════════════════════════════════
with tab3:
    if not hist_1y.empty:
        valid = [t for t in tickers if t in hist_1y.columns]

        if valid:
            daily_returns = hist_1y[valid].pct_change().dropna()

            # Fetch SPY for beta
            spy_data = fetch_data(["SPY"], period="1y")
            spy_returns = spy_data["SPY"].pct_change().dropna() if "SPY" in spy_data.columns else None

            st.markdown('<div class="section-header">Quantitative Metrics</div>', unsafe_allow_html=True)

            quant_rows = []
            for t in valid:
                if t not in daily_returns.columns:
                    continue
                r = daily_returns[t].dropna()
                if len(r) < 10:
                    continue

                ann_ret = r.mean() * 252 * 100
                ann_vol = r.std() * np.sqrt(252) * 100
                sharpe = (r.mean() / r.std() * np.sqrt(252)) if r.std() > 0 else 0

                # Max drawdown
                cum = (1 + r).cumprod()
                roll_max = cum.cummax()
                dd = (cum - roll_max) / roll_max
                max_dd = dd.min() * 100

                # Beta
                beta = None
                if spy_returns is not None:
                    common_idx = r.index.intersection(spy_returns.index)
                    if len(common_idx) > 30:
                        slope, _, _, _, _ = stats.linregress(spy_returns.loc[common_idx], r.loc[common_idx])
                        beta = slope

                # VaR 95%
                var_95 = np.percentile(r, 5) * 100

                quant_rows.append({
                    "Ticker": t,
                    "Ann. Return": f"{ann_ret:+.1f}%",
                    "Ann. Volatility": f"{ann_vol:.1f}%",
                    "Sharpe Ratio": f"{sharpe:.2f}",
                    "Max Drawdown": f"{max_dd:.1f}%",
                    "Beta": f"{beta:.2f}" if beta is not None else "N/A",
                    "VaR (95%)": f"{var_95:.2f}%"
                })

            if quant_rows:
                df_q = pd.DataFrame(quant_rows)
                st.dataframe(df_q, use_container_width=True, hide_index=True)

            # Correlation matrix
            st.markdown('<div class="section-header">Correlation Matrix</div>', unsafe_allow_html=True)
            if len(valid) > 1:
                corr = daily_returns[valid].corr()
                fig_corr = go.Figure(go.Heatmap(
                    z=corr.values,
                    x=corr.columns,
                    y=corr.index,
                    colorscale=[[0, "#ff4757"], [0.5, "#1e293b"], [1, "#00ff9d"]],
                    zmin=-1, zmax=1,
                    text=np.round(corr.values, 2),
                    texttemplate="%{text}",
                    textfont=dict(size=9, family="Space Mono"),
                ))
                fig_corr.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Space Mono", color="#94a3b8", size=10),
                    height=400,
                    margin=dict(t=10, b=10)
                )
                st.plotly_chart(fig_corr, use_container_width=True)

            # Horizontal & Vertical Analysis
            st.markdown('<div class="section-header">Horizontal Analysis (Price Trends)</div>', unsafe_allow_html=True)
            periods_map = {"1W": 5, "1M": 21, "3M": 63, "6M": 126, "1Y": 252}
            horiz_data = []
            for t in valid:
                row = {"Ticker": t}
                series = hist_1y[t].dropna()
                for label, days in periods_map.items():
                    if len(series) > days:
                        ret = (series.iloc[-1] / series.iloc[-days] - 1) * 100
                        row[label] = f"{ret:+.1f}%"
                    else:
                        row[label] = "N/A"
                horiz_data.append(row)
            if horiz_data:
                st.dataframe(pd.DataFrame(horiz_data), use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════
# TAB 4 — MONTE CARLO
# ════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">Monte Carlo Portfolio Simulation</div>', unsafe_allow_html=True)

    mc_col1, mc_col2, mc_col3 = st.columns(3)
    with mc_col1:
        n_simulations = st.select_slider("Simulations", [500, 1000, 2000, 5000], value=1000)
    with mc_col2:
        n_days = st.select_slider("Forecast Days", [30, 60, 90, 180, 252], value=252)
    with mc_col3:
        run_mc = st.button("▶ RUN SIMULATION", use_container_width=True)

    if run_mc and not hist_1y.empty:
        valid_mc = [t for t in tickers if t in hist_1y.columns]
        if valid_mc:
            with st.spinner("Running simulations..."):
                daily_ret = hist_1y[valid_mc].pct_change().dropna()

                # Portfolio weights by value
                port_vals = {t: (prices.get(t) or 0) * st.session_state.portfolio[t]["shares"] for t in valid_mc}
                total_v = sum(port_vals.values())
                weights = np.array([port_vals[t] / total_v if total_v > 0 else 1/len(valid_mc) for t in valid_mc])

                # Portfolio daily returns
                port_daily = daily_ret[valid_mc].values @ weights
                mu = np.mean(port_daily)
                sigma = np.std(port_daily)

                # Simulate
                np.random.seed(42)
                simulations = np.zeros((n_days, n_simulations))
                for i in range(n_simulations):
                    shocks = np.random.normal(mu, sigma, n_days)
                    simulations[:, i] = total_value * np.cumprod(1 + shocks)

                final_vals = simulations[-1, :]
                p5 = np.percentile(final_vals, 5)
                p25 = np.percentile(final_vals, 25)
                p50 = np.percentile(final_vals, 50)
                p75 = np.percentile(final_vals, 75)
                p95 = np.percentile(final_vals, 95)

                # Plot
                fig_mc = go.Figure()

                # Plot subset of paths
                for i in range(0, min(200, n_simulations), 1):
                    fig_mc.add_trace(go.Scatter(
                        y=simulations[:, i],
                        mode="lines",
                        line=dict(color="rgba(0,255,157,0.03)", width=1),
                        showlegend=False,
                        hoverinfo="skip"
                    ))

                # Percentile bands
                for pct, val, color, label in [
                    (p95, simulations, "#00ff9d", "95th"),
                    (p75, simulations, "#0ea5e9", "75th"),
                    (p50, simulations, "#ffffff", "Median"),
                    (p25, simulations, "#f97316", "25th"),
                    (p5, simulations, "#ff4757", "5th"),
                ]:
                    idx = np.argmin(np.abs(simulations[-1, :] - pct))
                    fig_mc.add_trace(go.Scatter(
                        y=simulations[:, idx],
                        mode="lines",
                        line=dict(color=color, width=2),
                        name=f"{label}: ${pct:,.0f}"
                    ))

                fig_mc.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(13,20,33,0.8)",
                    font=dict(family="Space Mono", color="#94a3b8", size=11),
                    xaxis=dict(gridcolor="#1e293b", title=f"Days (out of {n_days})"),
                    yaxis=dict(gridcolor="#1e293b", title="Portfolio Value ($)", tickprefix="$", tickformat=",.0f"),
                    height=420,
                    margin=dict(t=20, b=20),
                    legend=dict(bgcolor="rgba(0,0,0,0)")
                )
                st.plotly_chart(fig_mc, use_container_width=True)

                # Summary
                r1, r2, r3, r4, r5 = st.columns(5)
                for col, label, val, color in [
                    (r1, "Bear (5th)", p5, "#ff4757"),
                    (r2, "Below Avg (25th)", p25, "#f97316"),
                    (r3, "Median", p50, "#ffffff"),
                    (r4, "Above Avg (75th)", p75, "#0ea5e9"),
                    (r5, "Bull (95th)", p95, "#00ff9d"),
                ]:
                    chg = (val - total_value) / total_value * 100
                    col.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">{label}</div>
                        <div style="font-size:20px;font-weight:800;color:{color};font-family:Space Mono,monospace">${val:,.0f}</div>
                        <div style="color:{color};font-size:12px;font-family:Space Mono,monospace">{chg:+.1f}%</div>
                    </div>""", unsafe_allow_html=True)

                # Histogram
                fig_hist = go.Figure(go.Histogram(
                    x=final_vals,
                    nbinsx=50,
                    marker_color="#00ff9d",
                    opacity=0.7,
                ))
                fig_hist.add_vline(x=total_value, line_color="#ffffff", line_dash="dash", annotation_text="Current")
                fig_hist.add_vline(x=p5, line_color="#ff4757", line_dash="dot", annotation_text="5th %ile")
                fig_hist.add_vline(x=p95, line_color="#00ff9d", line_dash="dot", annotation_text="95th %ile")
                fig_hist.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(13,20,33,0.8)",
                    font=dict(family="Space Mono", color="#94a3b8", size=11),
                    xaxis=dict(gridcolor="#1e293b", title="Final Portfolio Value", tickprefix="$", tickformat=",.0f"),
                    yaxis=dict(gridcolor="#1e293b", title="Frequency"),
                    height=280,
                    margin=dict(t=10, b=10),
                    title=dict(text=f"Distribution of {n_simulations:,} Simulated Outcomes", font=dict(size=13))
                )
                st.plotly_chart(fig_hist, use_container_width=True)
    else:
        st.markdown("""
        <div style="text-align:center;padding:60px;color:#475569">
            <div style="font-size:48px">🎲</div>
            <div style="font-family:Space Mono,monospace;font-size:13px;letter-spacing:2px;margin-top:16px">
                Configure parameters above and click RUN SIMULATION
            </div>
        </div>""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════
# TAB 5 — DEEP ANALYSIS
# ════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">Individual Stock Deep Dive</div>', unsafe_allow_html=True)

    selected = st.selectbox("Select Stock to Analyze", tickers)

    if selected and not hist.empty and selected in hist.columns:
        s_data = hist[selected].dropna()
        s_info = {}
        try:
            s_info = yf.Ticker(selected).info
        except:
            pass

        i1, i2, i3 = st.columns(3)
        with i1:
            mkt_cap = s_info.get("marketCap", 0)
            cap_str = f"${mkt_cap/1e9:.1f}B" if mkt_cap > 1e9 else f"${mkt_cap/1e6:.0f}M" if mkt_cap else "N/A"
            st.markdown(f'<div class="metric-card"><div class="metric-label">Market Cap</div><div class="metric-value" style="font-size:22px">{cap_str}</div></div>', unsafe_allow_html=True)
        with i2:
            pe = s_info.get("trailingPE", None)
            pe_str = f"{pe:.1f}x" if pe else "N/A"
            st.markdown(f'<div class="metric-card"><div class="metric-label">P/E Ratio</div><div class="metric-value" style="font-size:22px">{pe_str}</div></div>', unsafe_allow_html=True)
        with i3:
            week52_high = s_info.get("fiftyTwoWeekHigh", None)
            week52_low = s_info.get("fiftyTwoWeekLow", None)
            range_str = f"${week52_low:.0f} – ${week52_high:.0f}" if week52_high and week52_low else "N/A"
            st.markdown(f'<div class="metric-card"><div class="metric-label">52-Week Range</div><div class="metric-value" style="font-size:18px">{range_str}</div></div>', unsafe_allow_html=True)

        # Candlestick-style price chart with volume
        try:
            ohlcv = yf.Ticker(selected).history(period=period)
            if not ohlcv.empty:
                fig_candle = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.02)
                fig_candle.add_trace(go.Candlestick(
                    x=ohlcv.index,
                    open=ohlcv["Open"], high=ohlcv["High"],
                    low=ohlcv["Low"], close=ohlcv["Close"],
                    increasing_line_color="#00ff9d",
                    decreasing_line_color="#ff4757",
                    name=selected
                ), row=1, col=1)
                vol_colors = ["#00ff9d" if c >= o else "#ff4757" for c, o in zip(ohlcv["Close"], ohlcv["Open"])]
                fig_candle.add_trace(go.Bar(
                    x=ohlcv.index, y=ohlcv["Volume"],
                    marker_color=vol_colors, opacity=0.7, name="Volume"
                ), row=2, col=1)
                fig_candle.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(13,20,33,0.8)",
                    font=dict(family="Space Mono", color="#94a3b8", size=10),
                    xaxis2=dict(gridcolor="#1e293b"),
                    yaxis=dict(gridcolor="#1e293b"),
                    yaxis2=dict(gridcolor="#1e293b"),
                    height=480,
                    margin=dict(t=20, b=20),
                    showlegend=False,
                    xaxis_rangeslider_visible=False
                )
                st.plotly_chart(fig_candle, use_container_width=True)
        except Exception as e:
            st.line_chart(s_data)

        # Vertical analysis — price levels
        st.markdown('<div class="section-header">Vertical Analysis — Price Levels</div>', unsafe_allow_html=True)
        cur_price = prices.get(selected, s_data.iloc[-1])
        if cur_price:
            ma_20 = s_data.rolling(20).mean().iloc[-1]
            ma_50 = s_data.rolling(50).mean().iloc[-1]
            ma_200 = s_data.rolling(200).mean().iloc[-1] if len(s_data) >= 200 else None

            levels = [
                ("Current Price", cur_price, "#ffffff"),
                ("MA 20", ma_20, "#0ea5e9"),
                ("MA 50", ma_50, "#a855f7"),
            ]
            if ma_200:
                levels.append(("MA 200", ma_200, "#f97316"))

            for name, val, color in levels:
                diff = (cur_price - val) / val * 100 if val else 0
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;padding:10px 16px;background:#0d1421;border-radius:8px;margin:4px 0;border:1px solid #1e293b">
                    <span style="font-family:Space Mono,monospace;font-size:12px;color:#94a3b8">{name}</span>
                    <span style="font-family:Space Mono,monospace;font-size:14px;color:{color};font-weight:700">${val:,.2f}</span>
                    <span style="font-family:Space Mono,monospace;font-size:12px;color:{'#00ff9d' if diff>=0 else '#ff4757'}">{diff:+.1f}% vs current</span>
                </div>""", unsafe_allow_html=True)

        # Summary from yfinance
        summary = s_info.get("longBusinessSummary", "")
        if summary:
            st.markdown('<div class="section-header">About</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="color:#94a3b8;font-size:13px;line-height:1.7;padding:16px;background:#0d1421;border-radius:10px;border:1px solid #1e293b">{summary[:600]}...</div>', unsafe_allow_html=True)
