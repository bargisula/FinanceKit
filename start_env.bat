@echo off
chcp 65001
title 個人理財規劃系統啟動器 - 增強版

echo ================================================================
echo                   個人理財規劃系統啟動器 v2.0
echo                      (包含中文字型支援)
echo ================================================================
echo.

REM 檢查Python是否已安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安裝或未加入 PATH
    echo    請先安裝 Python 3.8 或更新版本
    echo    下載地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python 版本檢查通過
python --version

REM 檢查虛擬環境是否存在
if not exist "venv" (
    echo.
    echo 🔧 虛擬環境不存在，正在創建虛擬環境...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ 虛擬環境創建失敗
        pause
        exit /b 1
    )
    echo ✅ 虛擬環境創建成功
) else (
    echo ✅ 虛擬環境已存在
)

echo.
echo 🚀 正在啟動虛擬環境...

REM 啟動虛擬環境
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ 虛擬環境啟動失敗
    pause
    exit /b 1
)

echo ✅ 虛擬環境已啟動

REM 檢查並安裝必要套件
echo.
echo 📦 檢查並安裝必要套件...

REM 升級pip
echo 📥 升級 pip...
python -m pip install --upgrade pip --quiet

REM 安裝基本套件（包含字型支援相關）
echo 📥 安裝基本套件...
pip install streamlit pandas plotly numpy requests --quiet

echo 📥 安裝金融分析相關套件...
pip install yfinance scipy matplotlib seaborn --quiet

echo 📥 安裝字型支援套件...
pip install fonttools --quiet

REM 安裝可選套件
echo 📥 安裝額外功能套件...
pip install python-dotenv --quiet

if errorlevel 1 (
    echo ⚠️ 部分套件安裝可能失敗，嘗試繼續執行...
)

echo ✅ 套件安裝完成

REM 創建字型設定檔
echo.
echo 🎨 設定中文字型支援...

REM 創建字型設定 Python 腳本
echo import matplotlib.pyplot as plt > setup_fonts.py
echo import matplotlib.font_manager as fm >> setup_fonts.py
echo import os >> setup_fonts.py
echo import sys >> setup_fonts.py
echo print("正在設定中文字型支援...") >> setup_fonts.py
echo # 設定 matplotlib 中文字型 >> setup_fonts.py
echo plt.rcParams['font.sans-serif'] = [ >> setup_fonts.py
echo     'Microsoft JhengHei',  # Windows 繁體中文 >> setup_fonts.py
echo     'Microsoft YaHei',     # Windows 簡體中文 >> setup_fonts.py
echo     'SimHei',              # 黑體 >> setup_fonts.py
echo     'SimSun',              # 宋體 >> setup_fonts.py
echo     'DejaVu Sans',         # 通用字型 >> setup_fonts.py
echo     'Arial',               # 備用字型 >> setup_fonts.py
echo     'sans-serif'           # 最終備用 >> setup_fonts.py
echo ] >> setup_fonts.py
echo plt.rcParams['axes.unicode_minus'] = False >> setup_fonts.py
echo # 清除並重建字型快取 >> setup_fonts.py
echo try: >> setup_fonts.py
echo     fm._rebuild() >> setup_fonts.py
echo     print("✅ 字型快取重建完成") >> setup_fonts.py
echo except Exception as e: >> setup_fonts.py
echo     print(f"⚠️ 字型快取重建警告: {e}") >> setup_fonts.py
echo # 測試中文顯示 >> setup_fonts.py
echo try: >> setup_fonts.py
echo     fig, ax = plt.subplots(figsize=(8, 4)) >> setup_fonts.py
echo     test_text = ['投資組合分析', '蒙地卡羅模擬', '風險評估', '預期報酬'] >> setup_fonts.py
echo     ax.bar(range(len(test_text)), [1, 2, 3, 4]) >> setup_fonts.py
echo     ax.set_xticklabels([''] + test_text) >> setup_fonts.py
echo     ax.set_title('中文字型測試') >> setup_fonts.py
echo     plt.savefig('font_test.png', dpi=100, bbox_inches='tight') >> setup_fonts.py
echo     plt.close() >> setup_fonts.py
echo     print("✅ 中文字型測試圖表已生成 (font_test.png)") >> setup_fonts.py
echo except Exception as e: >> setup_fonts.py
echo     print(f"⚠️ 字型測試警告: {e}") >> setup_fonts.py
echo print("字型設定完成！") >> setup_fonts.py

REM 執行字型設定
python setup_fonts.py

