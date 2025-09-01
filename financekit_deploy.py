#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FinanceKit - Python 一鍵部署腳本
目標倉庫: https://github.com/bargisula/FinanceKit
作者: FinanceKit Team
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
import json

class Colors:
    """終端機顏色定義"""
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    PURPLE = '\033[0;35m'
    CYAN = '\033[0;36m'
    WHITE = '\033[1;37m'
    NC = '\033[0m'  # No Color

class FinanceKitDeployer:
    """FinanceKit 部署工具"""
    
    def __init__(self):
        self.repo_url = "https://github.com/bargisula/FinanceKit.git"
        self.commit_message = "🚀 FinanceKit - 完整理財工具包部署"
        self.current_dir = Path.cwd()
        
    def print_colored(self, message, color=Colors.WHITE):
        """印出彩色文字"""
        print(f"{color}{message}{Colors.NC}")
        
    def print_header(self):
        """印出標題"""
        self.print_colored("=" * 50, Colors.PURPLE)
        self.print_colored("💰 FinanceKit 理財工具包部署工具", Colors.PURPLE)
        self.print_colored("📊 Python 自動化部署腳本", Colors.PURPLE)
        self.print_colored("=" * 50, Colors.PURPLE)
        print()
        
    def check_requirements(self):
        """檢查必要檔案和環境"""
        self.print_colored("🔍 檢查部署環境...", Colors.YELLOW)
        
        # 檢查 Git
        try:
            subprocess.run(["git", "--version"], capture_output=True, check=True)
            self.print_colored("✅ Git 已安裝", Colors.GREEN)
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.print_colored("❌ 請先安裝 Git", Colors.RED)
            sys.exit(1)
            
        # 檢查必要檔案
        required_files = ["main.py", "requirements.txt"]
        missing_files = []
        
        for file in required_files:
            if not Path(file).exists():
                missing_files.append(file)
                
        if missing_files:
            self.print_colored(f"❌ 缺少必要檔案: {', '.join(missing_files)}", Colors.RED)
            sys.exit(1)
            
        # 檢查 pages 目錄
        if not Path("pages").exists():
            self.print_colored("❌ 找不到 pages 目錄", Colors.RED)
            self.print_colored("請確認 Streamlit 頁面檔案在 pages/ 目錄中", Colors.YELLOW)
            sys.exit(1)
            
        self.print_colored("✅ 檔案檢查通過", Colors.GREEN)
        print()
        
    def create_gitignore(self):
        """創建 .gitignore 檔案"""
        self.print_colored("📄 創建 .gitignore 檔案...", Colors.YELLOW)
        
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
venv/
env/
ENV/
.env
.venv

# Streamlit
.streamlit/

# Cache
data_cache/
*.cache

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
*.log

# Data files
*.csv
*.xlsx
*.json
data/
temp/

# Font files (if not needed in repo)
*.ttf
*.otf
*.woff
*.woff2

# Temporary files
*.tmp
*.temp
"""
        
        with open('.gitignore', 'w', encoding='utf-8') as f:
            f.write(gitignore_content)
            
        self.print_colored("✅ .gitignore 創建完成", Colors.GREEN)
        
    def create_readme(self):
        """創建 README.md 檔案"""
        self.print_colored("📖 創建 README.md 檔案...", Colors.YELLOW)
        
        readme_content = """# 💰 FinanceKit - 台灣理財工具包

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
venv\\Scripts\\activate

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
"""
        
        with open('README.md', 'w', encoding='utf-8') as f:
            f.write(readme_content)
            
        self.print_colored("✅ README.md 創建完成", Colors.GREEN)
        
    def create_license(self):
        """創建 LICENSE 檔案"""
        self.print_colored("📄 創建 LICENSE 檔案...", Colors.YELLOW)
        
        license_content = f"""MIT License

