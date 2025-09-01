import streamlit as st

st.set_page_config(page_title="資產負債表", page_icon="📊")
st.title("📊 資產負債表記錄")

# 初始化 session_state
if "assets" not in st.session_state:
    st.session_state.assets = []
if "liabilities" not in st.session_state:
    st.session_state.liabilities = []

# 資產輸入區
st.header("💰 新增資產")
asset_options = ["銀行存款", "股票/基金", "不動產", "保單現值", "加密貨幣", "其他"]
selected_asset = st.selectbox("資產類型", asset_options, key="selected_asset")

if selected_asset == "其他":
    asset_name = st.text_input("自訂資產名稱", key="custom_asset_name")
else:
    asset_name = selected_asset

asset_value = st.number_input("資產金額", min_value=0.0, step=1000.0, key="asset_value")
if st.button("新增資產"):
    st.session_state.assets.append((asset_name, asset_value))
    st.success(f"✅ 已新增資產：{asset_name} - ${asset_value:,.0f}")

# 負債輸入區
st.header("📉 新增負債")
liability_options = ["房貸", "信用卡未清", "車貸", "學貸", "其他"]
selected_liability = st.selectbox("負債類型", liability_options, key="selected_liability")

if selected_liability == "其他":
    liability_name = st.text_input("自訂負債名稱", key="custom_liability_name")
else:
    liability_name = selected_liability

liability_value = st.number_input("負債金額", min_value=0.0, step=1000.0, key="liability_value")
if st.button("新增負債"):
    st.session_state.liabilities.append((liability_name, liability_value))
    st.success(f"✅ 已新增負債：{liability_name} - ${liability_value:,.0f}")

# 顯示結果
st.subheader("📋 資產列表")
total_assets = sum([v for _, v in st.session_state.assets])
for name, value in st.session_state.assets:
    st.write(f"- {name}: ${value:,.0f}")
st.write(f"**總資產：${total_assets:,.0f}**")

st.subheader("📋 負債列表")
total_liabilities = sum([v for _, v in st.session_state.liabilities])
for name, value in st.session_state.liabilities:
    st.write(f"- {name}: ${value:,.0f}")
st.write(f"**總負債：${total_liabilities:,.0f}**")

net_worth = total_assets - total_liabilities
st.markdown(f"### 🧮 財務淨值：${net_worth:,.0f}")
