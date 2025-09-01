import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="教育準備金模擬器", layout="wide")
st.title("🎓 教育準備金模擬器")

# 教育階段年齡範圍與預設支出
stage_definitions = {
    "幼兒園": (3, 5),
    "小學": (6, 11),
    "國中": (12, 14),
    "高中": (15, 17),
    "大學": (18, 21),
    "研究所": (22, 24)
}

default_expense_by_age = {
    age: amt for age, amt in zip(
        range(3, 25),
        [120000, 120000, 120000, 90000, 90000, 95000, 95000, 95000, 95000,
         120000, 120000, 130000, 280000, 280000, 300000,
         320000, 320000, 340000, 340000, 360000, 360000]
    )
}

with st.expander("📋 教育支出參考表（可自訂）"):
    for age in default_expense_by_age:
        default_expense_by_age[age] = st.number_input(f"{age} 歲支出", value=default_expense_by_age[age], step=10000)

# 子女輸入
st.sidebar.header("👨‍👩‍👧‍👦 子女設定")
num_children = st.sidebar.number_input("子女數量", min_value=1, max_value=5, value=2)
children = []
for i in range(num_children):
    name = st.sidebar.text_input(f"子女 {i+1} 姓名", value=f"小朋友{i+1}")
    age = st.sidebar.number_input(f"{name} 目前年齡", min_value=0, max_value=23, value=6)
    children.append({"name": name, "age": age})

# 投資參數
st.sidebar.header("💰 投資設定")
initial_fund = st.sidebar.number_input("一次性投入金額（NT$）", min_value=0, value=100000)
monthly_invest = st.sidebar.number_input("每月定期投入金額（NT$）", min_value=0, value=10000)
annual_rate = st.sidebar.slider("年化報酬率（%）", min_value=0.0, max_value=10.0, value=5.0) / 100

# 教育階段分解表
st.subheader("📋 各子女教育階段支出分解表")
stage_tables = []
for child in children:
    age = child["age"]
    stage_data = []
    total = 0
    for stage, (start_age, end_age) in stage_definitions.items():
        years = [a for a in range(age, 25) if start_age <= a <= end_age]
        subtotal = sum(default_expense_by_age.get(a, 0) for a in years)
        stage_data.append({
            "姓名": child["name"],
            "教育階段": stage,
            "年齡範圍": f"{start_age}–{end_age}",
            "涵蓋年數": len(years),
            "支出小計": subtotal
        })
        total += subtotal
    stage_df = pd.DataFrame(stage_data)
    stage_df.loc[len(stage_df.index)] = {
        "姓名": child["name"],
        "教育階段": "總計",
        "年齡範圍": "",
        "涵蓋年數": "",
        "支出小計": total
    }
    stage_tables.append(stage_df)

for df in stage_tables:
    st.dataframe(df, use_container_width=True)

# 年度支出總表
st.subheader("📆 年度教育支出表")
max_years = max(24 - c["age"] for c in children)
yearly_expense = [0] * max_years

for year in range(max_years):
    total = 0
    for child in children:
        age = child["age"] + year
        if age in default_expense_by_age:
            total += default_expense_by_age[age]
    yearly_expense[year] = total

df_yearly = pd.DataFrame({
    "年度": [f"第{i+1}年" for i in range(max_years)],
    "支出總額": yearly_expense
})
st.dataframe(df_yearly, use_container_width=True)

# 年度準備金模擬
st.subheader("💵 教育準備金模擬")
fund_balance = []
current_fund = initial_fund
cumulative_invest = []
cumulative_expense = []
shortfall_year = None

for year in range(max_years):
    current_fund += monthly_invest * 12
    current_fund *= (1 + annual_rate)
    cumulative_invest.append(current_fund)
    cumulative_expense.append(sum(yearly_expense[:year+1]))
    current_fund -= yearly_expense[year]
    fund_balance.append(current_fund)
    if current_fund < 0 and shortfall_year is None:
        shortfall_year = year + 1

df_fund = pd.DataFrame({
    "年度": [f"第{i+1}年" for i in range(max_years)],
    "累積準備金": cumulative_invest,
    "累積支出": cumulative_expense,
    "年度餘額": fund_balance
})
st.dataframe(df_fund, use_container_width=True)

# 自動建議投入金額（反推）
def suggest_min_monthly_invest():
    low, high = 0, 100000
    for _ in range(20):
        mid = (low + high) / 2
        fund = initial_fund
        ok = True
        for year in range(max_years):
            fund += mid * 12
            fund *= (1 + annual_rate)
            fund -= yearly_expense[year]
            if fund < 0:
                ok = False
                break
        if ok:
            high = mid
        else:
            low = mid
    return round(high, -2)

suggested_invest = suggest_min_monthly_invest()
st.success(f"✅ 建議每月投入金額：NT$ {suggested_invest:,.0f}（可支應所有支出）")

# 視覺化
st.subheader("📈 累積準備金 vs 累積支出")
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(range(1, max_years+1), cumulative_invest, label="累積準備金", marker='o')
ax.plot(range(1, max_years+1), cumulative_expense, label="累積支出", marker='x')
ax.axhline(0, color='gray', linestyle='--')
ax.set_xlabel("年度")
ax.set_ylabel("金額（NT$）")
ax.set_title("教育準備金模擬")
ax.legend()
ax.grid(True)
st.pyplot(fig)

# 缺口警示
if shortfall_year:
    st.error(f"⚠️ 第 {shortfall_year} 年開始準備金不足，請考慮提高每月投入或增加一次性投入。")
else:
    st.success("✅ 準備金足以支應所有教育支出，無缺口。")
