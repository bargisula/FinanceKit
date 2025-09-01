# 💰 FinanceKit - 台灣理財工具包

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

> 🚀 完整的個人理財規劃工具包，使用 Streamlit 構建的互動式網頁應用

## 🎯 專案簡介

FinanceKit 是一套完整的台灣個人理財工具包，涵蓋資產管理、投資規劃、稅務計算、退休準備等各個面向。透過直觀的網頁介面，幫助使用者進行全方位的財務規劃。

## ✨ 功能模組

| 模組 | 功能說明 | 檔案名稱 |
|------|----------|----------|
| 🏦 **資產負債表** | 個人資產負債狀況追蹤 | `01_資產負債表.py` |
| 💸 **收入支出表** | 現金流量管理分析 | `02_收入支出表.py` |
| 🛡️ **生活準備金** | 緊急預備金規劃計算 | `03_生活準備金.py` |
| 🏠 **居住規劃** | 房屋購買租賃財務評估 | `04_居住規劃.py` |
| 🛡️ **保險規劃** | 風險管理與保險配置 | `05_保險規劃.py` |
| 📈 **理財新聞** | 市場資訊與投資動態 | `12_理財新聞.py` |
| 📊 **蒙地卡羅操作** | 投資風險模擬分析 | `15_蒙地卡羅操作.py` |
| 🎯 **退休金規劃** | 退休財務目標設定 | `16_退休金規劃.py` |
| 👨‍👩‍👧‍👦 **子女教育** | 教育金儲備規劃 | `17_子女教育.py` |
| 🧮 **稅務規劃** | 台灣稅負計算與優化 | `18_稅務規劃.py` |

## 🚀 快速開始

### 環境需求
- Python 3.8 或更高版本
- pip 套件管理器

### 安裝步驟

1. **克隆專案**
```bash
git clone https://github.com/bargisula/FinanceKit.git
cd FinanceKit
```

2. **建立虛擬環境** (建議)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **安裝相依套件**
```bash
pip install -r requirements.txt
```

4. **啟動應用**
```bash
streamlit run main.py
```

5. **開始使用**
   - 開啟瀏覽器前往 `http://localhost:8501`
   - 在左側選單選擇需要的理財工具
   - 開始您的理財規劃之旅！

## 📱 使用介面

### 主控台
- 🏠 **首頁** - 專案介紹與快速導航
- 📊 **工具選單** - 所有理財模組集中管理
- 🎨 **視覺化** - 圖表化顯示財務狀況

### 各模組特色
- 📈 **即時計算** - 輸入資料立即顯示結果
- 💡 **專業建議** - 基於財務理論的實用建議
- 📊 **視覺化圖表** - 清楚易懂的數據呈現
- 💾 **資料匯出** - 支援試算結果下載

## 🛠️ 技術架構

### 核心技術
- **Framework**: Streamlit
- **Language**: Python
- **Data**: Pandas, NumPy
- **Visualization**: Plotly, Matplotlib
- **UI**: Streamlit Components

### 專案結構
```
FinanceKit/
├── main.py                 # 主應用程式
├── requirements.txt        # Python 相依套件
├── pages/                  # Streamlit 頁面
│   ├── 01_資產負債表.py
│   ├── 02_收入支出表.py
│   ├── ...
│   └── 18_稅務規劃.py
├── data/                   # 資料目錄
├── venv/                   # 虛擬環境
└── README.md               # 專案說明
```

## 🎯 使用案例

### 💼 完整財務體檢
1. 使用「資產負債表」了解淨資產狀況
2. 透過「收入支出表」分析現金流
3. 計算「生活準備金」確保財務安全
4. 規劃「退休金」設定長期目標

### 🏠 購屋財務評估
1. 使用「居住規劃」評估購屋能力
2. 透過「稅務規劃」了解相關稅負
3. 調整「保險規劃」涵蓋房貸風險
4. 重新檢視「收入支出」資金配置

### 👨‍👩‍👧‍👦 家庭理財規劃
1. 建立完整的「資產負債表」
2. 規劃「子女教育」資金需求
3. 配置適當的「保險規劃」
4. 設定「退休金規劃」目標

## 🛡️ 隱私與安全

- 🔒 **本地運行** - 所有數據都在您的電腦上
- 🚫 **無資料蒐集** - 不會上傳任何個人資訊
- 💾 **資料控制** - 您完全掌控自己的財務資料

## 📜 免責聲明

⚠️ **重要提醒**
- 本工具僅供理財規劃參考使用
- 投資有風險，決策請謹慎評估
- 稅務計算僅為概算，實際以官方為準
- 重要財務決策建議諮詢專業顧問

## 🤝 貢獻指南

歡迎參與 FinanceKit 的開發！

### 如何貢獻
1. Fork 這個專案
2. 建立功能分支 (`git checkout -b feature/新功能`)
3. 提交變更 (`git commit -m '新增某功能'`)
4. 推送到分支 (`git push origin feature/新功能`)
5. 建立 Pull Request

## 📄 授權條款

本專案採用 [MIT License](LICENSE)

---

<div align="center">

**💰 FinanceKit - 讓理財變得簡單**

Made with ❤️ in Taiwan

[🌟 給個星星](https://github.com/bargisula/FinanceKit) • [🐛 回報問題](https://github.com/bargisula/FinanceKit/issues) • [💡 功能建議](https://github.com/bargisula/FinanceKit/discussions)

</div>
