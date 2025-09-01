import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="保險缺口分析工具", layout="wide")
st.title("🛡️ 保險缺口分析工具")

# 清除所有輸入
if st.button("🧹 清除所有輸入"):
    st.session_state.clear()
    st.experimental_rerun()

# 基本資料
st.header("📋 基本資料")
col1, col2, col3 = st.columns(3)
annual_income = col1.number_input("年收入（元）", min_value=0, value=960000, step=10000, key="annual_income")
age = col2.number_input("年齡", min_value=0, max_value=100, value=35, key="age")
family = col3.text_input("家庭成員（例如：配偶、2子女）", value="配偶、2子女", key="family")

st.divider()

# 預設保險項目
st.header("🧾 預設保險項目")
default_items = [
    "意外險",
    "壽險",
    "實支實付",
    "防癌",
    "重大傷病",
    "住院",
    "手術",
    "車險－強制險",
    "車險－任意險"
]

required_dict = {}
existing_dict = {}
gap_dict = {}

for item in default_items:
    st.subheader(f"🔹 {item}")
    col1, col2, col3, col4 = st.columns(4)
    multiplier = col1.number_input(f"{item} 建議倍數（年收入 × N）", min_value=0.0, value=1.0, step=0.1, key=f"{item}_multiplier")
    required = annual_income * multiplier
    existing = col2.number_input(f"{item} 已準備金額", value=0, step=10000, key=f"{item}_existing")
    gap = max(required - existing, 0)
    col3.metric(label="建議保額（元）", value=f"{int(required):,}")
    col4.metric(label="缺口金額（元）", value=f"{int(gap):,}")
    required_dict[item] = required
    existing_dict[item] = existing
    gap_dict[item] = gap

st.divider()

# 自訂保險項目
st.header("➕ 自訂保險項目")
custom_input = st.text_area("輸入自訂項目（每行一個，例如：旅平險、寵物險）", value="", key="custom_input")
custom_items = [i.strip() for i in custom_input.split("\n") if i.strip()]

for item in custom_items:
    st.subheader(f"🆕 {item}")
    col1, col2, col3, col4 = st.columns(4)
    multiplier = col1.number_input(f"{item} 建議倍數（年收入 × N）", min_value=0.0, value=1.0, step=0.1, key=f"{item}_multiplier")
    required = annual_income * multiplier
    existing = col2.number_input(f"{item} 已準備金額", value=0, step=10000, key=f"{item}_existing")
    gap = max(required - existing, 0)
    col3.metric(label="建議保額（元）", value=f"{int(required):,}")
    col4.metric(label="缺口金額（元）", value=f"{int(gap):,}")
    required_dict[item] = required
    existing_dict[item] = existing
    gap_dict[item] = gap

st.divider()

# 雷達圖
st.subheader("📈 雷達圖：建議 vs 已準備")
labels = list(required_dict.keys())
required_values = [required_dict[k] for k in labels]
existing_values = [existing_dict[k] for k in labels]

# 封閉雷達圖線條
labels += [labels[0]]
required_values += [required_values[0]]
existing_values += [existing_values[0]]

fig = go.Figure()

# 🔴 建議保額（紅線）
fig.add_trace(go.Scatterpolar(
    r=required_values,
    theta=labels,
    mode='lines+markers',
    name='建議保額',
    line=dict(color='red', width=3),
    marker=dict(color='red', size=6),
    fill=None
))

# 🔵 已準備金額（藍線）
fig.add_trace(go.Scatterpolar(
    r=existing_values,
    theta=labels,
    mode='lines+markers',
    name='已準備金額',
    line=dict(color='blue', width=3),
    marker=dict(color='blue', size=6),
    fill=None
))

fig.update_layout(
    polar=dict(radialaxis=dict(visible=True, tickfont=dict(size=10))),
    showlegend=True,
    height=600,
    margin=dict(t=30, b=30)
)

st.plotly_chart(fig, use_container_width=True)

# 智能診斷建議
st.subheader("🧠 智能診斷建議")

# 找出缺口最大的前幾項
sorted_gaps = sorted(gap_dict.items(), key=lambda x: x[1], reverse=True)
top_gaps = [item for item in sorted_gaps if item[1] > 0][:10]

for item, gap in top_gaps:
    st.warning(f"🔍 {item} 缺口金額為 {int(gap):,} 元，建議檢視是否需要補強保障")
st.success("✅ 分析完成！可與客戶進一步討論保障缺口與規劃方向。")
