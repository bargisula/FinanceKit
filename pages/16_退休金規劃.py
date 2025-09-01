import streamlit as st
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="退休規劃與缺口分析", layout="wide")
st.title("🧓 退休規劃與缺口分析工具")

# 📋 基本資料輸入
st.header("📋 基本資料")
col1, col2, col3 = st.columns(3)
age = col1.number_input("目前年齡", min_value=0, max_value=100, value=45)
retire_age = col2.number_input("預計退休年齡", min_value=50, max_value=100, value=65)
years_to_retire = max(retire_age - age, 0)  # 確保不會是負數
salary_now = col3.number_input("目前月薪（元）", min_value=0, value=50000)

col4, col5 = st.columns(2)
salary_growth = col4.number_input("工資年成長率（%）", min_value=0.0, value=2.0) / 100
survival_years = col5.number_input("退休後預計存活年數", min_value=1, max_value=50, value=20)
survival_months = survival_years * 12

# 🏛 勞保老年給付試算
st.header("🏛 勞保老年給付試算")
col1, col2 = st.columns(2)
insured_salary_now = col1.number_input("目前投保薪資（元）", min_value=0, max_value=45800, value=30000)
labor_years = col2.number_input("勞保年資（年）", min_value=0, max_value=50, value=30)

# 推算退休當年工資（終值）
if years_to_retire > 0:
    retire_salary_est = insured_salary_now * ((1 + salary_growth) ** years_to_retire)
else:
    retire_salary_est = insured_salary_now

# 計算兩種方案
base1 = retire_salary_est * labor_years * 0.00775 + 3000
base2 = retire_salary_est * labor_years * 0.0155

# 展延年金加給（若退休年齡 > 65）
extension_bonus = 0.04 if retire_age > 65 else 0
adjusted1 = base1 * (1 + extension_bonus)
adjusted2 = base2 * (1 + extension_bonus)
labor_monthly = max(adjusted1, adjusted2)

# 表格呈現
st.markdown("### 📋 勞保老年給付計算結果（僅試算月領年金）")
st.table({
    "項目": ["退休當年預估投保薪資", "公式一：0.775% × 年資 + 3,000", "公式二：1.55% × 年資", "延後加給（4%）", "取最大值"],
    "金額（元）": [
        f"{int(retire_salary_est):,}",
        f"{int(base1):,}",
        f"{int(base2):,}",
        f"{int(extension_bonus * 100)}%",
        f"{int(labor_monthly):,}"
    ]
})

# 📘 提醒文字
st.markdown("""
📘 **提醒事項：**
- 勞保老年年金依下列 2 種方式擇優發給：
  1. 平均月投保薪資 × 保險年資 × 0.775% + 3,000 元
  2. 平均月投保薪資 × 保險年資 × 1.55%
- 展延老年年金給付：每延後 1 年，依計算之給付金額增給 4%，最多增給 20%
- 減給老年年金給付：最多提前 5 年，每提前 1 年，依計算之給付金額減給 4%，最多減給 20%
- 「平均月投保薪資」按加保期間最高 60 個月之月投保薪資平均計算；未滿 5 年者，按實際投保年資平均計算
- 本模組僅試算月領年金，不含一次金或一次請領
""")

# 🧮 勞退舊制一次給付（診斷版）
st.header("🧮 勞退舊制一次給付（診斷版）")

old_years = st.number_input("勞退舊制年資（年）", min_value=0, value=20)

# 工資推算
if years_to_retire > 0:
    retire_salary = salary_now * ((1 + salary_growth) ** years_to_retire)
    monthly_rate = salary_growth / 12
    factors = [(1 + monthly_rate) ** (-i) for i in range(6)]
    avg_factor = sum(factors) / 6
    avg_salary = retire_salary * avg_factor
else:
    retire_salary = salary_now
    avg_salary = salary_now

# 給付月數計算
base_months = min(old_years, 15) * 2
extra_months = max(old_years - 15, 0)
total_months = min(base_months + extra_months, 55)  # 若制度允許最高55個月

# 一次給付總額與月領金額
old_total = avg_salary * total_months
old_monthly = old_total / survival_months if survival_months > 0 else 0

# 表格呈現
st.markdown("### 📋 勞退舊制給付計算表")
st.table({
    "項目": [
        "目前工資",
        "薪資年成長率",
        "退休當年預估工資",
        "退休前6個月平均工資",
        "給付月數（前15年×2 + 後年資×1）",
        "一次給付總額",
        f"平均每月可支配金額（依{survival_years}年生命）"
    ],
    "金額／數值": [
        f"{int(salary_now):,} 元",
        f"{salary_growth * 100:.1f}%",
        f"{int(retire_salary):,} 元",
        f"{int(avg_salary):,} 元",
        f"{int(total_months)} 個月",
        f"{int(old_total):,} 元",
        f"{int(old_monthly):,} 元／月"
    ]
})

