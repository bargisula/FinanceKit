# app_v20_enhanced.py
# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from datetime import datetime, timezone
import seaborn as sns

try:
    from font_config import setup_chinese_fonts
    setup_chinese_fonts()
except:
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False





st.set_page_config(page_title="投資組合最佳化與風險模擬 v20 Enhanced", layout="wide")

# =========================
# 工具函式：資料抓取 (含快取 + 容錯)
# =========================
@st.cache_data(show_spinner=False, ttl=60*60*12, persist=True)
def fetch_prices_cached(tickers, start, end, interval="1d"):
    """
    從 yfinance 下載價格資料（優先使用 Adj Close，缺時回退 Close）
    回傳:
        prices: DataFrame (各標的收盤價)
        fetched_at_utc: 最後抓取時間 (UTC)
    """
    if isinstance(tickers, (list, tuple, set)):
        tickers = list(tickers)
    else:
        tickers = [tickers]

    raw = yf.download(
        tickers,
        start=start,
        end=end,
        interval=interval,
        auto_adjust=False,
        progress=False,
        group_by="column",
        threads=True,
    )

    # 統一取出價格面板 (兼容單/多標的 & MultiIndex/單層欄位)
    def _extract_price_panel(df):
        if isinstance(df.columns, pd.MultiIndex):
            # MultiIndex: level 0 可能有 'Adj Close' 或 'Close'
            avail_lv0 = list(set(df.columns.get_level_values(0)))
            if "Adj Close" in avail_lv0:
                px = df.xs("Adj Close", level=0, axis=1)
            elif "Close" in avail_lv0:
                px = df.xs("Close", level=0, axis=1)
            else:
                raise ValueError("下載到的欄位沒有 'Adj Close' 或 'Close'")
            px = px.copy()
            px.columns = [str(c) for c in px.columns]  # 轉成純字串欄名
        else:
            # 單層欄位 (單一 ticker 時常見)
            cols = [c.lower() for c in df.columns]
            if "adj close" in cols:
                px = df.loc[:, df.columns[cols.index("adj close")]].to_frame()
            elif "close" in cols:
                px = df.loc[:, df.columns[cols.index("close")]].to_frame()
            else:
                raise ValueError("下載到的欄位沒有 'Adj Close' 或 'Close'")
            px.columns = [tickers[0]]
        return px

    prices = _extract_price_panel(raw)
    prices = prices.dropna(how="all").ffill().dropna(how="any")  # 盡量補齊，最後仍缺則剔除
    fetched_at_utc = datetime.now(timezone.utc)
    return prices, fetched_at_utc


def clear_cache_and_rerun():
    st.cache_data.clear()
    try:
        st.rerun()
    except Exception:
        st.experimental_rerun()  # 舊版相容


# =========================
# 蒙地卡羅模擬函式
# =========================
def monte_carlo_simulation(weights, mean_returns, cov_matrix, initial_amount, years, n_simulations=10000):
    """
    執行蒙地卡羅模擬
    
    參數:
    - weights: 投資組合權重
    - mean_returns: 年化平均報酬率
    - cov_matrix: 年化共變異矩陣
    - initial_amount: 初始投資金額
    - years: 投資年數
    - n_simulations: 模擬次數
    
    回傳:
    - final_values: 期末價值陣列
    - paths: 完整路徑矩陣 (可選)
    """
    portfolio_mean = np.dot(weights, mean_returns)
    portfolio_var = np.dot(weights.T, np.dot(cov_matrix, weights))
    portfolio_std = np.sqrt(portfolio_var)
    
    # 假設報酬率服從常態分布
    annual_returns = np.random.normal(portfolio_mean, portfolio_std, (n_simulations, years))
    
    # 計算累積報酬
    cumulative_returns = np.cumprod(1 + annual_returns, axis=1)
    
    # 期末價值
    final_values = initial_amount * cumulative_returns[:, -1]
    
    # 完整路徑（包含初始值）
    paths = np.zeros((n_simulations, years + 1))
    paths[:, 0] = initial_amount
    paths[:, 1:] = initial_amount * cumulative_returns
    
    return final_values, paths


# =========================
# 期末目標計算函式
# =========================
def calculate_required_return(initial_amount, target_amount, years):
    """計算達成目標所需的年化報酬率"""
    if initial_amount <= 0 or target_amount <= 0 or years <= 0:
        return 0
    return (target_amount / initial_amount) ** (1/years) - 1


# =========================
# 側邊欄：輸入參數
# =========================
st.sidebar.header("⚙️ 模擬參數")

# 基本投資參數
initial_investment = st.sidebar.number_input("投資金額 (NT$)", value=1_000_000, step=10_000)
investment_years = st.sidebar.slider("投資期間 (年)", 3, 40, 10)
risk_free_rate = st.sidebar.number_input("無風險利率 (年化, %)", value=0.2, step=0.1) / 100.0

# 期末目標設定
st.sidebar.subheader("🎯 期末目標設定")
enable_target = st.sidebar.checkbox("設定期末目標金額", value=True)
target_amount = initial_investment * 1.5
required_return = 0.0
if enable_target:
    target_amount = st.sidebar.number_input(
        "期末目標金額 (NT$)", 
        value=int(initial_investment * 1.5),
        step=50_000
    )
    required_return = calculate_required_return(initial_investment, target_amount, investment_years)
    st.sidebar.info(f"達成目標需要年化報酬率: {required_return:.2%}")

# 蒙地卡羅模擬參數
st.sidebar.subheader("🎲 蒙地卡羅模擬")
n_simulations = st.sidebar.slider("模擬次數", 1000, 50000, 10000, step=1000)
confidence_level = st.sidebar.slider("信賴區間 (%)", 80, 99, 95)

asset_mode = st.sidebar.radio("🎯 資產選擇模式", ["手動選擇", "系統自動挑選"], index=0)

st.sidebar.subheader("📊 歷史資料設定（yfinance）")
start_date = st.sidebar.date_input("資料起始日", pd.to_datetime("2018-01-01"))
end_date = st.sidebar.date_input("資料結束日", pd.to_datetime("today"))

