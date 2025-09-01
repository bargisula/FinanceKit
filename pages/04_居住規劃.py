# pages/04_居住規劃.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import requests
import json
import os

# 嘗試載入 dotenv，如果沒有安裝就跳過
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # 靜默處理

# 設定頁面
st.set_page_config(
    page_title="居住規劃 - 個人理財規劃系統",
    page_icon="🏠",
    layout="wide"
)

# 初始化 session state
if 'user_data' not in st.session_state:
    st.session_state.user_data = {
        'basic_info': {'name': '', 'age': 30, 'retirement_age': 65, 'family_members': 1, 'marital_status': '單身', 'risk_tolerance': '中等'},
        'assets': {'cash': 0, 'stocks': 0, 'bonds': 0, 'funds': 0, 'real_estate': 0, 'other_assets': 0},
        'liabilities': {'mortgage': 0, 'car_loan': 0, 'credit_card': 0, 'other_debt': 0},
        'income': {'salary': 0, 'bonus': 0, 'investment_income': 0, 'other_income': 0},
        'expenses': {'housing': 0, 'food': 0, 'transportation': 0, 'entertainment': 0, 'insurance': 0, 'education': 0, 'healthcare': 0, 'other_expenses': 0},
        'housing_plan': {}
    }

if 'calculations_updated' not in st.session_state:
    st.session_state.calculations_updated = {'housing': False}

if 'groq_conversation' not in st.session_state:
    st.session_state.groq_conversation = []
    st.session_state.conversation_count = 0

if 'housing_checklist' not in st.session_state:
    st.session_state.housing_checklist = {}

# Groq API 設定
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