st.markdown("📘 平均工資依退休前6個月倒推計算；給付月數最多55個月；本模組將一次金平均分配至退休後每月，供財務規劃參考")

# 🏦 勞退新制診斷模組
st.header("🏦 勞退新制診斷模組")

company_rate = st.number_input("公司提撥比例（%）", min_value=0.0, value=6.0) / 100
self_rate = st.number_input("自提比例（%）", min_value=0.0, value=3.0) / 100
retire_rate = st.number_input("年報酬率（%）", min_value=0.0, value=3.0) / 100

# 累積計算
new_total = 0
if years_to_retire > 0:
    for y in range(years_to_retire):
        s = salary_now * ((1 + salary_growth) ** y)
        yearly = s * (company_rate + self_rate) * 12
        new_total = (new_total + yearly) * (1 + retire_rate)

new_monthly = new_total / survival_months if survival_months > 0 else 0
company_monthly = salary_now * company_rate
self_monthly = salary_now * self_rate

# 表格呈現
st.markdown("### 📋 勞退新制提撥與領取計算表")
st.table({
    "項目": [
        "目前工資",
        "公司每月提撥金額（6%）",
        "自提每月金額",
        "退休時累積總額（含成長與報酬）",
        f"平均每月可支配金額（依{survival_years}年生命）"
    ],
    "金額／數值": [
        f"{int(salary_now):,} 元",
        f"{int(company_monthly):,} 元",
        f"{int(self_monthly):,} 元",
        f"{int(new_total):,} 元",
        f"{int(new_monthly):,} 元／月"
    ]
})

st.markdown("📘 累積金額依工資成長率與年報酬率逐年計算；本模組將退休金平均分配至退休後每月，供財務規劃參考")

# 📈 自主投資退休金預估
st.header("📈 自主投資退休金預估")
dca_amount = st.number_input("每月定期定額金額（元）", min_value=0, value=5000)
lump_sum = st.number_input("單筆投入金額（元）", min_value=0, value=300000)
invest_rate = st.number_input("年化報酬率（%）", min_value=0.0, value=5.0) / 100

def calculate_dca_total(monthly, rate, years):
    if rate <= 0 or years <= 0 or monthly <= 0:
        return monthly * 12 * years
    r = rate / 12
    n = years * 12
    if r == 0:
        return monthly * n
    return monthly * (((1 + r) ** n - 1) / r)

def calculate_lump_sum_total(amount, rate, years):
    if rate <= 0 or years <= 0:
        return amount
    return amount * ((1 + rate) ** years)

dca_total = calculate_dca_total(dca_amount, invest_rate, years_to_retire)
lump_total = calculate_lump_sum_total(lump_sum, invest_rate, years_to_retire)
invest_total = dca_total + lump_total
invest_monthly = invest_total / survival_months if survival_months > 0 else 0

st.metric("自主投資累積金額", f"{int(invest_total):,} 元")
st.metric("平均每月可支配金額", f"{int(invest_monthly):,} 元")

# 🧾 每月退休支出預估（表格輸入版）
st.header("🧾 每月退休支出預估")

default_expense = {
    "食": 8000,
    "衣": 1000,
    "住": 10000,
    "行": 2000,
    "醫療": 3000,
    "長照": 2000,
    "娛樂": 3000,
    "旅遊": 2000,
    "其他": 1000
}

expense_df = pd.DataFrame({
    "支出項目": list(default_expense.keys()),
    "每月金額（元）": list(default_expense.values())
})

edited_df = st.data_editor(
    expense_df,
    num_rows="fixed",
    use_container_width=True,
    hide_index=True
)

expense_total = edited_df["每月金額（元）"].sum()
st.metric("每月退休支出總額", f"{int(expense_total):,} 元")

# ✅ 計算總收入與缺口
total_income = labor_monthly + old_monthly + new_monthly + invest_monthly
gap = expense_total - total_income