interval = st.sidebar.selectbox(
    "取樣頻率",
    options=[("日線", "1d"), ("週線", "1wk"), ("月線", "1mo")],
    index=0,
    format_func=lambda x: x[0],
)[1]

# 可手動選，也可交給系統（這裡提供常用 ETF + 台股代碼）
universe_default = ["QQQ", "SPY", "VTI", "VEA", "LQD", "TLT", "IEF", "BND", "0050.TW", "0056.TW"]
if asset_mode == "手動選擇":
    tickers = st.sidebar.multiselect("選擇投資標的 (至少 1 個)", universe_default, default=["QQQ", "SPY", "LQD"])
else:
    topN = st.sidebar.slider("系統自動挑選標的數量（依夏普/報酬）", 2, min(8, len(universe_default)), 4)
    tickers = universe_default[:]  # 先抓全市場，稍後再挑

# 檢查是否有選擇投資標的
if not tickers:
    st.error("請至少選擇一個投資標的")
    st.stop()

# 🔄 重新抓取（清快取）
if st.sidebar.button("🔄 重新抓取最新資料（清快取）", use_container_width=True):
    clear_cache_and_rerun()

st.sidebar.caption("提示：系統對下載資料做 12 小時快取；若擔心過期，請按上方按鈕刷新。")

# =========================
# 主區域：標題
# =========================
st.title("✅ 投資組合最佳化與風險模擬 v20 Enhanced")
st.write("此版本新增：**期末目標計算、蒙地卡羅模擬、風險分析、成功機率評估**")

# =========================
# 歷史資料下載（可快取 + 可刷新）
# =========================
try:
    prices, fetched_at_utc = fetch_prices_cached(tickers, start_date, end_date, interval)

    # 若是自動挑選：先算夏普 / 報酬 的排名後再縮減到 topN
    if asset_mode == "系統自動挑選":
        rets_tmp = prices.pct_change().dropna()
        mean_ann = rets_tmp.mean() * 252
        vol_ann = rets_tmp.std() * np.sqrt(252)
        sharpe = (mean_ann - risk_free_rate) / vol_ann.replace(0, np.nan)
        # 綜合分數：70% Sharpe + 30% 報酬
        score = 0.7 * sharpe.rank(ascending=False) + 0.3 * mean_ann.rank(ascending=False)
        picked = score.sort_values(ascending=True).index[:topN].tolist()
        prices = prices[picked]

    returns = prices.pct_change().dropna()
    last_info = f"資料期間：{prices.index.min().date()} → {prices.index.max().date()} ｜ 最新抓取(UTC)：{fetched_at_utc.strftime('%Y-%m-%d %H:%M:%S')}"

    st.success(f"歷史資料下載成功 ✅  {last_info}")

    # 下載 CSV 檔：價格 + 報酬率
    export_df = prices.copy()
    for t in prices.columns:
        export_df[f"{t}_ret"] = returns[t]
    csv_bytes = export_df.to_csv(index=True).encode("utf-8")
    st.download_button("⬇️ 下載歷史價格 & 報酬率資料（CSV）", csv_bytes, file_name="historical_data.csv", mime="text/csv")

except Exception as e:
    st.error(f"下載或處理歷史資料失敗：{e}")
    st.stop()

# =========================
# 報酬矩陣（年化平均、年化風險、相關/共變異）
# =========================
mean_returns_ann = returns.mean() * (252 if interval == "1d" else 52 if interval == "1wk" else 12)
cov_matrix_ann = returns.cov() * (252 if interval == "1d" else 52 if interval == "1wk" else 12)

with st.expander("📐 報酬矩陣 / 統計（年化）", expanded=False):
    stat = pd.DataFrame({
        "年化報酬率": mean_returns_ann,
        "年化波動": returns.std() * np.sqrt(252 if interval == "1d" else 52 if interval == "1wk" else 12),
        "夏普比": (mean_returns_ann - risk_free_rate) /
                 (returns.std() * np.sqrt(252 if interval == "1d" else 52 if interval == "1wk" else 12)).replace(0, np.nan)
    }).sort_values("夏普比", ascending=False)
    st.dataframe(stat.style.format("{:.2%}"))

    st.write("相關係數矩陣")
    fig_corr, ax_corr = plt.subplots(figsize=(8, 6))
    corr_matrix = returns.corr()
    im = ax_corr.imshow(corr_matrix.values, vmin=-1, vmax=1, cmap='RdYlBu_r')
    ax_corr.set_xticks(range(len(prices.columns)))
    ax_corr.set_yticks(range(len(prices.columns)))
    ax_corr.set_xticklabels(prices.columns, rotation=45, ha="right")
    ax_corr.set_yticklabels(prices.columns)
    
    # 在每個格子中顯示相關係數值
    for i in range(len(prices.columns)):
        for j in range(len(prices.columns)):
            ax_corr.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}', 
                        ha='center', va='center', color='black' if abs(corr_matrix.iloc[i, j]) < 0.5 else 'white')
    
    fig_corr.colorbar(im)
    fig_corr.tight_layout()
    st.pyplot(fig_corr)

# =========================
# 最佳化（多種策略）
# =========================
def portfolio_perf(w, mu, cov, rf):
    w = np.array(w)
    r = float(np.dot(w, mu))
    v = float(np.sqrt(w @ cov @ w))
    s = (r - rf) / (v if v > 0 else np.nan)
    return r, v, s

def neg_sharpe(w, mu, cov, rf):
    return -portfolio_perf(w, mu, cov, rf)[2]

def portfolio_variance(w, cov):
    return float(w @ cov @ w)

# 基本約束條件
cons_basic = ({"type": "eq", "fun": lambda w: np.sum(w) - 1.0},)
bnds = tuple((0.0, 1.0) for _ in range(len(prices.columns)))
w0 = np.repeat(1.0 / len(prices.columns), len(prices.columns))