Copyright (c) {datetime.now().year} FinanceKit

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
        
        with open('LICENSE', 'w', encoding='utf-8') as f:
            f.write(license_content)
            
        self.print_colored("✅ LICENSE 創建完成", Colors.GREEN)
        
    def create_streamlit_config(self):
        """創建 Streamlit 配置檔案"""
        self.print_colored("⚙️ 創建 Streamlit 配置...", Colors.YELLOW)
        
        # 創建 .streamlit 目錄
        streamlit_dir = Path('.streamlit')
        streamlit_dir.mkdir(exist_ok=True)
        
        config_content = """[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"

[server]
headless = true
enableCORS = false
port = 8501

[browser]
gatherUsageStats = false
"""
        
        with open(streamlit_dir / 'config.toml', 'w', encoding='utf-8') as f:
            f.write(config_content)
            
        self.print_colored("✅ Streamlit 配置創建完成", Colors.GREEN)
        
    def check_requirements_txt(self):
        """檢查並優化 requirements.txt"""
        self.print_colored("📦 檢查 requirements.txt...", Colors.YELLOW)
        
        # 讀取現有的 requirements.txt
        with open('requirements.txt', 'r', encoding='utf-8') as f:
            content = f.read().lower()
            
        # 檢查是否包含基本套件
        essential_packages = ['streamlit', 'pandas', 'numpy', 'plotly']
        missing_packages = []
        
        for package in essential_packages:
            if package not in content:
                missing_packages.append(package)
                
        if missing_packages:
            self.print_colored(f"⚠️ requirements.txt 可能缺少套件: {', '.join(missing_packages)}", Colors.YELLOW)
            
            # 建議的完整 requirements.txt
            suggested_content = """# FinanceKit - 台灣理財工具包相依套件

# 核心框架
streamlit>=1.28.0
pandas>=1.5.0
numpy>=1.24.0

# 數據視覺化
plotly>=5.15.0
matplotlib>=3.7.0
seaborn>=0.12.0
altair>=5.0.0

# 網路請求與資料處理
requests>=2.31.0
beautifulsoup4>=4.12.0
urllib3>=2.0.0

# Excel 處理
openpyxl>=3.1.0
xlsxwriter>=3.1.0

# 日期時間處理
python-dateutil>=2.8.0

# 數學計算
scipy>=1.11.0
scikit-learn>=1.3.0

# 金融相關套件
yfinance>=0.2.0
python-dotenv>=1.0.0

# 中文字體支援
fonttools>=4.40.0

# 其他實用套件
pillow>=10.0.0
streamlit-option-menu>=0.3.6
streamlit-extras>=0.3.0
"""
            
            response = input(f"{Colors.BLUE}是否要更新為建議的 requirements.txt？ (y/n): {Colors.NC}")
            if response.lower() in ['y', 'yes', '是']:
                with open('requirements.txt', 'w', encoding='utf-8') as f:
                    f.write(suggested_content)
                self.print_colored("✅ requirements.txt 已更新", Colors.GREEN)
            else:
                self.print_colored("⚠️ 請手動檢查 requirements.txt", Colors.YELLOW)
        else:
            self.print_colored("✅ requirements.txt 檢查通過", Colors.GREEN)
            
    def init_git_repo(self):
        """初始化 Git 倉庫"""
        if not Path('.git').exists():
            self.print_colored("📋 初始化 Git 倉庫...", Colors.YELLOW)
            subprocess.run(['git', 'init'], check=True)
            self.print_colored("✅ Git 倉庫初始化完成", Colors.GREEN)
        else:
            self.print_colored("✅ Git 倉庫已存在", Colors.GREEN)
            
    def commit_changes(self):
        """提交變更"""
        self.print_colored("📁 添加檔案到 Git...", Colors.YELLOW)
        
        # 添加所有檔案
        subprocess.run(['git', 'add', '.'], check=True)
        
        # 檢查是否有變更
        result = subprocess.run(['git', 'diff', '--staged', '--quiet'], capture_output=True)
        if result.returncode == 0:  # 沒有變更
            self.print_colored("⚠️ 沒有新的變更需要提交", Colors.YELLOW)
            return False
            
        # 提交變更
        self.print_colored("💾 提交變更...", Colors.YELLOW)
        subprocess.run(['git', 'commit', '-m', self.commit_message], check=True)
        self.print_colored("✅ 本地提交完成", Colors.GREEN)
        return True
        
    def setup_remote_and_push(self):
        """設定遠端倉庫並推送"""
        # 檢查是否已有遠端倉庫
        result = subprocess.run(['git', 'remote'], capture_output=True, text=True)
        
        if 'origin' not in result.stdout:
            self.print_colored("🔗 添加遠端倉庫...", Colors.YELLOW)
            subprocess.run(['git', 'remote', 'add', 'origin', self.repo_url], check=True)
            
        # 推送到 GitHub
        self.print_colored("🚀 推送到 GitHub...", Colors.YELLOW)
        
        try:
            # 設定主分支
            subprocess.run(['git', 'branch', '-M', 'main'], check=True)
            
            # 推送
            subprocess.run(['git', 'push', '-u', 'origin', 'main'], check=True)
            self.print_colored("✅ 推送成功！", Colors.GREEN)
            return True
            
        except subprocess.CalledProcessError as e:
            self.print_colored("❌ 推送失敗", Colors.RED)
            self.print_colored("💡 可能的解決方案:", Colors.YELLOW)
            self.print_colored("1. 檢查 GitHub 權限設定", Colors.YELLOW)
            self.print_colored("2. 確認倉庫 URL 正確", Colors.YELLOW)
            self.print_colored("3. 檢查網路連線狀況", Colors.YELLOW)
            self.print_colored("4. 手動推送: git push -u origin main", Colors.YELLOW)
            return False
            
    def show_success_message(self):
        """顯示成功訊息"""
        print()
        self.print_colored("=" * 50, Colors.GREEN)
        self.print_colored("🎉 FinanceKit 部署完成！", Colors.GREEN)
        self.print_colored("=" * 50, Colors.GREEN)
        self.print_colored(f"📍 GitHub 倉庫: {self.repo_url}", Colors.BLUE)
        self.print_colored("🌐 本地測試: http://localhost:8501", Colors.BLUE)
        print()
        self.print_colored("💡 後續步驟:", Colors.YELLOW)
        self.print_colored("1. 執行 'streamlit run main.py' 測試應用", Colors.YELLOW)
        self.print_colored("2. 設定 Streamlit Cloud 部署 (可選)", Colors.YELLOW)
        self.print_colored("3. 邀請使用者測試各個模組功能", Colors.YELLOW)
        self.print_colored("4. 持續優化和新增功能", Colors.YELLOW)
        print()
        
        # Streamlit Cloud 部署提示
        self.print_colored("🚀 Streamlit Cloud 部署:", Colors.BLUE)
        self.print_colored("1. 前往 https://share.streamlit.io", Colors.BLUE)
        self.print_colored("2. 連接 GitHub 並選擇此倉庫", Colors.BLUE)
        self.print_colored("3. 設定主檔案為 'main.py'", Colors.BLUE)
        self.print_colored("4. 點擊部署即可線上使用", Colors.BLUE)
        
    def run(self):
        """執行部署流程"""
        try:
            # 顯示標題
            self.print_header()
            
            # 檢查環境
            self.check_requirements()
            
            # 創建必要檔案
            self.create_gitignore()
            self.create_readme()
            self.create_license()
            self.create_streamlit_config()
            
            # 檢查 requirements.txt
            self.check_requirements_txt()
            
            # Git 操作
            self.init_git_repo()
            
            if self.commit_changes():
                if self.setup_remote_and_push():
                    self.show_success_message()
                    
                    # 嘗試開啟瀏覽器
                    try:
                        import webbrowser
                        webbrowser.open("https://github.com/bargisula/FinanceKit")
                    except:
                        pass
            
            print()
            self.print_colored("感謝使用 FinanceKit 部署工具！", Colors.PURPLE)
            self.print_colored("開始您的理財規劃之旅 🚀", Colors.PURPLE)
            
        except KeyboardInterrupt:
            print()
            self.print_colored("部署已取消", Colors.YELLOW)
            sys.exit(1)
        except Exception as e:
            self.print_colored(f"部署過程發生錯誤: {str(e)}", Colors.RED)
            sys.exit(1)

def main():
    """主函數"""
    deployer = FinanceKitDeployer()
    deployer.run()

if __name__ == "__main__":
    main()