import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="生活準備金分析", layout="wide")
st.title("🧾 生活準備金分析")

# 初始化 session_state
if "reserve_data" not in st.session_state:
    st.session_state.reserve_data = {
        "monthly_expense": 0.0,
        "reserve_months": 6,
        "target_amount": 0.0,
        "cash": 0.0,
        "stocks": 0.0,
        "funds": 0.0,
        "actual_total": 0.0,
        "gap": 0.0
    }

# 模組一：準備金目標設定
st.header("📌 準備金目標設定")
monthly_expense = st.number_input("每月基本支出", min_value=0.0, step=100.0, value=st.session_state.reserve_data["monthly_expense"])
reserve_months = st.slider("預備月數", min_value=1, max_value=12, value=st.session_state.reserve_data["reserve_months"])

target_amount = monthly_expense * reserve_months
st.session_state.reserve_data.update({
    "monthly_expense": monthly_expense,
    "reserve_months": reserve_months,
    "target_amount": target_amount
})

st.metric(label="建議準備金額", value=f"NT$ {target_amount:,.0f}")

# 模組二：實際資產輸入
st.header("💰 實際資產輸入")
col1, col2, col3 = st.columns(3)
with col1:
    cash = st.number_input("現金", min_value=0.0, step=100.0, value=st.session_state.reserve_data["cash"])
with col2:
    stocks = st.number_input("股票市值", min_value=0.0, step=100.0, value=st.session_state.reserve_data["stocks"])
with col3:
    funds = st.number_input("基金市值", min_value=0.0, step=100.0, value=st.session_state.reserve_data["funds"])

actual_total = cash + stocks + funds
gap = target_amount - actual_total

st.session_state.reserve_data.update({
    "cash": cash,
    "stocks": stocks,
    "funds": funds,
    "actual_total": actual_total,
    "gap": gap
})

# 模組三：缺口分析（紅色提示）
st.header("📉 缺口分析")
col1, col2, col3 = st.columns(3)
col1.metric("實際準備金", f"NT$ {actual_total:,.0f}")

# 自訂缺口顯示（紅色代表不足）
if gap > 0:
    col2.markdown(f"<h4>缺口金額</h4><h2 style='color:red;'>NT$ {gap:,.0f}</h2>", unsafe_allow_html=True)
else:
    col2.markdown(f"<h4>缺口金額</h4><h2 style='color:green;'>已達標</h2>", unsafe_allow_html=True)

col3.progress(min(actual_total / target_amount, 1.0))

# 模組四：資產組成視覺化
fig = go.Figure(data=[go.Pie(
    labels=["現金", "股票", "基金"],
    values=[cash, stocks, funds],
    hole=0.4
)])
fig.update_layout(title="資產組成比例")
st.plotly_chart(fig, use_container_width=True)

# 模組五：資產診斷（流動性導向）
st.header("🛠 資產組成診斷")
if actual_total == 0:
    st.warning("尚未輸入任何資產金額")
else:
    cash_ratio = cash / actual_total
    if cash_ratio < 0.3:
        st.error("⚠️ 現金占比偏低，建議提高流動性以應付緊急支出")
    elif cash_ratio > 0.7:
        st.warning("💡 現金占比偏高，可能影響資產成長潛力")
    else:
        st.success("✅ 現金占比適中，資產配置平衡")

# 模組六：擴充建議（預留）
with st.expander("🔮 未來擴充建議"):
    st.markdown("""
    - 加入資產波動模擬（如 Monte Carlo）
    - 串接資產負債表頁面自動抓取資產金額
    - 加入 AI 分析建議與儲蓄策略模擬
    """)