# 策略1：最大夏普比率（原有邏輯）
opt_res_sharpe = minimize(neg_sharpe, w0, args=(mean_returns_ann.values, cov_matrix_ann.values, risk_free_rate),
                         method="SLSQP", bounds=bnds, constraints=cons_basic)
opt_w_sharpe = np.clip(opt_res_sharpe.x, 0, 1)
opt_w_sharpe = opt_w_sharpe / opt_w_sharpe.sum()
opt_r_sharpe, opt_v_sharpe, opt_s_sharpe = portfolio_perf(opt_w_sharpe, mean_returns_ann.values, cov_matrix_ann.values, risk_free_rate)

# 策略2：目標導向（如果有設定目標且合理）
target_portfolio = None
if enable_target and required_return > 0 and required_return <= max(mean_returns_ann):
    # 最小化風險，同時達到目標報酬
    cons_target = [
        {"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        {"type": "ineq", "fun": lambda w: np.dot(w, mean_returns_ann.values) - required_return}
    ]
    
    try:
        opt_res_target = minimize(portfolio_variance, w0, args=(cov_matrix_ann.values,),
                                 method="SLSQP", bounds=bnds, constraints=cons_target)
        if opt_res_target.success:
            opt_w_target = np.clip(opt_res_target.x, 0, 1)
            opt_w_target = opt_w_target / opt_w_target.sum()
            opt_r_target, opt_v_target, opt_s_target = portfolio_perf(opt_w_target, mean_returns_ann.values, cov_matrix_ann.values, risk_free_rate)
            target_portfolio = {
                'weights': opt_w_target,
                'return': opt_r_target,
                'risk': opt_v_target,
                'sharpe': opt_s_target
            }
    except:
        pass

# 策略3：保守型（最小化風險）
opt_res_conservative = minimize(portfolio_variance, w0, args=(cov_matrix_ann.values,),
                               method="SLSQP", bounds=bnds, constraints=cons_basic)
opt_w_conservative = np.clip(opt_res_conservative.x, 0, 1)
opt_w_conservative = opt_w_conservative / opt_w_conservative.sum()
opt_r_conservative, opt_v_conservative, opt_s_conservative = portfolio_perf(opt_w_conservative, mean_returns_ann.values, cov_matrix_ann.values, risk_free_rate)

st.subheader("📊 投資組合策略比較")

# 創建策略比較表
strategies_data = {
    "最大夏普策略": [f"{opt_r_sharpe:.2%}", f"{opt_v_sharpe:.2%}", f"{opt_s_sharpe:.3f}"],
    "最低風險策略": [f"{opt_r_conservative:.2%}", f"{opt_v_conservative:.2%}", f"{opt_s_conservative:.3f}"]
}

if target_portfolio:
    strategies_data["目標導向策略"] = [f"{target_portfolio['return']:.2%}", 
                                    f"{target_portfolio['risk']:.2%}", 
                                    f"{target_portfolio['sharpe']:.3f}"]

comparison_df = pd.DataFrame(strategies_data, index=["預期年化報酬率", "預期年化風險", "夏普比率"])
st.dataframe(comparison_df, use_container_width=True)

# 策略選擇建議
st.subheader("💡 策略選擇建議")

selected_strategy = "sharpe"  # 預設值
opt_w = opt_w_sharpe
opt_r, opt_v, opt_s = opt_r_sharpe, opt_v_sharpe, opt_s_sharpe

if enable_target:
    if required_return <= opt_r_conservative:
        st.success(f"✅ **建議選擇「最低風險策略」**")
        st.write(f"您的目標報酬率 {required_return:.2%} 很保守，最低風險策略預期報酬 {opt_r_conservative:.2%} 就能達成，且風險最小。")
        selected_strategy = "conservative"
        opt_w = opt_w_conservative
        opt_r, opt_v, opt_s = opt_r_conservative, opt_v_conservative, opt_s_conservative
    elif target_portfolio and required_return <= target_portfolio['return'] * 1.05:  # 允許5%誤差
        st.success(f"✅ **建議選擇「目標導向策略」**")
        st.write(f"目標導向策略預期報酬 {target_portfolio['return']:.2%}，接近您的目標 {required_return:.2%}，風險相對適中。")
        selected_strategy = "target"
        opt_w = target_portfolio['weights']
        opt_r, opt_v, opt_s = target_portfolio['return'], target_portfolio['risk'], target_portfolio['sharpe']
    else:
        st.warning(f"⚠️ **您的目標需要較高風險**")
        st.write(f"目標報酬率 {required_return:.2%} 較高，建議考慮最大夏普策略，但請注意風險。")
        selected_strategy = "sharpe"
        opt_w = opt_w_sharpe
        opt_r, opt_v, opt_s = opt_r_sharpe, opt_v_sharpe, opt_s_sharpe
else:
    st.info("💡 由於未設定目標，顯示最大夏普策略。建議您設定期末目標以獲得更適合的建議。")
    selected_strategy = "sharpe"
    opt_w = opt_w_sharpe
    opt_r, opt_v, opt_s = opt_r_sharpe, opt_v_sharpe, opt_s_sharpe

# 顯示選中策略的詳細資訊
strategy_names = {
    "conservative": "最低風險策略",
    "target": "目標導向策略", 
    "sharpe": "最大夏普策略"
}

st.subheader(f"🏆 推薦策略：{strategy_names[selected_strategy]}")

# 顯示基本指標
c1, c2, c3 = st.columns(3)
c1.metric("預期年化報酬率", f"{opt_r:.2%}")
c2.metric("預期年化風險", f"{opt_v:.2%}")
c3.metric("夏普比率", f"{opt_s:.3f}")

alloc_df = pd.DataFrame({"ETF": prices.columns, "配置權重": opt_w})
st.dataframe(alloc_df.style.format({"配置權重": "{:.2%}"}), use_container_width=True)

# 三個策略的配置比較圖
if len(strategies_data) > 1:
    fig_strategies, axes = plt.subplots(1, len(strategies_data), figsize=(15, 5))
    if len(strategies_data) == 1:
        axes = [axes]

    strategy_weights = [opt_w_sharpe, opt_w_conservative]
    strategy_titles = ["最大夏普策略", "最低風險策略"]

    if target_portfolio:
        strategy_weights.append(target_portfolio['weights'])
        strategy_titles.append("目標導向策略")

    colors = plt.cm.Set3(np.linspace(0, 1, len(prices.columns)))

    for i, (weights, title) in enumerate(zip(strategy_weights, strategy_titles)):
        if i < len(axes):
            wedges, texts, autotexts = axes[i].pie(weights, labels=prices.columns, autopct="%1.1f%%", 
                                                  startangle=90, colors=colors)
            axes[i].set_title(title, fontsize=12, fontweight='bold')
            
            # 美化文字
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(8)

    fig_strategies.tight_layout()
    st.pyplot(fig_strategies)

# =========================
# 蒙地卡羅模擬 - 專業理專版
# =========================
st.subheader("🎲 蒙地卡羅模擬 - 投資成果預測與風險分析")

st.markdown("""
**蒙地卡羅模擬說明：**
透過電腦模擬技術，基於歷史數據的統計特性，產生數萬種可能的投資情境，
幫助您了解投資組合在不同市場環境下的表現分布，以及達成目標的機率。
""")

with st.spinner(f"正在執行 {n_simulations:,} 次蒙地卡羅模擬，請稍候..."):
    final_values, simulation_paths = monte_carlo_simulation(
        opt_w, mean_returns_ann.values, cov_matrix_ann.values, 
        initial_investment, investment_years, n_simulations
    )

# 計算詳細統計指標
percentile_low = (100 - confidence_level) / 2
percentile_high = 100 - percentile_low

# === 投資成果預測表 ===
st.write("### 📊 投資成果預測統計表")

# 創建更專業的統計表格
results_df = pd.DataFrame({
    '情境': ['最佳情境', f'{percentile_high:.0f}%分位數\n(樂觀)', '平均預期', '中位數', f'{percentile_low:.0f}%分位數\n(悲觀)', '最差情境'],
    '期末價值 (NT$)': [
        f"{np.max(final_values):,.0f}",
        f"{np.percentile(final_values, percentile_high):,.0f}",
        f"{np.mean(final_values):,.0f}",
        f"{np.median(final_values):,.0f}",
        f"{np.percentile(final_values, percentile_low):,.0f}",
        f"{np.min(final_values):,.0f}"
    ],
    '總報酬 (NT$)': [
        f"{np.max(final_values) - initial_investment:,.0f}",
        f"{np.percentile(final_values, percentile_high) - initial_investment:,.0f}",
        f"{np.mean(final_values) - initial_investment:,.0f}",
        f"{np.median(final_values) - initial_investment:,.0f}",
        f"{np.percentile(final_values, percentile_low) - initial_investment:,.0f}",
        f"{np.min(final_values) - initial_investment:,.0f}"
    ],
    '年化報酬率': [
        f"{((np.max(final_values) / initial_investment) ** (1/investment_years) - 1) * 100:.2f}%",
        f"{((np.percentile(final_values, percentile_high) / initial_investment) ** (1/investment_years) - 1) * 100:.2f}%",
        f"{((np.mean(final_values) / initial_investment) ** (1/investment_years) - 1) * 100:.2f}%",
        f"{((np.median(final_values) / initial_investment) ** (1/investment_years) - 1) * 100:.2f}%",
        f"{((np.percentile(final_values, percentile_low) / initial_investment) ** (1/investment_years) - 1) * 100:.2f}%",
        f"{((np.min(final_values) / initial_investment) ** (1/investment_years) - 1) * 100:.2f}%"
    ]
})

st.dataframe(results_df, use_container_width=True)

# === 風險分析報告 ===
st.write("### 📈 風險分析報告")

col_risk1, col_risk2, col_risk3 = st.columns(3)

with col_risk1:
    loss_prob = np.sum(final_values < initial_investment) / n_simulations * 100
    st.metric("虧損機率", f"{loss_prob:.1f}%", delta=None)
    
    severe_loss_prob = np.sum(final_values < initial_investment * 0.8) / n_simulations * 100
    st.metric("嚴重虧損機率 (>20%)", f"{severe_loss_prob:.1f}%")

with col_risk2:
    if enable_target:
        success_rate = np.sum(final_values >= target_amount) / n_simulations * 100
        st.metric("目標達成機率", f"{success_rate:.1f}%")
        
        exceed_target_prob = np.sum(final_values >= target_amount * 1.2) / n_simulations * 100
        st.metric("超越目標20%機率", f"{exceed_target_prob:.1f}%")
    else:
        double_prob = np.sum(final_values >= initial_investment * 2) / n_simulations * 100
        st.metric("資產翻倍機率", f"{double_prob:.1f}%")
        
        triple_prob = np.sum(final_values >= initial_investment * 3) / n_simulations * 100
        st.metric("資產三倍機率", f"{triple_prob:.1f}%")

with col_risk3:
    downside_deviation = np.sqrt(np.mean(np.minimum(0, (final_values - initial_investment) / initial_investment) ** 2))
    st.metric("下檔風險", f"{downside_deviation:.2%}")
    
    var_95 = (np.percentile(final_values, 5) - initial_investment) / initial_investment
    st.metric("95% VaR", f"{var_95:.2%}")

# === 專業風險評估 ===
risk_level = ""
if loss_prob <= 10:
    risk_level = "低風險"
    st.success(f"🔒 **風險評級：{risk_level}** - 適合保守型投資者")
elif loss_prob <= 25:
    risk_level = "中低風險"
    st.info(f"⚖️ **風險評級：{risk_level}** - 適合穩健型投資者") 
elif loss_prob <= 40:
    risk_level = "中風險" 
    st.warning(f"⚠️ **風險評級：{risk_level}** - 適合積極型投資者")
else:
    risk_level = "高風險"
    st.error(f"🚨 **風險評級：{risk_level}** - 僅適合高風險承受能力投資者")

# === 分布圖與走勢模擬 ===
st.write("### 📊 投資成果分布圖")

fig_analysis, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))

