import streamlit as st

st.set_page_config(page_title="收入支出表", page_icon="📆")
st.title("📆 收入支出記錄")

# 初始化 session_state
if "income" not in st.session_state:
    st.session_state.income = []
if "expense" not in st.session_state:
    st.session_state.expense = []

# 收入輸入區
st.header("💵 新增收入")
income_options = ["月薪", "年終獎金", "股利收入", "租金收入", "兼職收入", "其他"]
selected_income = st.selectbox("收入類型", income_options, key="selected_income")

if selected_income == "其他":
    income_name = st.text_input("自訂收入名稱", key="custom_income_name")
else:
    income_name = selected_income

income_value = st.number_input("收入金額", min_value=0.0, step=1000.0, key="income_value")
if st.button("新增收入"):
    st.session_state.income.append((income_name, income_value))
    st.success(f"✅ 已新增收入：{income_name} - ${income_value:,.0f}")

# 支出輸入區
st.header("💸 新增支出")
expense_options = ["房租", "生活費", "保險費", "教育費", "娛樂", "其他"]
selected_expense = st.selectbox("支出類型", expense_options, key="selected_expense")

if selected_expense == "其他":
    expense_name = st.text_input("自訂支出名稱", key="custom_expense_name")
else:
    expense_name = selected_expense

expense_value = st.number_input("支出金額", min_value=0.0, step=1000.0, key="expense_value")
if st.button("新增支出"):
    st.session_state.expense.append((expense_name, expense_value))
    st.success(f"✅ 已新增支出：{expense_name} - ${expense_value:,.0f}")

# 顯示結果
st.subheader("📋 收入列表")
total_income = sum([v for _, v in st.session_state.income])
for name, value in st.session_state.income:
    st.write(f"- {name}: ${value:,.0f}")
st.write(f"**總收入：${total_income:,.0f}**")

st.subheader("📋 支出列表")
total_expense = sum([v for _, v in st.session_state.expense])
for name, value in st.session_state.expense:
    st.write(f"- {name}: ${value:,.0f}")
st.write(f"**總支出：${total_expense:,.0f}**")

balance = total_income - total_expense
st.markdown(f"### 📈 本期結餘：${balance:,.0f}")