# 📋 每月退休金與支出總覽
st.header("📋 每月退休金與支出總覽")
summary_table = {
    "項目": [
        "勞保老年給付",
        "勞退舊制（一次金換算）",
        "勞退新制",
        "自主投資",
        "每月退休金總額",
        "每月退休支出總額",
        "每月缺口金額"
    ],
    "金額（元）": [
        f"{int(labor_monthly):,}",
        f"{int(old_monthly):,}",
        f"{int(new_monthly):,}",
        f"{int(invest_monthly):,}",
        f"{int(total_income):,}",
        f"{int(expense_total):,}",
        f"{int(gap):,}"
    ]
}
st.table(summary_table)

# 📊 缺口分析
st.header("📊 缺口分析")

col1, col2 = st.columns(2)
col1.metric("每月退休金總額", f"{int(total_income):,} 元")
col2.metric("每月缺口金額", f"{int(gap):,} 元")

# 🧠 智能診斷建議
st.header("🧠 智能診斷建議")
if gap > 0:
    st.warning(f"⚠️ 退休金可能不足，每月缺口約 {int(gap):,} 元。建議考慮：\n"
               "- 增加自主投資金額或報酬率\n"
               "- 延後退休年齡以延長提撥期間\n"
               "- 調整支出結構，優先檢視『住』『醫療』『長照』項目")
else:
    st.success("✅ 退休金充足，可支應預估支出。建議定期檢視支出與報酬率，維持財務穩定")

# 📊 退休金來源比例圓餅圖
st.header("📊 退休金來源比例")
income_sources = {
    "勞保": labor_monthly,
    "勞退舊制": old_monthly,
    "勞退新制": new_monthly,
    "自主投資": invest_monthly
}

# 只顯示有值的來源
filtered_sources = {k: v for k, v in income_sources.items() if v > 0}

if filtered_sources:
    fig_pie = go.Figure(data=[go.Pie(
        labels=list(filtered_sources.keys()),
        values=list(filtered_sources.values()),
        hole=0.3,
        textinfo='label+percent',
        marker=dict(colors=["#EF553B", "#636EFA", "#00CC96", "#AB63FA"])
    )])
    fig_pie.update_layout(title="每月退休金來源比例")
    st.plotly_chart(fig_pie, use_container_width=True)
else:
    st.warning("目前沒有退休金收入來源，請調整參數設定")

# 📈 每月支出結構雷達圖
st.header("📈 每月支出結構雷達圖")

# 從 edited_df 獲取支出項目和金額
try:
    expense_labels = edited_df["支出項目"].tolist()
    expense_values = edited_df["每月金額（元）"].tolist()
    
    # 確保有數據且數據有效
    if len(expense_labels) > 0 and len(expense_values) > 0 and any(v > 0 for v in expense_values):
        # 封閉雷達圖線條
        expense_labels_radar = expense_labels + [expense_labels[0]]
        expense_values_radar = expense_values + [expense_values[0]]

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=expense_values_radar,
            theta=expense_labels_radar,
            mode='lines+markers',
            name='支出結構',
            line=dict(color='orange', width=3),
            marker=dict(color='orange', size=8),
            fill='toself'
        ))
        
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True, 
                    tickfont=dict(size=10),
                    range=[0, max(expense_values) * 1.1]
                )
            ),
            showlegend=False,
            height=600,
            margin=dict(t=50, b=50),
            title="每月支出結構雷達圖"
        )
        st.plotly_chart(fig_radar, use_container_width=True)
    else:
        st.warning("請設定有效的支出項目才能顯示雷達圖")
        
except Exception as e:
    st.error(f"繪製雷達圖時發生錯誤：{str(e)}")
    st.info("請檢查支出資料是否正確")

# 📈 退休金累積曲線圖（堆疊 + 目標線）
st.header("📈 退休金累積曲線圖（含目標金額）")
target_amount = st.number_input("目標退休金總額（元）", min_value=0, value=5000000)

# 計算勞保老年給付現值
discount_rate = st.number_input("現值折現率（%）", min_value=0.0, value=2.0, help="用於計算勞保年金現值的折現率") / 100