# 1. 期末價值分布直方圖
ax1.hist(final_values, bins=50, alpha=0.7, color='lightblue', edgecolor='navy', linewidth=0.5)
ax1.axvline(initial_investment, color='red', linestyle='--', linewidth=2, label=f'初始投資: ${initial_investment:,.0f}')
ax1.axvline(np.mean(final_values), color='green', linestyle='-', linewidth=2, label=f'預期: ${np.mean(final_values):,.0f}')
ax1.axvline(np.median(final_values), color='blue', linestyle=':', linewidth=2, label=f'中位數: ${np.median(final_values):,.0f}')
if enable_target:
    ax1.axvline(target_amount, color='orange', linestyle='--', linewidth=2, label=f'目標: ${target_amount:,.0f}')
ax1.set_xlabel('期末價值 (NT$)')
ax1.set_ylabel('頻率')
ax1.set_title('期末價值機率分布')
ax1.legend()
ax1.grid(True, alpha=0.3)

# 2. 報酬率分布
returns_pct = (final_values - initial_investment) / initial_investment * 100
ax2.hist(returns_pct, bins=50, alpha=0.7, color='lightgreen', edgecolor='darkgreen', linewidth=0.5)
ax2.axvline(0, color='red', linestyle='--', linewidth=2, label='損益平衡點')
ax2.axvline(np.mean(returns_pct), color='green', linestyle='-', linewidth=2, label=f'平均: {np.mean(returns_pct):.1f}%')
ax2.set_xlabel('總報酬率 (%)')
ax2.set_ylabel('頻率')
ax2.set_title('總報酬率分布')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 3. 箱線圖
data_for_box = [final_values / 1000000]  # 轉換為百萬
ax3.boxplot(data_for_box, vert=True, patch_artist=True,
           boxprops=dict(facecolor='lightblue', alpha=0.7),
           medianprops=dict(color='red', linewidth=2))
