# main.py - 個人理財規劃系統母版
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

# 設定頁面配置
st.set_page_config(
    page_title="個人理財規劃系統",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定義 CSS 樣式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(90deg, #e3f2fd, #f3e5f5);
        border-radius: 10px;
    }
    
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    
    .warning-message {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    
    .sidebar-info {
        background-color: #e9ecef;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 初始化 session state
def init_session_state():
    """初始化所有必要的 session state 變數"""
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {
            # 基本資料
            'basic_info': {
                'name': '',
                'age': 30,
                'retirement_age': 65,
                'family_members': 1,
                'marital_status': '單身',
                'risk_tolerance': '中等'
            },
            
            # 資產
            'assets': {
                'cash': 0,           # 現金及存款
                'stocks': 0,         # 股票
                'bonds': 0,          # 債券
                'funds': 0,          # 基金
                'real_estate': 0,    # 不動產
                'other_assets': 0    # 其他資產
            },
            
            # 負債
            'liabilities': {
                'mortgage': 0,       # 房貸
                'car_loan': 0,       # 車貸
                'credit_card': 0,    # 信用卡債務
                'other_debt': 0      # 其他負債
            },
            
            # 收入（月）
            'income': {
                'salary': 0,         # 薪資收入
                'bonus': 0,          # 獎金收入（月平均）
                'investment_income': 0,  # 投資收入
                'other_income': 0    # 其他收入
            },
            
            # 支出（月）
            'expenses': {
                'housing': 0,        # 居住支出
                'food': 0,           # 飲食支出
                'transportation': 0, # 交通支出
                'entertainment': 0,  # 娛樂支出
                'insurance': 0,      # 保險支出
                'education': 0,      # 教育支出
                'healthcare': 0,     # 醫療支出
                'other_expenses': 0  # 其他支出
            },
            
            # 各項規劃
            'housing_plan': {},
            'education_plan': {},
            'retirement_plan': {},
            'investment_plan': {},
            'tax_plan': {},
            'insurance_plan': {},
            'emergency_fund': {}
        }
    
    # 初始化計算標記
    if 'calculations_updated' not in st.session_state:
        st.session_state.calculations_updated = {
            'housing': False,
            'education': False,
            'retirement': False,
            'investment': False,
            'tax': False,
            'insurance': False,
            'emergency': False
        }

# 工具函數
def calculate_loan_payment(principal, annual_rate, years):
    """計算貸款月付款"""
    if annual_rate == 0:
        return principal / (years * 12)
    monthly_rate = annual_rate / 12 / 100
    num_payments = years * 12
    return principal * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)

def calculate_future_value(present_value, annual_rate, years):
    """計算未來價值"""
    return present_value * (1 + annual_rate/100) ** years

def calculate_pmt(future_value, annual_rate, years):
    """計算為了達到未來價值所需的年度儲蓄金額"""
    if annual_rate == 0:
        return future_value / years
    return future_value * (annual_rate/100) / ((1 + annual_rate/100)**years - 1)

def calculate_pv_annuity(payment, annual_rate, years):
    """計算年金現值"""
    if annual_rate == 0:
        return payment * years
    return payment * (1 - (1 + annual_rate/100)**(-years)) / (annual_rate/100)

def calculate_fv_annuity(payment, annual_rate, years):
    """計算年金未來價值"""
    if annual_rate == 0:
        return payment * years
    return payment * (((1 + annual_rate/100)**years - 1) / (annual_rate/100))

def format_currency(amount):
    """格式化貨幣顯示"""
    return f"NT$ {amount:,.0f}"

def calculate_net_worth():
    """計算淨資產"""
    assets = st.session_state.user_data['assets']
    liabilities = st.session_state.user_data['liabilities']
    
    total_assets = sum(assets.values())
    total_liabilities = sum(liabilities.values())
    
    return total_assets - total_liabilities

def calculate_monthly_cash_flow():
    """計算月現金流"""
    income = st.session_state.user_data['income']
    expenses = st.session_state.user_data['expenses']
    
    total_income = sum(income.values())
    total_expenses = sum(expenses.values())
    
    return total_income - total_expenses

def get_financial_health_score():
    """計算財務健康分數"""
    score = 0
    max_score = 100
    
    # 現金流健康度 (25分)
    monthly_flow = calculate_monthly_cash_flow()
    total_income = sum(st.session_state.user_data['income'].values())
    if total_income > 0:
        flow_ratio = monthly_flow / total_income
        if flow_ratio >= 0.3:
            score += 25
        elif flow_ratio >= 0.2:
            score += 20
        elif flow_ratio >= 0.1:
            score += 15
        elif flow_ratio >= 0:
            score += 10
    
    # 資產負債比 (25分)
    net_worth = calculate_net_worth()
    total_assets = sum(st.session_state.user_data['assets'].values())
    if total_assets > 0:
        net_worth_ratio = net_worth / total_assets
        if net_worth_ratio >= 0.8:
            score += 25
        elif net_worth_ratio >= 0.6:
            score += 20
        elif net_worth_ratio >= 0.4:
            score += 15
        elif net_worth_ratio >= 0.2:
            score += 10
    
    # 緊急預備金 (25分)
    cash = st.session_state.user_data['assets']['cash']
    monthly_expenses = sum(st.session_state.user_data['expenses'].values())
    if monthly_expenses > 0:
        emergency_months = cash / monthly_expenses
        if emergency_months >= 6:
            score += 25
        elif emergency_months >= 3:
            score += 20
        elif emergency_months >= 1:
            score += 15
        elif emergency_months >= 0.5:
            score += 10
    
    # 投資多元化 (25分)
    assets = st.session_state.user_data['assets']
    non_cash_assets = ['stocks', 'bonds', 'funds', 'real_estate']
    diversified_assets = sum(1 for asset in non_cash_assets if assets[asset] > 0)
    
    if diversified_assets >= 3:
        score += 25
    elif diversified_assets >= 2:
        score += 20
    elif diversified_assets >= 1:
        score += 15
    
    return min(score, max_score)

# 主頁面內容
def show_main_page():
    """顯示主頁面"""
    st.markdown('<div class="main-header">💰 個人理財規劃系統</div>', unsafe_allow_html=True)
    
    # 檢查是否有基本資料
    if not st.session_state.user_data['basic_info']['name']:
        st.warning("📝 請先到「基本資料」頁面填寫您的基本資訊！")
        st.info("👈 請使用左側選單導航到各個功能頁面")
        return
    
    # 歡迎訊息
    name = st.session_state.user_data['basic_info']['name']
    st.markdown(f"### 👋 歡迎回來，{name}！")
    
    # 財務概覽
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        net_worth = calculate_net_worth()
        st.metric(
            label="淨資產",
            value=format_currency(net_worth),
            delta="總資產 - 總負債"
        )
    
    with col2:
        monthly_flow = calculate_monthly_cash_flow()
        st.metric(
            label="月現金流",
            value=format_currency(monthly_flow),
            delta="收入 - 支出"
        )
    
    with col3:
        total_income = sum(st.session_state.user_data['income'].values())
        st.metric(
            label="月收入",
            value=format_currency(total_income)
        )
    
    with col4:
        health_score = get_financial_health_score()
        st.metric(
            label="財務健康分數",
            value=f"{health_score}/100",
            delta="綜合評分"
        )
    
    # 財務健康建議
    st.subheader("📊 財務健康狀況")
    
    if health_score >= 80:
        st.success("🎉 恭喜！您的財務狀況非常健康！")
    elif health_score >= 60:
        st.info("👍 您的財務狀況良好，還有進步空間。")
    elif health_score >= 40:
        st.warning("⚠️ 您的財務狀況需要改善，建議檢視支出和投資規劃。")
    else:
        st.error("🚨 您的財務狀況需要立即關注！建議尋求專業理財建議。")
    
    # 進度條
    progress_bar = st.progress(health_score / 100)
    
    # 快速導航
    st.subheader("🚀 快速導航")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💎 管理資產負債", use_container_width=True):
            st.switch_page("pages/02_資產負債.py")
    
    with col2:
        if st.button("🏠 購屋規劃", use_container_width=True):
            st.switch_page("pages/04_居住規劃.py")
    
    with col3:
        if st.button("🧓 退休規劃", use_container_width=True):
            st.switch_page("pages/06_退休規劃.py")
    
    # 最近更新
    st.subheader("📈 規劃狀態")
    
    planning_status = [
        ("基本資料", "✅" if st.session_state.user_data['basic_info']['name'] else "❌", "完成" if st.session_state.user_data['basic_info']['name'] else "未完成"),
        ("資產負債", "✅" if sum(st.session_state.user_data['assets'].values()) > 0 else "❌", "已設定" if sum(st.session_state.user_data['assets'].values()) > 0 else "未設定"),
        ("收支狀況", "✅" if sum(st.session_state.user_data['income'].values()) > 0 else "❌", "已設定" if sum(st.session_state.user_data['income'].values()) > 0 else "未設定"),
        ("居住規劃", "✅" if st.session_state.calculations_updated['housing'] else "❌", "已規劃" if st.session_state.calculations_updated['housing'] else "未規劃"),
        ("教育金規劃", "✅" if st.session_state.calculations_updated['education'] else "❌", "已規劃" if st.session_state.calculations_updated['education'] else "未規劃"),
        ("退休規劃", "✅" if st.session_state.calculations_updated['retirement'] else "❌", "已規劃" if st.session_state.calculations_updated['retirement'] else "未規劃"),
        ("投資規劃", "✅" if st.session_state.calculations_updated['investment'] else "❌", "已規劃" if st.session_state.calculations_updated['investment'] else "未規劃"),
        ("保險規劃", "✅" if st.session_state.calculations_updated['insurance'] else "❌", "已規劃" if st.session_state.calculations_updated['insurance'] else "未規劃"),
    ]
    
    for item, status, description in planning_status:
        col1, col2, col3 = st.columns([2, 1, 2])
        with col1:
            st.write(f"**{item}**")
        with col2:
            st.write(status)
        with col3:
            st.write(description)

# 側邊欄
def show_sidebar():
    """顯示側邊欄"""
    with st.sidebar:
        st.markdown("### 🏦 理財規劃導航")
        
        # 使用者資訊
        if st.session_state.user_data['basic_info']['name']:
            st.markdown(f"**使用者：** {st.session_state.user_data['basic_info']['name']}")
            st.markdown(f"**年齡：** {st.session_state.user_data['basic_info']['age']} 歲")
            st.markdown("---")
        
        # 頁面導航說明
        st.markdown("""
        **📋 功能說明：**
        
        **基礎設定**
        - 基本資料：個人基本資訊
        - 資產負債：資產與負債管理
        - 收支狀況：收入支出記錄
        
        **理財規劃**
        - 居住規劃：購屋與貸款規劃
        - 教育金規劃：子女教育基金
        - 退休規劃：退休金準備
        - 投資規劃：投資組合配置
        - 稅務規劃：節稅與稅務最佳化
        - 保險規劃：風險保障配置
        - 緊急預備金：應急資金管理
        
        **報表分析**
        - 綜合報表：完整財務分析
        """)
        
        st.markdown("---")
        
        # 資料管理
        st.markdown("### 🔧 資料管理")
        
        if st.button("💾 匯出資料", use_container_width=True):
            # 這裡可以實作資料匯出功能
            st.info("資料匯出功能開發中...")
        
        if st.button("📥 匯入資料", use_container_width=True):
            # 這裡可以實作資料匯入功能
            st.info("資料匯入功能開發中...")
        
        if st.button("🗑️ 清除所有資料", use_container_width=True):
            if st.session_state.get('confirm_clear', False):
                # 清除資料
                for key in st.session_state.user_data.keys():
                    if isinstance(st.session_state.user_data[key], dict):
                        st.session_state.user_data[key].clear()
                        if key == 'basic_info':
                            st.session_state.user_data[key] = {
                                'name': '', 'age': 30, 'retirement_age': 65,
                                'family_members': 1, 'marital_status': '單身', 'risk_tolerance': '中等'
                            }
                        elif key == 'assets':
                            st.session_state.user_data[key] = {
                                'cash': 0, 'stocks': 0, 'bonds': 0, 'funds': 0, 'real_estate': 0, 'other_assets': 0
                            }
                        elif key == 'liabilities':
                            st.session_state.user_data[key] = {
                                'mortgage': 0, 'car_loan': 0, 'credit_card': 0, 'other_debt': 0
                            }
                        elif key == 'income':
                            st.session_state.user_data[key] = {
                                'salary': 0, 'bonus': 0, 'investment_income': 0, 'other_income': 0
                            }
                        elif key == 'expenses':
                            st.session_state.user_data[key] = {
                                'housing': 0, 'food': 0, 'transportation': 0, 'entertainment': 0, 
                                'insurance': 0, 'education': 0, 'healthcare': 0, 'other_expenses': 0
                            }
                
                st.session_state.calculations_updated = {key: False for key in st.session_state.calculations_updated.keys()}
                st.session_state.confirm_clear = False
                st.success("✅ 所有資料已清除！")
                st.rerun()
            else:
                st.session_state.confirm_clear = True
                st.warning("⚠️ 再次點擊確認清除所有資料")

# 主程式
def main():
    """主程式"""
    init_session_state()
    show_sidebar()
    show_main_page()
    
    # 頁面底部資訊
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        💰 個人理財規劃系統 | 協助您打造穩健的財務未來
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()