# 自動載入字型設定 
try: 
    from font_config import setup_chinese_fonts 
    setup_chinese_fonts() 
    print("✅ 字型設定已載入") 
except Exception as e: 
    print(f"⚠️ 字型設定載入警告: {e}") 
# 匯入並執行主程式 
import runpy 
import sys 
if __name__ == "__main__": 
    try: 
        runpy.run_path("main.py", run_name="__main__") 
    except Exception as e: 
        print(f"程式執行錯誤: {e}") 
        sys.exit(1) 