ax3.set_ylabel('期末價值 (百萬NT$)')
ax3.set_title('期末價值統計分析')
ax3.grid(True, alpha=0.3)

# 4. 累積機率分布
sorted_values = np.sort(final_values)
cumulative_prob = np.arange(1, len(sorted_values) + 1) / len(sorted_values)
ax4.plot(sorted_values, cumulative_prob, linewidth=2, color='purple')
ax4.axvline(initial_investment, color='red', linestyle='--', linewidth=2, label='初始投資')
if enable_target:
    ax4.axvline(target_amount, color='orange', linestyle='--', linewidth=2, label='目標金額')
ax4.set_xlabel('期末價值 (NT$)')
ax4.set_ylabel('累積機率')
ax4.set_title('期末價值累積機率分布')
ax4.legend()
ax4.grid(True, alpha=0.3)

plt.tight_layout()
st.pyplot(fig_analysis)

# === 投資路徑模擬 ===
st.write("### 📈 投資路徑模擬 (顯示前200條路徑)")
fig_paths, ax_paths = plt.subplots(figsize=(14, 8))

# 顯示部分路徑
n_display = min(200, n_simulations)
years_array = np.arange(0, investment_years + 1)

# 路徑顏色根據結果分類
for i in range(n_display):
    if simulation_paths[i, -1] < initial_investment * 0.8:  # 嚴重虧損
        color = 'red'
        alpha = 0.15
    elif simulation_paths[i, -1] < initial_investment:  # 小幅虧損
        color = 'orange' 
        alpha = 0.1
    elif enable_target and simulation_paths[i, -1] >= target_amount:  # 達成目標
        color = 'green'
        alpha = 0.15
    else:  # 一般獲利
        color = 'blue'
        alpha = 0.08
    ax_paths.plot(years_array, simulation_paths[i] / 1000000, color=color, alpha=alpha, linewidth=0.5)

# 統計線
mean_path = np.mean(simulation_paths, axis=0) / 1000000
percentile_10 = np.percentile(simulation_paths, 10, axis=0) / 1000000
percentile_90 = np.percentile(simulation_paths, 90, axis=0) / 1000000

ax_paths.plot(years_array, mean_path, color='black', linewidth=4, label='平均路徑')
ax_paths.plot(years_array, percentile_10, color='red', linewidth=3, linestyle='--', label='10th 分位數 (較差)')
ax_paths.plot(years_array, percentile_90, color='green', linewidth=3, linestyle='--', label='90th 分位數 (較好)')

if enable_target:
    ax_paths.axhline(y=target_amount / 1000000, color='orange', linestyle=':', linewidth=3, 
                    label=f'目標: ${target_amount/1000000:.1f}M')

ax_paths.set_xlabel('投資年數')
ax_paths.set_ylabel('投資組合價值 (百萬NT$)')
ax_paths.set_title(f'蒙地卡羅模擬路徑分析 (共{n_simulations:,}次模擬，顯示{n_display}條)')
ax_paths.legend(loc='upper left')
ax_paths.grid(True, alpha=0.3)
plt.tight_layout()
st.pyplot(fig_paths)

# === 百分位數統計表 ===
st.write("### 📋 詳細百分位數統計表")

percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]
percentile_values = [np.percentile(final_values, p) for p in percentiles]
percentile_returns = [(v/initial_investment - 1) * 100 for v in percentile_values]
percentile_annualized = [((v/initial_investment) ** (1/investment_years) - 1) * 100 for v in percentile_values]

percentile_df = pd.DataFrame({
    '百分位數': [f'{p}%' for p in percentiles],
    '期末價值 (NT$)': [f'{v:,.0f}' for v in percentile_values],
    '總報酬率': [f'{r:.2f}%' for r in percentile_returns],
    '年化報酬率': [f'{a:.2f}%' for a in percentile_annualized],
    '情境說明': ['極差情境', '很差情境', '差情境', '低於平均', '中位數', 
               '高於平均', '好情境', '很好情境', '極好情境']
})

st.dataframe(percentile_df, use_container_width=True)