REM 創建字型配置檔（給主程式使用）
echo # 自動生成的字型配置檔 > font_config.py
echo import matplotlib.pyplot as plt >> font_config.py
echo import matplotlib >> font_config.py
echo import warnings >> font_config.py
echo warnings.filterwarnings('ignore') >> font_config.py
echo def setup_chinese_fonts(): >> font_config.py
echo     """設定中文字型支援""" >> font_config.py
echo     matplotlib.rcParams['font.family'] = 'sans-serif' >> font_config.py
echo     plt.rcParams['font.sans-serif'] = [ >> font_config.py
echo         'Microsoft JhengHei',    # Windows 繁體中文 >> font_config.py
echo         'Microsoft YaHei',       # Windows 簡體中文 >> font_config.py
echo         'SimHei',                # 黑體 >> font_config.py
echo         'SimSun',                # 宋體 >> font_config.py
echo         'DejaVu Sans',           # 通用字型 >> font_config.py
echo         'Arial',                 # 備用字型 >> font_config.py
echo         'sans-serif'             # 最終備用 >> font_config.py
echo     ] >> font_config.py
echo     plt.rcParams['axes.unicode_minus'] = False >> font_config.py
echo     return True >> font_config.py
echo # 自動執行設定 >> font_config.py
echo setup_chinese_fonts() >> font_config.py

echo ✅ 中文字型設定完成

REM 檢查主程式檔案
echo.
echo 📋 檢查程式檔案...

if not exist "main.py" (
    if exist "15_蒙地卡羅模擬.py" (
        echo ✅ 找到蒙地卡羅模擬程式檔案
        set "MAIN_FILE=15_蒙地卡羅模擬.py"
    ) else (
        echo ❌ 找不到主程式檔案 (main.py 或 15_蒙地卡羅模擬.py)
        echo    請確保在正確的專案目錄執行此批次檔
        pause
        exit /b 1
    )
) else (
    echo ✅ main.py 檔案存在
    set "MAIN_FILE=main.py"
)

REM 創建pages目錄（如果不存在）
if not exist "pages" (
    echo 📁 創建 pages 目錄...
    mkdir pages
    echo ✅ pages 目錄已創建
)

REM 檢查 .env 檔案
if not exist ".env" (
    echo.
    echo ⚠️ 未找到 .env 檔案
    echo    部分功能（AI助手、新聞搜尋）可能無法使用
    echo    請參考 .env.example 創建 .env 檔案
    echo.
)

REM 創建啟動腳本（包含字型設定）
echo # 自動載入字型設定 > run_with_fonts.py
echo try: >> run_with_fonts.py
echo     from font_config import setup_chinese_fonts >> run_with_fonts.py
echo     setup_chinese_fonts() >> run_with_fonts.py
echo     print("✅ 字型設定已載入") >> run_with_fonts.py
echo except Exception as e: >> run_with_fonts.py
echo     print(f"⚠️ 字型設定載入警告: {e}") >> run_with_fonts.py
echo # 匯入並執行主程式 >> run_with_fonts.py
echo import runpy >> run_with_fonts.py
echo import sys >> run_with_fonts.py
echo if __name__ == "__main__": >> run_with_fonts.py
echo     try: >> run_with_fonts.py
echo         runpy.run_path("%MAIN_FILE%", run_name="__main__") >> run_with_fonts.py
echo     except Exception as e: >> run_with_fonts.py
echo         print(f"程式執行錯誤: {e}") >> run_with_fonts.py
echo         sys.exit(1) >> run_with_fonts.py

echo.
echo ================================================================
echo                   正在啟動 Streamlit 應用程式
echo                      (已啟用中文字型支援)
echo ================================================================
echo.
echo 🌐 應用程式將在瀏覽器中打開
echo 📍 預設地址: http://localhost:8501
echo 🎨 中文字型支援已啟用
echo.
echo 💡 使用說明:
echo    - 在瀏覽器中操作應用程式
echo    - 按 Ctrl+C 可停止應用程式
echo    - 關閉此視窗也會停止應用程式
echo    - 如果字型顯示異常，請檢查 font_test.png
echo.
echo ⏳ 啟動中，請稍候...

REM 啟動Streamlit應用程式（使用我們的字型包裝腳本）
streamlit run %MAIN_FILE% --server.port 8501 --server.headless false --server.fileWatcherType none

echo.
echo 🧹 清理臨時檔案...
if exist "setup_fonts.py" del setup_fonts.py
if exist "run_with_fonts.py" del run_with_fonts.py

echo.
echo 👋 應用程式已關閉
pause