if years_to_retire > 0:
    try:
        years_range = list(range(age, retire_age + 1))
        
        # 計算勞保老年給付現值（退休時的一次性等值金額）
        # 使用年金現值公式：PV = PMT × [(1 - (1 + r)^-n) / r]
        if discount_rate > 0:
            labor_present_value = labor_monthly * 12 * ((1 - (1 + discount_rate) ** (-survival_years)) / discount_rate)
        else:
            labor_present_value = labor_monthly * 12 * survival_years
        
        # 勞退舊制現值（已經是一次金）
        old_present_value = old_total
        
        # 初始化累積曲線
        labor_curve = []
        old_curve = []
        new_curve = []
        invest_curve = []
        
        cumulative_new = 0
        cumulative_invest = lump_sum
        
        for i in range(len(years_range)):
            # 勞保老年給付現值（在退休時點才有值）
            if i == len(years_range) - 1:  # 退休當年
                labor_curve.append(labor_present_value)
            else:
                labor_curve.append(0)
            
            # 勞退舊制現值（在退休時點才有值）
            if i == len(years_range) - 1:  # 退休當年
                old_curve.append(old_present_value)
            else:
                old_curve.append(0)
            
            # 勞退新制累積
            current_salary = salary_now * ((1 + salary_growth) ** i)
            yearly_new_contrib = current_salary * (company_rate + self_rate) * 12
            cumulative_new = (cumulative_new + yearly_new_contrib) * (1 + retire_rate)
            new_curve.append(cumulative_new)

            # 自主投資累積
            yearly_dca_contrib = dca_amount * 12
            cumulative_invest = (cumulative_invest + yearly_dca_contrib) * (1 + invest_rate)
            invest_curve.append(cumulative_invest)

        target_line = [target_amount] * len(years_range)

        fig_area = go.Figure()
        
        # 按照從下到上的順序：自主投資 → 勞退新制 → 勞退舊制 → 勞保老年給付
        fig_area.add_trace(go.Scatter(
            x=years_range, 
            y=invest_curve,
            mode='lines',
            name='自主投資',
            stackgroup='one',
            line=dict(color='#AB63FA', width=2),
            fillcolor='rgba(171, 99, 250, 0.3)'
        ))
        
        fig_area.add_trace(go.Scatter(
            x=years_range, 
            y=new_curve,
            mode='lines',
            name='勞退新制',
            stackgroup='one',
            line=dict(color='#00CC96', width=2),
            fillcolor='rgba(0, 204, 150, 0.3)'
        ))
        
        fig_area.add_trace(go.Scatter(
            x=years_range, 
            y=old_curve,
            mode='lines',
            name='勞退舊制',
            stackgroup='one',
            line=dict(color='#636EFA', width=2),
            fillcolor='rgba(99, 110, 250, 0.3)'
        ))
        
        fig_area.add_trace(go.Scatter(
            x=years_range, 
            y=labor_curve,
            mode='lines',
            name='勞保老年給付（現值）',
            stackgroup='one',
            line=dict(color='#EF553B', width=2),
            fillcolor='rgba(239, 85, 59, 0.3)'
        ))
        
        fig_area.add_trace(go.Scatter(
            x=years_range, 
            y=target_line,
            mode='lines',
            name='目標退休金',
            line=dict(color='red', dash='dash', width=3)
        ))
        
        fig_area.update_layout(
            title="退休金累積曲線圖（完整來源堆疊 + 目標金額）",
            xaxis_title="年齡",
            yaxis_title="累積金額（元）",
            height=600,
            margin=dict(t=50, b=50),
            legend=dict(x=0, y=1, bgcolor='rgba(255,255,255,0.8)')
        )
        st.plotly_chart(fig_area, use_container_width=True)
        
        # 顯示退休時各項退休金總額
        st.markdown("### 📋 退休時各項退休金總額")
        retirement_summary = {
            "項目": [
                "勞保老年給付（現值）",
                "勞退舊制",
                "勞退新制",
                "自主投資",
                "總計"
            ],
            "金額（元）": [
                f"{int(labor_present_value):,}",
                f"{int(old_present_value):,}",
                f"{int(cumulative_new):,}",
                f"{int(cumulative_invest):,}",
                f"{int(labor_present_value + old_present_value + cumulative_new + cumulative_invest):,}"
            ]
        }
        st.table(retirement_summary)
        
        st.markdown(f"""
        📘 **說明**：
        - 勞保老年給付現值：將月領 {int(labor_monthly):,} 元，領取 {survival_years} 年的年金，以 {discount_rate*100:.1f}% 折現率計算的現值
        - 勞退舊制：退休時一次給付的金額
        - 勞退新制：退休時個人帳戶累積總額
        - 自主投資：退休時投資帳戶累積總額
        """)
        
    except Exception as e:
        st.error(f"繪製累積曲線圖時發生錯誤：{str(e)}")
        st.info("請檢查輸入參數是否正確")
else:
    st.info("請設定有效的退休年齡（大於目前年齡）才能顯示累積曲線圖")

st.markdown("---")
st.markdown("💡 **使用說明**：本工具僅供參考，實際退休金可能因政策變動、投資風險等因素而有所不同。建議定期檢視並調整退休規劃。")