# =========================
# 客戶投資說明書
# =========================
st.markdown("---")
st.header("📑 客戶投資說明書")

# ETF資訊字典
etf_info = {
    "VTI": {"名稱": "Vanguard 全市場", "類型": "美股大型", "風險": "中", "說明": "追蹤美國整體股市，涵蓋大中小型股"},
    "VEA": {"名稱": "Vanguard 已開發", "類型": "國際股票", "風險": "中", "說明": "美國以外已開發市場股票"},
    "LQD": {"名稱": "投資級公司債", "類型": "公司債券", "風險": "低", "說明": "投資等級公司債券，提供穩定收益"},
    "0050.TW": {"名稱": "元大台灣50", "類型": "台股大型", "風險": "中", "說明": "追蹤台灣市值前50大公司"},
    "SPY": {"名稱": "SPDR S&P 500", "類型": "美股大型", "風險": "中", "說明": "標普500指數，美國大型股代表"},
    "0056.TW": {"名稱": "元大高股息", "類型": "台股高息", "風險": "中", "說明": "台灣高股息殖利率股票"},
    "IEF": {"名稱": "中期公債", "類型": "中期債券", "風險": "低", "說明": "7-10年期美國公債"},
    "QQQ": {"名稱": "PowerShares QQQ", "類型": "科技股票", "風險": "中高", "說明": "那斯達克100指數，科技股為主"},
    "TLT": {"名稱": "長期公債", "類型": "長期債券", "風險": "中", "說明": "20年期以上美國公債"},
    "BND": {"名稱": "總體債券市場", "類型": "綜合債券", "風險": "低", "說明": "美國債券市場整體"}
}

with st.container():
    st.markdown("""
    <div style="background-color: #f0f2f6; padding: 20px; border-radius: 10px; border-left: 5px solid #1f77b4;">
    <h3>🎯 投資目標分析</h3>
    """, unsafe_allow_html=True)
    
    col_target1, col_target2 = st.columns(2)
    
    with col_target1:
        st.write("**您的投資目標：**")
        st.write(f"• 初始投資金額：NT${initial_investment:,}")
        st.write(f"• 投資期間：{investment_years} 年")
        if enable_target:
            st.write(f"• 期末目標金額：NT${target_amount:,}")
            st.write(f"• 所需年化報酬率：{required_return:.2%}")
        st.write(f"• 風險承受程度：{risk_level}")
        
    with col_target2:
        st.write("**推薦策略表現：**")
        st.write(f"• 預期年化報酬率：{opt_r:.2%}")
        st.write(f"• 預期年化波動率：{opt_v:.2%}")
        st.write(f"• 夏普比率：{opt_s:.3f}")
        if enable_target:
            success_rate_display = np.sum(final_values >= target_amount) / n_simulations * 100
            st.write(f"• 目標達成機率：{success_rate_display:.1f}%")
    
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 投資組合配置說明
with st.container():
    st.markdown("""
    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #28a745;">
    <h3>💼 投資組合配置策略</h3>
    """, unsafe_allow_html=True)
    
    # 建立配置說明表
    allocation_details = []
    for i, ticker in enumerate(prices.columns):
        weight = opt_w[i]
        if weight > 0.001:  # 只顯示權重大於0.1%的
            info = etf_info.get(ticker, {"名稱": ticker, "類型": "其他", "風險": "中", "說明": "詳細資訊請洽理專"})
            allocation_details.append({
                "代號": ticker,
                "名稱": info["名稱"],
                "類型": info["類型"], 
                "風險等級": info["風險"],
                "配置比重": f"{weight:.1%}",
                "投資金額": f"NT${initial_investment * weight:,.0f}",
                "說明": info["說明"]
            })
    
    allocation_df_display = pd.DataFrame(allocation_details)
    st.dataframe(allocation_df_display, use_container_width=True)
    
    # 資產類別分布
    st.write("**資產類別分布分析：**")
    asset_types = {}
    for detail in allocation_details:
        asset_type = detail["類型"]
        weight_pct = float(detail["配置比重"].replace('%', ''))
        if asset_type in asset_types:
            asset_types[asset_type] += weight_pct
        else:
            asset_types[asset_type] = weight_pct
    
    for asset_type, total_weight in asset_types.items():
        st.write(f"• {asset_type}：{total_weight:.1f}%")
    
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 風險管理說明
with st.container():
    st.markdown("""
    <div style="background-color: #fff3cd; padding: 20px; border-radius: 10px; border-left: 5px solid #ffc107;">
    <h3>🛡️ 風險管理與注意事項</h3>
    """, unsafe_allow_html=True)
    
    col_risk_mgmt1, col_risk_mgmt2 = st.columns(2)
    
    with col_risk_mgmt1:
        st.write("**主要風險因子：**")
        st.write("• **市場風險**：股市波動影響投資組合價值")
        st.write("• **匯率風險**：海外投資受匯率變動影響") 
        st.write("• **利率風險**：債券價格受利率變化影響")
        st.write("• **通膨風險**：通膨侵蝕實質購買力")
        st.write("• **流動性風險**：部分ETF在特殊時期可能流動性不足")
        
    with col_risk_mgmt2:
        st.write("**風險控制措施：**")
        st.write("• **分散投資**：跨資產類別降低集中風險")
        st.write("• **定期檢視**：建議每季檢視投資組合")
        st.write("• **再平衡機制**：年度再平衡維持目標配置")
        st.write("• **停損機制**：建議設定15-20%停損點")
        st.write("• **長期持有**：避免頻繁進出增加成本")
    
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 投資展望與建議
with st.container():
    st.markdown("""
    <div style="background-color: #d1ecf1; padding: 20px; border-radius: 10px; border-left: 5px solid #17a2b8;">
    <h3>🔮 投資展望與專業建議</h3>
    """, unsafe_allow_html=True)
    
    st.write("**近期市場展望：**")
    st.write("• 基於歷史數據分析，此投資組合在不同市場環境下表現相對穩定")
    st.write("• 債券配置有助於降低整體波動，在市場修正時提供緩衝")
    st.write("• 國際分散投資有助於降低單一市場風險")
    
    st.write("**投資建議：**")
    
    if enable_target:
        if required_return <= 0.03:  # 3%以下算保守
            st.write("• 您的目標相對保守，建議採用穩健策略，可考慮提高債券比重")
        elif required_return <= 0.06:  # 3-6%算適中
            st.write("• 您的目標適中，建議平衡股債配置，定期檢視市場變化")
        else:
            st.write("• 您的目標較為積極，請注意風險控制，建議分階段投入")
    
    st.write("• **投資時點**：建議採用定期定額方式，降低進場時點風險")
    st.write("• **持有期間**：建議長期持有，避免短期市場波動影響")
    st.write("• **檢視頻率**：建議每季檢視一次，每年重新平衡")
    
    st.markdown("</div>", unsafe_allow_html=True)

