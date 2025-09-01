import matplotlib.pyplot as plt 
import matplotlib.font_manager as fm 
import os 
import sys 
print("正在設定中文字型支援...") 
# 設定 matplotlib 中文字型 
plt.rcParams['font.sans-serif'] = [ 
    'Microsoft JhengHei',  # Windows 繁體中文 
    'Microsoft YaHei',     # Windows 簡體中文 
    'SimHei',              # 黑體 
    'SimSun',              # 宋體 
    'DejaVu Sans',         # 通用字型 
    'Arial',               # 備用字型 
    'sans-serif'           # 最終備用 
] 
plt.rcParams['axes.unicode_minus'] = False 
# 清除並重建字型快取 
try: 
    fm._rebuild() 
    print("✅ 字型快取重建完成") 
except Exception as e: 
    print(f"⚠️ 字型快取重建警告: {e}") 
# 測試中文顯示 
try: 
    fig, ax = plt.subplots(figsize=(8, 4)) 
    test_text = ['投資組合分析', '蒙地卡羅模擬', '風險評估', '預期報酬'] 
    ax.bar(range(len(test_text)), [1, 2, 3, 4]) 
    ax.set_xticklabels([''] + test_text) 
    ax.set_title('中文字型測試') 
    plt.savefig('font_test.png', dpi=100, bbox_inches='tight') 
    plt.close() 
    print("✅ 中文字型測試圖表已生成 (font_test.png)") 
except Exception as e: 
    print(f"⚠️ 字型測試警告: {e}") 
print("字型設定完成！") 
