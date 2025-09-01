import matplotlib.pyplot as plt 
import matplotlib 
import warnings 
warnings.filterwarnings('ignore') 
def setup_chinese_fonts(): 
    """設定中文字型支援""" 
    matplotlib.rcParams['font.family'] = 'sans-serif' 
    plt.rcParams['font.sans-serif'] = [ 
        'Microsoft JhengHei',    # Windows 繁體中文 
        'Microsoft YaHei',       # Windows 簡體中文 
        'SimHei',                # 黑體 
        'SimSun',                # 宋體 
        'DejaVu Sans',           # 通用字型 
        'Arial',                 # 備用字型 
        'sans-serif'             # 最終備用 
    ] 
    plt.rcParams['axes.unicode_minus'] = False 
    return True 
# 自動執行設定 
setup_chinese_fonts() 