# =========================
# 資產說明下載區
# =========================
st.markdown("---")
st.header("📋 投資標的詳細說明")

# 建立完整的ETF資訊說明
detailed_etf_info = []
for ticker in prices.columns:
    weight = opt_w[np.where(np.array(prices.columns) == ticker)[0][0]]
    if weight > 0.001:
        info = etf_info.get(ticker, {
            "名稱": ticker, 
            "類型": "其他", 
            "風險": "中", 
            "說明": "詳細資訊請洽理專"
        })
        
        # 根據ticker提供更詳細的資訊
        detailed_info = {
            "代號": ticker,
            "完整名稱": info.get("名稱", ticker),
            "中文名稱": info.get("名稱", ticker),
            "資產類型": info.get("類型", "其他"),
            "風險等級": f"🟡 {info.get('風險', '中')}",
            "配置比重": f"{weight:.2%}",
            "投資金額": f"NT${initial_investment * weight:,.0f}",
            "投資標的": info.get("說明", "詳細資訊請洽理專"),
            "主要特色": "請洽詢您的理財專員",
            "費用率": "請洽詢您的理財專員", 
            "適合投資人": "請洽詢您的理財專員"
        }
        
        detailed_etf_info.append(detailed_info)

# 顯示詳細ETF資訊
for i, etf in enumerate(detailed_etf_info):
    with st.expander(f"📊 {etf['代號']} - {etf['中文名稱']} (配置 {etf['配置比重']})", expanded=False):
        col_info1, col_info2 = st.columns(2)
        
        with col_info1:
            st.write(f"**完整名稱：** {etf['完整名稱']}")
            st.write(f"**資產類型：** {etf['資產類型']}")
            st.write(f"**風險等級：** {etf['風險等級']}")
            st.write(f"**費用率：** {etf['費用率']}")
            
        with col_info2:
            st.write(f"**配置比重：** {etf['配置比重']}")
            st.write(f"**投資金額：** {etf['投資金額']}")
            st.write(f"**投資標的：** {etf['投資標的']}")
            st.write(f"**適合投資人：** {etf['適合投資人']}")
            
        st.write(f"**主要特色：** {etf['主要特色']}")

# ETF資訊下載
etf_download_df = pd.DataFrame(detailed_etf_info)
etf_csv = etf_download_df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
st.download_button(
    "📥 下載投資標的詳細說明 (CSV)",
    etf_csv,
    file_name=f"投資標的說明_{datetime.now().strftime('%Y%m%d')}.csv",
    mime="text/csv"
)

# =========================
# 專業報告下載區
# =========================
st.markdown("---")
st.header("📁 專業報告與資料下載")

# 創建完整的投資報告
investment_report = f"""
=== 客戶投資組合分析報告 ===
報告日期：{datetime.now().strftime('%Y年%m月%d日')}

【投資目標】
• 初始投資金額：NT${initial_investment:,}
• 投資期間：{investment_years}年
• 期末目標金額：{"NT${:,}".format(target_amount) if enable_target else "未設定"}
• 所需年化報酬率：{"{:.2%}".format(required_return) if enable_target else "未設定"}

【推薦投資策略】
• 策略類型：{strategy_names[selected_strategy]}
• 預期年化報酬率：{opt_r:.2%}
• 預期年化波動率：{opt_v:.2%}
• 夏普比率：{opt_s:.3f}
• 風險評級：{risk_level}

【投資組合配置】
"""

for detail in allocation_details:
    investment_report += f"• {detail['代號']} ({detail['名稱']})：{detail['配置比重']} - {detail['說明']}\n"

investment_report += f"""

【蒙地卡羅模擬結果】（基於{n_simulations:,}次模擬）
• 平均期末價值：NT${np.mean(final_values):,.0f}
• 中位數期末價值：NT${np.median(final_values):,.0f}
• 95%信賴區間：NT${np.percentile(final_values, 2.5):,.0f} ~ NT${np.percentile(final_values, 97.5):,.0f}
• 虧損機率：{np.sum(final_values < initial_investment) / n_simulations * 100:.1f}%
"""

if enable_target:
    success_rate_final = np.sum(final_values >= target_amount) / n_simulations * 100
    investment_report += f"• 目標達成機率：{success_rate_final:.1f}%\n"

investment_report += """

【風險警語】
本分析報告僅供參考，不構成投資建議。投資有風險，過去績效不代表未來表現。
投資前請詳閱公開說明書並評估自身風險承受能力。
建議諮詢專業理財顧問，根據個人財務狀況制定適合的投資策略。

【免責聲明】
本報告基於歷史資料分析，未來市場表現可能與預測不符。
實際投資需考慮交易成本、稅務、流動性等因素。
任何投資決策應審慎評估並承擔相應風險。
"""

# 下載按鈕區域
col_download1, col_download2, col_download3 = st.columns(3)

with col_download1:
    # 投資報告下載
    report_bytes = investment_report.encode('utf-8-sig')
    st.download_button(
        "📄 下載完整投資分析報告",
        report_bytes,
        file_name=f"投資分析報告_{datetime.now().strftime('%Y%m%d')}.txt",
        mime="text/plain"
    )