def call_groq_api(messages, api_key):
    """調用 Groq API"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "mixtral-8x7b-32768",
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        return f"API 調用錯誤: {str(e)}"
    except (KeyError, json.JSONDecodeError) as e:
        return f"回應格式錯誤: {str(e)}"

# 工具函數
def calculate_loan_payment(principal, annual_rate, years):
    """計算貸款月付款"""
    if annual_rate == 0:
        return principal / (years * 12)
    monthly_rate = annual_rate / 12 / 100
    num_payments = years * 12
    return principal * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)

def calculate_total_interest(principal, annual_rate, years):
    """計算總利息"""
    monthly_payment = calculate_loan_payment(principal, annual_rate, years)
    return (monthly_payment * years * 12) - principal

def calculate_affordability_ratio(monthly_income, monthly_payment):
    """計算房貸負擔比例"""
    return (monthly_payment / monthly_income * 100) if monthly_income > 0 else 0

def format_currency(amount):
    """格式化貨幣顯示"""
    return f"NT$ {amount:,.0f}"

# 主標題
st.title("🏠 居住規劃")
st.markdown("---")

# 側邊欄 - Groq AI 助手
with st.sidebar:
    st.header("🤖 AI 理財助手")
    
    # 從環境變數取得 API Key
    groq_api_key = os.getenv('GROQ_API_KEY')
    
    if groq_api_key:
        st.success("✅ Groq API Key 已從環境變數載入")
        
        # 對話計數器
        st.write(f"對話次數: {st.session_state.conversation_count}/50")
        
        # 快速問題模板 - 移到表單外
        st.subheader("💡 快速諮詢")
        quick_questions = [
            "我的購屋預算合理嗎？",
            "現在是購屋的好時機嗎？",
            "固定利率和浮動利率該選哪個？",
            "頭期款比例多少比較適合？",
            "購屋後我的財務風險如何？"
        ]
        
        for i, question in enumerate(quick_questions):
            if st.button(question, key=f"quick_{i}", use_container_width=True):
                if st.session_state.conversation_count < 50:
                    # 準備用戶資料摘要
                    user_summary = f"""
                    用戶基本資料:
                    - 年齡: {st.session_state.user_data['basic_info'].get('age', '未設定')}歲
                    - 家庭成員: {st.session_state.user_data['basic_info'].get('family_members', '未設定')}人
                    - 風險承受度: {st.session_state.user_data['basic_info'].get('risk_tolerance', '未設定')}
                    - 月收入: {sum(st.session_state.user_data['income'].values()):,}元
                    - 月支出: {sum(st.session_state.user_data['expenses'].values()):,}元
                    - 現金資產: {st.session_state.user_data['assets'].get('cash', 0):,}元
                    - 目前負債: {sum(st.session_state.user_data['liabilities'].values()):,}元
                    
                    購屋規劃資料:
                    {st.session_state.user_data.get('housing_plan', {})}
                    """
                    
                    messages = [
                        {"role": "system", "content": "你是一位專業的房地產理財顧問，請根據用戶的財務狀況提供專業建議。回答要具體、實用，並考慮台灣的房地產市場環境。"},
                        {"role": "user", "content": f"{user_summary}\n\n問題: {question}"}
                    ]
                    
                    with st.spinner("AI 思考中..."):
                        response = call_groq_api(messages, groq_api_key)
                        st.session_state.groq_conversation.append({"user": question, "ai": response})
                        st.session_state.conversation_count += 1
                else:
                    st.warning("對話次數已達上限 (50次)")
        
        # 自訂問題輸入
        st.subheader("💬 自訂諮詢")
        
        with st.form("custom_question_form"):
            user_question = st.text_area("請輸入您的問題:", height=100)
            
            if st.form_submit_button("🚀 發送問題", use_container_width=True):
                if user_question and st.session_state.conversation_count < 50:
                    user_summary = f"""
                    用戶基本資料:
                    - 年齡: {st.session_state.user_data['basic_info'].get('age', '未設定')}歲
                    - 家庭成員: {st.session_state.user_data['basic_info'].get('family_members', '未設定')}人
                    - 風險承受度: {st.session_state.user_data['basic_info'].get('risk_tolerance', '未設定')}
                    - 月收入: {sum(st.session_state.user_data['income'].values()):,}元
                    - 月支出: {sum(st.session_state.user_data['expenses'].values()):,}元
                    - 現金資產: {st.session_state.user_data['assets'].get('cash', 0):,}元
                    - 目前負債: {sum(st.session_state.user_data['liabilities'].values()):,}元
                    
                    購屋規劃資料:
                    {st.session_state.user_data.get('housing_plan', {})}
                    """
                    
                    # 保留最近5輪對話作為上下文
                    context_messages = []
                    for conv in st.session_state.groq_conversation[-5:]:
                        context_messages.extend([
                            {"role": "user", "content": conv["user"]},
                            {"role": "assistant", "content": conv["ai"]}
                        ])
                    
                    messages = [
                        {"role": "system", "content": "你是一位專業的房地產理財顧問，請根據用戶的財務狀況提供專業建議。"}
                    ] + context_messages + [
                        {"role": "user", "content": f"{user_summary}\n\n問題: {user_question}"}
                    ]
                    
                    with st.spinner("AI 思考中..."):
                        response = call_groq_api(messages, groq_api_key)
                        st.session_state.groq_conversation.append({"user": user_question, "ai": response})
                        st.session_state.conversation_count += 1
                elif st.session_state.conversation_count >= 50:
                    st.warning("對話次數已達上限 (50次)")
        
        # 清除對話
        if st.button("🗑️ 清除對話記錄", use_container_width=True):
            st.session_state.groq_conversation = []
            st.session_state.conversation_count = 0
            st.success("對話記錄已清除")
    else:
        st.warning("⚠️ 未找到 Groq API Key")
        with st.expander("📖 如何設定 API Key"):
            st.markdown("""
            **設定 Groq API Key：**
            
            1. 前往 [Groq Console](https://console.groq.com/)
            2. 註冊或登入帳號
            3. 在 API Keys 頁面產生新的 API Key
            4. 設定環境變數或創建 .env 檔案：
               ```
               GROQ_API_KEY=your_key_here
               ```
            5. 重新啟動應用程式
            """)

# 主要內容區域
col1, col2 = st.columns([2, 1])

with col1:
    # 購屋目標設定
    st.header("📌 購屋目標設定")
    
    with st.form("housing_goals_form"):
        col_a, col_b = st.columns(2)
        
        with col_a:
            purchase_purpose = st.selectbox(
                "購屋動機",
                ["自住", "投資", "自住兼投資"],
                index=["自住", "投資", "自住兼投資"].index(
                    st.session_state.user_data['housing_plan'].get('purchase_purpose', '自住'))
            )
            
            location_preference = st.text_input(
                "期望地點",
                value=st.session_state.user_data['housing_plan'].get('location_preference', ''),
                placeholder="例：台北市大安區、新竹科學園區..."
            )
            
            property_type = st.selectbox(
                "房屋類型",
                ["公寓", "大樓", "透天", "華廈", "別墅"],
                index=["公寓", "大樓", "透天", "華廈", "別墅"].index(
                    st.session_state.user_data['housing_plan'].get('property_type', '大樓'))
            )
        
        with col_b:
            desired_size = st.number_input(
                "期望坪數",
                min_value=10,
                max_value=200,
                value=st.session_state.user_data['housing_plan'].get('desired_size', 30),
                step=1
            )
            
            rooms = st.selectbox(
                "房間數",
                ["1房", "2房", "3房", "4房", "5房以上"],
                index=["1房", "2房", "3房", "4房", "5房以上"].index(
                    st.session_state.user_data['housing_plan'].get('rooms', '3房'))
            )
            
            timeline = st.selectbox(
                "購屋時程",
                ["6個月內", "1年內", "2年內", "3年內", "5年內"],
                index=["6個月內", "1年內", "2年內", "3年內", "5年內"].index(
                    st.session_state.user_data['housing_plan'].get('timeline', '2年內'))
            )
        
        # 生活機能需求
        st.subheader("🌟 生活機能需求")
        amenities = st.multiselect(
            "重要的生活機能（可複選）",
            ["捷運站", "公車站", "學校", "醫院", "購物中心", "公園", "市場", "停車場", "健身房", "便利商店"],
            default=st.session_state.user_data['housing_plan'].get('amenities', [])
        )
        
        # 特殊需求
        special_requirements = st.text_area(
            "特殊需求或備註",
            value=st.session_state.user_data['housing_plan'].get('special_requirements', ''),
            placeholder="例：寵物友善、無障礙空間、景觀佳、安全性高...",
            height=80
        )
        
        if st.form_submit_button("💾 儲存購屋目標", use_container_width=True):
            st.session_state.user_data['housing_plan'].update({
                'purchase_purpose': purchase_purpose,
                'location_preference': location_preference,
                'property_type': property_type,
                'desired_size': desired_size,
                'rooms': rooms,
                'timeline': timeline,
                'amenities': amenities,
                'special_requirements': special_requirements
            })
            st.success("✅ 購屋目標已儲存！")

    st.markdown("---")

    # 購屋預算評估
    st.header("💰 購屋預算評估")
    
    with st.form("budget_assessment_form"):
        col_a, col_b = st.columns(2)
        
        with col_a:
            house_price = st.number_input(
                "目標房屋總價 (萬元)",
                min_value=0.0,
                max_value=10000.0,
                value=float(st.session_state.user_data['housing_plan'].get('house_price', 1000000)) / 10000,
                step=50.0,
                help="包含房屋本體及相關費用"
            ) * 10000
            
            down_payment_ratio = st.slider(
                "頭期款比例 (%)",
                min_value=10,
                max_value=50,
                value=st.session_state.user_data['housing_plan'].get('down_payment_ratio', 20),
                step=5,
                help="一般建議20-30%"
            )
            
            current_savings = st.number_input(
                "目前購屋存款 (萬元)",
                min_value=0.0,
                value=float(st.session_state.user_data['housing_plan'].get('current_savings', 0)) / 10000,
                step=10.0
            ) * 10000
        
        with col_b:
            monthly_savings = st.number_input(
                "每月購屋儲蓄",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('monthly_savings', 0),
                step=1000,
                help="專門為購屋準備的月儲蓄金額"
            )
            
            monthly_income = sum(st.session_state.user_data['income'].values())
            max_affordable_payment = st.number_input(
                f"可負擔月付額上限 (建議不超過月收入1/3: {int(monthly_income//3):,})",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('max_affordable_payment', int(monthly_income//3)),
                step=1000,
                help="包含本金、利息、管理費、稅金等所有月支出"
            )
        
        # 詳細稅費計算區
        st.subheader("🧾 購屋相關稅費明細")
        
        col_tax1, col_tax2 = st.columns(2)
        
        with col_tax1:
            st.write("**🏛️ 政府稅費**")
            
            deed_tax_rate = st.slider(
                "契稅稅率 (%)",
                min_value=1.0,
                max_value=6.0,
                value=st.session_state.user_data['housing_plan'].get('deed_tax_rate', 6.0),
                step=0.1,
                help="房屋評定現值 × 6%，一般約為房價的1-2%"
            )
            
            stamp_tax_rate = st.number_input(
                "印花稅稅率 (%)",
                min_value=0.0,
                max_value=1.0,
                value=st.session_state.user_data['housing_plan'].get('stamp_tax_rate', 0.1),
                step=0.01,
                help="契約金額 × 0.1%"
            )
            
            registration_fee = st.number_input(
                "登記規費 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('registration_fee', 2000),
                step=500,
                help="不動產產權移轉登記費，約1,000-3,000元"
            )
        
        with col_tax2:
            st.write("**💼 服務費用**")
            
            notary_fee = st.number_input(
                "代書費 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('notary_fee', 20000),
                step=5000,
                help="包含過戶、貸款申請、契約撰寫等，約10,000-30,000元"
            )
            
            broker_fee_rate = st.slider(
                "房仲服務費率 (%)",
                min_value=0.0,
                max_value=4.0,
                value=st.session_state.user_data['housing_plan'].get('broker_fee_rate', 2.0),
                step=0.1,
                help="房價比例，一般為1-2%，買方負擔"
            )
            
            other_misc_fee = st.number_input(
                "其他雜費 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('other_misc_fee', 10000),
                step=5000,
                help="搬家費等基本雜費"
            )
        
        # 裝修費用詳細規劃
        st.subheader("🛠️ 裝修費用規劃")
        
        house_condition = st.selectbox(
            "房屋現況",
            ["毛胚屋", "中古屋（需大幅整修）", "中古屋（簡單整修）", "新成屋", "精裝屋"],
            index=["毛胚屋", "中古屋（需大幅整修）", "中古屋（簡單整修）", "新成屋", "精裝屋"].index(
                st.session_state.user_data['housing_plan'].get('house_condition', '中古屋（需大幅整修）'))
        )
        
        decoration_level = st.selectbox(
            "裝修等級",
            ["經濟型", "舒適型", "豪華型", "頂級型"],
            index=["經濟型", "舒適型", "豪華型", "頂級型"].index(
                st.session_state.user_data['housing_plan'].get('decoration_level', '舒適型'))
        )
        
        col_deco1, col_deco2, col_deco3 = st.columns(3)
        
        with col_deco1:
            st.write("**🔨 基礎工程**")
            
            plumbing_electrical = st.number_input(
                "水電工程 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('plumbing_electrical', 150000),
                step=10000,
                help="重新配線、水管更新、弱電配置等"
            )
            
            masonry_work = st.number_input(
                "泥作工程 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('masonry_work', 120000),
                step=10000,
                help="拆除、砌磚、貼磁磚、防水等"
            )
            
            carpentry_work = st.number_input(
                "木作工程 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('carpentry_work', 200000),
                step=10000,
                help="櫃體製作、天花板、隔間等"
            )
            
            painting_work = st.number_input(
                "油漆工程 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('painting_work', 50000),
                step=5000,
                help="牆面、天花板油漆粉刷"
            )
        
        with col_deco2:
            st.write("**🏠 空間設備**")
            
            kitchen_equipment = st.number_input(
                "廚房設備 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('kitchen_equipment', 150000),
                step=10000,
                help="廚具、中島、抽油煙機、瓦斯爐等"
            )
            
            bathroom_equipment = st.number_input(
                "衛浴設備 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('bathroom_equipment', 80000),
                step=5000,
                help="馬桶、洗手台、淋浴設備、浴缸等"
            )
            
            air_conditioning = st.number_input(
                "空調系統 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('air_conditioning', 100000),
                step=10000,
                help="分離式冷氣、中央空調等"
            )
            
            flooring_materials = st.number_input(
                "地板材料 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('flooring_materials', 80000),
                step=10000,
                help="木地板、磁磚、地毯等"
            )
        
        with col_deco3:
            st.write("**🛋️ 家具家電**")
            
            living_room_furniture = st.number_input(
                "客廳家具 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('living_room_furniture', 100000),
                step=10000,
                help="沙發、茶几、電視櫃、餐桌椅等"
            )
            
            bedroom_furniture = st.number_input(
                "臥室家具 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('bedroom_furniture', 80000),
                step=10000,
                help="床組、衣櫃、梳妝台等"
            )
            
            major_appliances = st.number_input(
                "大型家電 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('major_appliances', 120000),
                step=10000,
                help="冰箱、洗衣機、電視、烘衣機等"
            )
            
            small_appliances = st.number_input(
                "小型家電及用品 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('small_appliances', 50000),
                step=5000,
                help="微波爐、吸塵器、電鍋、寢具、窗簾等"
            )
        
        # 其他裝修費用
        col_extra1, col_extra2 = st.columns(2)
        
        with col_extra1:
            design_fee = st.number_input(
                "設計費 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('design_fee', 100000),
                step=10000,
                help="室內設計師費用，約總工程款10-15%"
            )
            
            supervision_fee = st.number_input(
                "監工費 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('supervision_fee', 30000),
                step=5000,
                help="工程監督管理費用"
            )
        
        with col_extra2:
            decoration_misc = st.number_input(
                "裝修雜費 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('decoration_misc', 20000),
                step=5000,
                help="清潔費、搬運費、臨時支出等"
            )
            
            contingency_budget = st.number_input(
                "緊急預算 (元)",
                min_value=0,
                value=st.session_state.user_data['housing_plan'].get('contingency_budget', 50000),
                step=10000,
                help="預留意外支出，建議為裝修總價5-10%"
            )
        
        if st.form_submit_button("💰 計算預算評估", use_container_width=True):
            # 計算頭期款和貸款金額
            down_payment = house_price * down_payment_ratio / 100
            loan_amount = house_price - down_payment
            
            # 詳細稅費計算
            house_assessed_value = house_price * 0.65  # 假設評定現值為房價65%
            deed_tax = house_assessed_value * deed_tax_rate / 100
            stamp_tax = house_price * stamp_tax_rate / 100
            broker_fee = house_price * broker_fee_rate / 100
            
            # 計算裝修費用總計
            decoration_costs = {
                'basic_work': plumbing_electrical + masonry_work + carpentry_work + painting_work,
                'space_equipment': kitchen_equipment + bathroom_equipment + air_conditioning + flooring_materials,
                'furniture_appliances': living_room_furniture + bedroom_furniture + major_appliances + small_appliances,
                'design_supervision': design_fee + supervision_fee + decoration_misc + contingency_budget
            }
            
            total_decoration_cost = sum(decoration_costs.values())
            
            # 總稅費和服務費
            total_taxes = deed_tax + stamp_tax + registration_fee
            total_service_fees = notary_fee + broker_fee + other_misc_fee
            
            # 總其他費用（包含裝修）
            other_costs = total_taxes + total_service_fees + total_decoration_cost
            
            # 總預付成本
            total_upfront_cost = down_payment + other_costs
            
            # 計算儲蓄時間
            savings_gap = max(0, total_upfront_cost - current_savings)
            months_needed = (savings_gap / monthly_savings) if monthly_savings > 0 else float('inf')
            
            # 儲存計算結果
            st.session_state.user_data['housing_plan'].update({
                'house_price': house_price,
                'down_payment_ratio': down_payment_ratio,
                'current_savings': current_savings,
                'monthly_savings': monthly_savings,
                'max_affordable_payment': max_affordable_payment,
                
                # 稅費相關
                'deed_tax_rate': deed_tax_rate,
                'stamp_tax_rate': stamp_tax_rate,
                'registration_fee': registration_fee,
                'notary_fee': notary_fee,
                'broker_fee_rate': broker_fee_rate,
                'other_misc_fee': other_misc_fee,
                
                # 裝修相關
                'house_condition': house_condition,
                'decoration_level': decoration_level,
                'plumbing_electrical': plumbing_electrical,
                'masonry_work': masonry_work,
                'carpentry_work': carpentry_work,
                'painting_work': painting_work,
                'kitchen_equipment': kitchen_equipment,
                'bathroom_equipment': bathroom_equipment,
                'air_conditioning': air_conditioning,
                'flooring_materials': flooring_materials,
                'living_room_furniture': living_room_furniture,
                'bedroom_furniture': bedroom_furniture,
                'major_appliances': major_appliances,
                'small_appliances': small_appliances,
                'design_fee': design_fee,
                'supervision_fee': supervision_fee,
                'decoration_misc': decoration_misc,
                'contingency_budget': contingency_budget,
                
                # 計算結果
                'down_payment': down_payment,
                'loan_amount': loan_amount,
                'house_assessed_value': house_assessed_value,
                'deed_tax': deed_tax,
                'stamp_tax': stamp_tax,
                'broker_fee': broker_fee,
                'decoration_costs': decoration_costs,
                'total_decoration_cost': total_decoration_cost,
                'total_taxes': total_taxes,
                'total_service_fees': total_service_fees,
                'other_costs': other_costs,
                'total_upfront_cost': total_upfront_cost,
                'savings_gap': savings_gap,
                'months_needed': months_needed
            })
            
            st.success("預算評估已完成！")

    # 裝修預算建議按鈕（獨立功能）
    if st.button("根據房屋狀況建議裝修預算", use_container_width=True):
        house_size = st.session_state.user_data['housing_plan'].get('desired_size', 30)
        current_condition = st.session_state.user_data['housing_plan'].get('house_condition', '中古屋（需大幅整修）')
        current_level = st.session_state.user_data['housing_plan'].get('decoration_level', '舒適型')
        
        # 建議預算表（每坪）
        budget_suggestions = {
            "毛胚屋": {
                "經濟型": 60000, "舒適型": 90000, "豪華型": 150000, "頂級型": 250000
            },
            "中古屋（需大幅整修）": {
                "經濟型": 50000, "舒適型": 80000, "豪華型": 120000, "頂級型": 200000
            },
            "中古屋（簡單整修）": {
                "經濟型": 30000, "舒適型": 50000, "豪華型": 80000, "頂級型": 120000
            },
            "新成屋": {
                "經濟型": 20000, "舒適型": 35000, "豪華型": 60000, "頂級型": 100000
            },
            "精裝屋": {
                "經濟型": 10000, "舒適型": 20000, "豪華型": 35000, "頂級型": 60000
            }
        }
        
        suggested_total = budget_suggestions[current_condition][current_level] * house_size
        
        st.info(f"""
        **裝修預算建議**
        
        **房屋狀況**: {current_condition}  
        **裝修等級**: {current_level}  
        **房屋坪數**: {house_size} 坪  
        
        **建議總預算**: {format_currency(suggested_total)}  
        **每坪單價**: {format_currency(budget_suggestions[current_condition][current_level])}
        
        此建議僅供參考，實際費用會因材料選擇、工法複雜度而有差異。
        """)

    st.markdown("---")

    # 房貸規劃
    st.header("房貸規劃評估")
    
    if st.session_state.user_data['housing_plan'].get('loan_amount', 0) > 0:
        with st.form("loan_planning_form"):
            col_a, col_b = st.columns(2)
            
            with col_a:
                loan_years = st.selectbox(
                    "貸款年限",
                    [20, 25, 30, 35, 40],
                    index=[20, 25, 30, 35, 40].index(
                        st.session_state.user_data['housing_plan'].get('loan_years', 30))
                )
                
                interest_rate_type = st.radio(
                    "利率類型",
                    ["固定利率", "浮動利率", "混合利率"],
                    index=["固定利率", "浮動利率", "混合利率"].index(
                        st.session_state.user_data['housing_plan'].get('interest_rate_type', '浮動利率'))
                )
                
                if interest_rate_type == "混合利率":
                    fixed_years = st.selectbox("前幾年固定利率", [1, 2, 3, 5], 
                                             index=[1, 2, 3, 5].index(
                                                 st.session_state.user_data['housing_plan'].get('fixed_years', 2)))
                else:
                    fixed_years = 0
            
            with col_b:
                if interest_rate_type == "固定利率":
                    interest_rate = st.number_input(
                        "固定利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=st.session_state.user_data['housing_plan'].get('interest_rate', 2.5),
                        step=0.1
                    )
                elif interest_rate_type == "浮動利率":
                    interest_rate = st.number_input(
                        "當前浮動利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=st.session_state.user_data['housing_plan'].get('interest_rate', 2.0),
                        step=0.1
                    )
                else:  # 混合利率
                    fixed_rate = st.number_input(
                        f"前{fixed_years}年固定利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=st.session_state.user_data['housing_plan'].get('fixed_rate', 1.8),
                        step=0.1
                    )
                    floating_rate = st.number_input(
                        f"第{fixed_years+1}年後浮動利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=st.session_state.user_data['housing_plan'].get('floating_rate', 2.2),
                        step=0.1
                    )
                    interest_rate = fixed_rate  # 先用固定利率計算
                
                repayment_method = st.radio(
                    "還款方式",
                    ["本息平均攤還", "本金平均攤還"],
                    index=["本息平均攤還", "本金平均攤還"].index(
                        st.session_state.user_data['housing_plan'].get('repayment_method', '本息平均攤還')),
                    help="本息平均：每月繳款金額固定\n本金平均：每月繳款金額遞減"
                )
            
            if st.form_submit_button("計算房貸方案", use_container_width=True):
                loan_amount = st.session_state.user_data['housing_plan']['loan_amount']
                
                # 計算月付金額
                if repayment_method == "本息平均攤還":
                    monthly_payment = calculate_loan_payment(loan_amount, interest_rate, loan_years)
                    total_interest = calculate_total_interest(loan_amount, interest_rate, loan_years)
                else:  # 本金平均攤還
                    monthly_principal = loan_amount / (loan_years * 12)
                    first_month_interest = loan_amount * (interest_rate / 100 / 12)
                    monthly_payment = monthly_principal + first_month_interest
                    total_interest = loan_amount * (interest_rate / 100) * loan_years / 2
                
                # 計算負擔比例
                monthly_income = sum(st.session_state.user_data['income'].values())
                affordability_ratio = calculate_affordability_ratio(monthly_income, monthly_payment)
                
                # 儲存計算結果
                st.session_state.user_data['housing_plan'].update({
                    'loan_years': loan_years,
                    'interest_rate_type': interest_rate_type,
                    'interest_rate': interest_rate,
                    'repayment_method': repayment_method,
                    'monthly_payment': monthly_payment,
                    'total_interest': total_interest,
                    'affordability_ratio': affordability_ratio,
                    'total_payment': loan_amount + total_interest
                })
                
                if interest_rate_type == "混合利率":
                    st.session_state.user_data['housing_plan'].update({
                        'fixed_years': fixed_years,
                        'fixed_rate': fixed_rate,
                        'floating_rate': floating_rate
                    })
                
                st.session_state.calculations_updated['housing'] = True
                st.success("房貸規劃已完成！")
    else:
        st.info("請先完成購屋預算評估")

with col2:
    # 顯示計算結果
    if st.session_state.user_data['housing_plan'].get('house_price', 0) > 0:
        st.subheader("購屋計算結果")
        
        data = st.session_state.user_data['housing_plan']
        
        # 基本資訊卡片
        st.metric("房屋總價", format_currency(data.get('house_price', 0)))
        st.metric("頭期款需求", format_currency(data.get('down_payment', 0)))
        st.metric("總準備金", format_currency(data.get('total_upfront_cost', 0)))
        
        # 儲蓄進度
        if data.get('savings_gap', 0) > 0:
            st.metric("還需儲蓄", format_currency(data.get('savings_gap', 0)))
            months = data.get('months_needed', 0)
            if months != float('inf') and months > 0:
                years = months / 12
                if years >= 1:
                    st.metric("達成時間", f"{years:.1f} 年")
                else:
                    st.metric("達成時間", f"{months:.1f} 個月")
            else:
                st.error("無法達成")
                st.caption("請增加月儲蓄金額")
        else:
            st.success("資金充足！")
        
        # 房貸資訊
        if data.get('monthly_payment', 0) > 0:
            st.markdown("---")
            st.subheader("房貸資訊")
            
            st.metric("貸款金額", format_currency(data.get('loan_amount', 0)))
            st.metric("月付金額", format_currency(data.get('monthly_payment', 0)))
            st.metric("總利息", format_currency(data.get('total_interest', 0)))
            st.metric("總還款", format_currency(data.get('total_payment', 0)))
            
            # 負擔比例警示
            ratio = data.get('affordability_ratio', 0)
            if ratio <= 30:
                st.success(f"負擔比例: {ratio:.1f}%")
                st.caption("(健康範圍)")
            elif ratio <= 40:
                st.warning(f"負擔比例: {ratio:.1f}%")
                st.caption("(稍微偏高)")
            else:
                st.error(f"負擔比例: {ratio:.1f}%")
                st.caption("(風險過高)")

# AI 對話顯示區域
if st.session_state.groq_conversation:
    st.markdown("---")
    st.header("AI 諮詢對話記錄")
    
    # 顯示最近的對話
    for i, conversation in enumerate(reversed(st.session_state.groq_conversation[-3:])):
        conversation_num = len(st.session_state.groq_conversation) - i
        with st.expander(f"對話 {conversation_num}: {conversation['user'][:40]}..."):
            st.write("**您的問題:**")
            st.write(conversation['user'])
            st.write("")
            st.write("**AI 回答:**")
            st.write(conversation['ai'])

# 購屋準備檢核清單
st.markdown("---")
st.header("購屋準備檢核清單")

# 定義檢核清單
checklist_categories = [
    ("資金準備", [
        ("頭期款資金充足", "確保有足夠的頭期款，建議不要把所有存款都用完"),
        ("稅費與雜費預算", "契稅、印花稅、代書費、房仲費等額外費用"),
        ("裝修資金規劃", "詳細評估裝修需求，包含基礎工程、設備、家具家電"),
        ("緊急備用金保留", "購屋後仍要保有3-6個月生活費的緊急備用金"),
        ("後續月付能力", "確認月付款不超過月收入1/3")
    ]),
    ("貸款準備", [
        ("信用紀錄查詢", "向聯徵中心查詢個人信用報告，確保紀錄良好"),
        ("收入證明準備", "薪資證明、所得清單、營業人還需營利事業登記證"),
        ("財力證明文件", "存款證明、投資證明、不動產權狀等"),
        ("貸款銀行比較", "比較各家銀行的利率、手續費、寬限期等條件"),
        ("保證人準備", "如需保證人，提前與保證人溝通")
    ]),
    ("看屋準備", [
        ("鎖定目標區域", "確定期望的地點、交通便利性、生活機能"),
        ("了解市場行情", "研究該區域的成交價格、租金行情"),
        ("預約看屋時間", "安排平日、假日不同時段看屋，了解環境差異"),
        ("準備看屋檢核", "檢查屋況、採光、通風、水電、管理等"),
        ("了解社區狀況", "管理費、住戶素質、未來規劃等")
    ]),
    ("裝修規劃", [
        ("評估房屋現況", "確認房屋結構、水電管線、需要整修的部分"),
        ("確定裝修預算", "根據房屋狀況和個人需求制定合理預算"),
        ("選擇裝修方式", "決定自行發包、統包或找設計師"),
        ("比較裝修廠商", "取得多家報價，比較施工品質和價格"),
        ("確認裝修時程", "安排施工順序，預估完工時間和入住日期")
    ]),
    ("法律程序", [
        ("了解買賣流程", "簽約、用印、完稅、過戶等完整流程"),
        ("準備所需文件", "身分證、印鑑證明、戶籍謄本等"),
        ("尋找信任代書", "比較代書費用、服務內容、過往經驗"),
        ("保險規劃準備", "火險、地震險、房貸壽險等保障"),
        ("稅務規劃了解", "房屋稅、地價稅、綜所稅申報等")
    ]),
    ("風險控管", [
        ("房貸壽險評估", "確保貸款期間有足夠保障，避免家人負擔"),
        ("失能保障檢視", "若一旦無法工作時的收入保障"),
        ("利率風險準備", "了解升息對月付金的影響，預留緩衝"),
        ("房價風險認知", "了解房地產市場循環，做好心理準備"),
        ("流動性風險", "房地產變現不易，避免過度槓桿")
    ])
]

total_items = sum(len(items) for _, items in checklist_categories)
completed_items = sum(1 for key, value in st.session_state.housing_checklist.items() if value)

# 進度顯示
progress = completed_items / total_items if total_items > 0 else 0
st.progress(progress)
st.write(f"完成進度: {completed_items}/{total_items} ({progress*100:.1f}%)")

# 顯示各類別檢核項目
for category_name, items in checklist_categories:
    with st.expander(category_name, expanded=completed_items < total_items * 0.3):
        category_completed = 0
        category_total = len(items)
        
        for item_name, item_description in items:
            item_key = f"{category_name}_{item_name}"
            
            col_check, col_desc = st.columns([1, 4])
            
            with col_check:
                checked = st.checkbox(
                    "",
                    value=st.session_state.housing_checklist.get(item_key, False),
                    key=f"check_{item_key}"
                )
                st.session_state.housing_checklist[item_key] = checked
                
                if checked:
                    category_completed += 1
            
            with col_desc:
                if checked:
                    st.markdown(f"**{item_name}**")
                    st.caption(f"✓ {item_description}")
                else:
                    st.markdown(f"**{item_name}**")
                    st.caption(item_description)
        
        # 類別完成度
        category_progress = category_completed / category_total if category_total > 0 else 0
        st.write(f"**{category_name} 完成度: {category_completed}/{category_total} ({category_progress*100:.0f}%)**")

# 完成度建議
st.markdown("---")
if progress >= 0.8:
    st.success("您的購屋準備工作已經相當完善，可以開始積極看屋了！")
elif progress >= 0.6:
    st.info("您的準備工作進展良好，建議完善剩餘項目後再進行購屋。")
elif progress >= 0.3:
    st.warning("還有一些重要準備工作需要完成，建議先完善基礎準備再開始看屋。")
else:
    st.error("購屋準備工作仍需加強，建議從資金準備和貸款準備開始。")

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回收支狀況", use_container_width=True):
        try:
            st.switch_page("pages/03_收支狀況.py")
        except:
            st.info("收支狀況頁面尚未建立")

with col2:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col3:
    if st.button("前往教育金規劃", use_container_width=True):
        try:
            st.switch_page("pages/05_教育金規劃.py")
        except:
            st.info("教育金規劃頁面尚未建立")