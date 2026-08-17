import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

COOKIE_FILE = "cookies.json"

def get_zalo_cookie():
    print("======================================")
    print(" ⏳ ĐANG MỞ TRÌNH DUYỆT ĐỂ QUÉT QR... ")
    print("======================================")
    
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-notifications")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://chat.zalo.me")
    
    print("\n👉 Hãy dùng app Zalo trên điện thoại quét mã QR trên màn hình trình duyệt vừa mở.")
    print("⏳ Đang chờ bạn đăng nhập...")
    
    # Chờ người dùng quét mã QR thành công
    while True:
        try:
            current_url = driver.current_url
            # Khi đăng nhập thành công, URL sẽ chứa thông tin chat
            if "chat.zalo.me" in current_url:
                cookies = driver.get_cookies()
                # Tìm cookie zpw_sek
                zpw_sek = next((c['value'] for c in cookies if c['name'] == 'zpw_sek'), None)
                if zpw_sek:
                    print("\n✅ ĐÃ QUÉT QR VÀ LẤY COOKIE THÀNH CÔNG!")
                    
                    cookie_dict = {"zpw_sek": zpw_sek}
                    
                    with open(COOKIE_FILE, "w", encoding="utf-8") as f:
                        json.dump(cookie_dict, f, ensure_ascii=False, indent=4)
                        
                    print(f"📁 Đã lưu Cookie vào file: {COOKIE_FILE}")
                    break
        except Exception:
            pass
        time.sleep(2)
        
    driver.quit()
    print("🎉 Hoàn tất! Bạn có thể chạy `python main.py` ngay bây giờ.\n")

if __name__ == "__main__":
    get_zalo_cookie()