with col_download2:
    # 蒙地卡羅模擬結果下載
    simulation_results_df = pd.DataFrame({
        '模擬編號': range(1, n_simulations + 1),
        '期末價值': final_values,
        '總報酬率': (final_values - initial_investment) / initial_investment,
        '年化報酬率': (final_values / initial_investment) ** (1/investment_years) - 1,
        '是否達成目標': final_values >= target_amount if enable_target else np.nan,
        '是否虧損': final_values < initial_investment
    })
    
    csv_simulation = simulation_results_df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
    st.download_button(
        "🎲 下載蒙地卡羅模擬數據",
        csv_simulation,
        file_name=f"蒙地卡羅模擬_{n_simulations}次_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

with col_download3:
    # 投資組合權重下載
    portfolio_weights_df = pd.DataFrame({
        'ETF代號': prices.columns,
        '中文名稱': [etf_info.get(ticker, {}).get('名稱', ticker) for ticker in prices.columns],
        '配置權重': opt_w,
        '投資金額': opt_w * initial_investment,
        '資產類型': [etf_info.get(ticker, {}).get('類型', '其他') for ticker in prices.columns],
        '風險等級': [etf_info.get(ticker, {}).get('風險', '中') for ticker in prices.columns]
    })
    
    weights_csv = portfolio_weights_df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
    st.download_button(
        "💼 下載投資組合配置表",
        weights_csv,
        file_name=f"投資組合配置_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

# 理專專用工具提示
st.markdown("---")
st.info("""
💡 **理專專用功能說明：**
- **蒙地卡羅模擬**：向客戶說明投資風險與機會的分布情況
- **策略比較**：協助客戶理解不同風險水平的投資選擇
- **詳細報告**：提供完整分析供客戶參考與留存
- **資產說明**：協助客戶了解每個投資標的的特性與風險
- **下載功能**：方便客戶留存重要資訊與後續追蹤
""")

# =========================
# 回測比較（保持原有功能）
# =========================
# 債券優先順序：LQD -> IEF -> TLT -> BND（挑到第一個有在資料裡的）
bond_candidates = [c for c in ["LQD", "IEF", "TLT", "BND"] if c in prices.columns]
stock_candidates = [c for c in ["SPY", "VTI", "QQQ"] if c in prices.columns]

if bond_candidates and stock_candidates:
    bond_t = bond_candidates[0]
    stock_t = stock_candidates[0]
    cons_w_vec = np.array([0.7 if c == bond_t else 0.3 if c == stock_t else 0.0 for c in prices.columns])
    # 日報酬疊加 → 淨值
    opt_nav = (1 + (returns @ opt_w)).cumprod()
if bond_candidates and stock_candidates:
    bond_t = bond_candidates[0]
    stock_t = stock_candidates[0]
    cons_w_vec = np.array([0.7 if c == bond_t else 0.3 if c == stock_t else 0.0 for c in prices.columns])
    # 日報酬疊加 → 淨值
    opt_nav = (1 + (returns @ opt_w)).cumprod()
    cons_nav = (1 + (returns @ cons_w_vec)).cumprod()

    st.subheader("📈 投組回測走勢：最佳化 vs 保守型（70%債 + 30%股）")
    fig_nav, ax_nav = plt.subplots(figsize=(12, 6))
    ax_nav.plot(opt_nav.index, opt_nav.values, label="最佳化投組", linewidth=2)
    ax_nav.plot(cons_nav.index, cons_nav.values, label=f"保守型投組 (70%{bond_t}+30%{stock_t})", linewidth=2)
    ax_nav.set_title("淨值曲線（僅價格回測；未含交易成本/稅）")
    ax_nav.set_xlabel("時間")
    ax_nav.set_ylabel("累積報酬率")
    ax_nav.legend()
    ax_nav.grid(True, alpha=0.3)
    fig_nav.tight_layout()
    st.pyplot(fig_nav)
    
    # 回測統計比較
    opt_total_return = (opt_nav.iloc[-1] - 1) * 100
    cons_total_return = (cons_nav.iloc[-1] - 1) * 100
    opt_volatility = (returns @ opt_w).std() * np.sqrt(252) * 100
    cons_volatility = (returns @ cons_w_vec).std() * np.sqrt(252) * 100
    
    comparison_df_backtest = pd.DataFrame({
        '最佳化投組': [f"{opt_total_return:.2f}%", f"{opt_volatility:.2f}%", f"{opt_s:.3f}"],
        '保守型投組': [f"{cons_total_return:.2f}%", f"{cons_volatility:.2f}%", 
                      f"{(cons_total_return/100 * 252/len(returns) - risk_free_rate) / (cons_volatility/100):.3f}"]
    }, index=['總報酬率', '年化波動率', '夏普比率'])
    
    st.write("**回測表現比較**")
    st.dataframe(comparison_df_backtest)
    
else:
    st.info("保守型基準需要同時有『債券』與『股票』ETF 才能比較；若沒看到走勢，請在左側把常見債券/股票 ETF 勾回來。")

# =========================
# 風險警語
# =========================
st.markdown("---")
st.warning("""
⚠️ **重要聲明與風險警語**
1. 本工具僅供教育和研究目的，不構成投資建議
2. 蒙地卡羅模擬基於歷史數據，未來表現可能與歷史不符
3. 實際投資需考慮交易成本、稅務、流動性等因素
4. 投資有風險，請謹慎評估自身風險承受能力
5. 建議諮詢專業財務顧問後再做投資決策
""")

# 導出模擬結果（最終版）
simulation_results_final_df = pd.DataFrame({
    'simulation_id': range(n_simulations),
    'final_value': final_values,
    'total_return': (final_values - initial_investment) / initial_investment,
    'annualized_return': (final_values / initial_investment) ** (1/investment_years) - 1
})

csv_simulation_final = simulation_results_final_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ 下載蒙地卡羅模擬結果（CSV）", 
    csv_simulation_final, 
    file_name=f"monte_carlo_simulation_{n_simulations}.csv", 
    mime="text/csv"
)