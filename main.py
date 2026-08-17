import os
import json
import time
from PIL import Image, ImageDraw, ImageFont
from zlapi import ZaloAPI
from zlapi.models import Message

# =========================================================
# CẤU HÌNH HỆ THỐNG & ĐIỂM FREE FIRE
# =========================================================

RANK_POINTS = {
    1: 12, 2: 9, 3: 8, 4: 7, 5: 6,
    6: 5, 7: 4, 8: 3, 9: 2, 10: 1,
    11: 0, 12: 0
}

KILL_POINT = 1
DATA_FILE = "data_players.json"
BXH_FILE = "bxh_result.png"
COOKIE_FILE = "cookies.json"
QR_IMAGE_FILE = "qr_bank.png"  # File ảnh QR/STK ngân hàng đặt cùng thư mục

# Quản lý chống spam (Cooldown: 3 giây cho mỗi người dùng)
user_cooldowns = {}
SPAM_COOLDOWN = 3.0

# =========================================================
# QUẢN LÝ DỮ LIỆU NGƯỜI CHƠI (THEO UID FREE FIRE)
# =========================================================

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print("❌ Lỗi đọc dữ liệu:", e)
        return {}

def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print("❌ Lỗi lưu dữ liệu:", e)
        return False

def calculate_score(top, kills):
    rank_point = RANK_POINTS.get(top, 0)
    kill_point = kills * KILL_POINT
    total = rank_point + kill_point
    return rank_point, kill_point, total

# =========================================================
# TẠO ẢNH BẢNG XẾP HẠNG THEO UID NGƯỜI CHƠI
# =========================================================

def create_leaderboard(data):
    # Sắp xếp theo tổng điểm giảm dần, nếu bằng điểm thì xét số Kills cao hơn
    sorted_players = sorted(
        data.items(),
        key=lambda x: (x[1]["total"], x[1]["kills"]),
        reverse=True
    )

    width = 1000
    row_height = 55
    header_height = 150
    height = max(400, header_height + len(sorted_players) * row_height + 40)

    img = Image.new("RGB", (width, height), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype("arialbd.ttf", 30)
        font = ImageFont.truetype("arial.ttf", 22)
    except:
        title_font = ImageFont.load_default()
        font = ImageFont.load_default()

    draw.text((500, 30), "🏆 BANG XEP HANG FREE FIRE (UID) 🏆", fill=(255, 215, 0), font=title_font, anchor="ma")

    draw.text((30, 95), "TOP", fill=(148, 163, 184), font=font)
    draw.text((110, 95), "UID FREE FIRE", fill=(148, 163, 184), font=font)
    draw.text((380, 95), "TEN / TEAM", fill=(148, 163, 184), font=font)
    draw.text((620, 95), "KILLS", fill=(148, 163, 184), font=font)
    draw.text((750, 95), "DIEM HANG", fill=(148, 163, 184), font=font)
    draw.text((900, 95), "TONG", fill=(148, 163, 184), font=font)

    draw.line([(25, 130), (975, 130)], fill=(51, 65, 85), width=2)

    y = header_height
    for rank, (uid, info) in enumerate(sorted_players, start=1):
        if rank == 1:
            text_color = (255, 215, 0)
        elif rank == 2:
            text_color = (192, 192, 192)
        elif rank == 3:
            text_color = (205, 127, 50)
        else:
            text_color = (226, 232, 240)

        draw.text((30, y), str(rank), fill=text_color, font=font)
        draw.text((110, y), str(uid), fill=text_color, font=font)
        draw.text((380, y), str(info.get("name", "N/A"))[:18], fill=text_color, font=font)
        draw.text((640, y), str(info["kills"]), fill=text_color, font=font)
        draw.text((780, y), str(info["rank_pts"]), fill=text_color, font=font)
        draw.text((910, y), str(info["total"]), fill=text_color, font=font)
        y += row_height

    img.save(BXH_FILE)
    return BXH_FILE

# =========================================================
# CẤU HÌNH BOT THÔNG MINH
# =========================================================

class FreeFireBot(ZaloAPI):

    def send_text(self, text, thread_id, thread_type=None):
        try:
            msg = Message(text=text)
            super().sendMessage(msg, thread_id, thread_type=thread_type)
        except Exception as e:
            print("❌ Lỗi gửi tin nhắn:", e)

    def onMessage(self, mid=None, author_id=None, message=None, message_object=None, thread_id=None, thread_type=None, **kwargs):
        msg_text = ""
        if isinstance(message, str):
            msg_text = message
        elif message_object:
            if hasattr(message_object, 'msg') and message_object.msg:
                msg_text = str(message_object.msg)
            elif isinstance(message_object, dict):
                msg_text = str(message_object.get('msg', ''))

        if not msg_text:
            return

        # # Bỏ qua tin nhắn do chính bot gửi để tránh lặp
# if str(author_id) == str(self.user_id):
#     return

        # =========================================================
        # HỆ THỐNG CHỐNG SPAM (COOLDOWN)
        # =========================================================
        current_time = time.time()
        if author_id in user_cooldowns:
            elapsed = current_time - user_cooldowns[author_id]
            if elapsed < SPAM_COOLDOWN:
                return  # Bỏ qua nếu nhắn quá nhanh trong vòng 3 giây
        user_cooldowns[author_id] = current_time

        print(f"📩 Nhận tin nhắn từ [{author_id}]: {msg_text}")
        data = load_data()
        clean_msg = msg_text.lower().strip()


       # TỰ ĐỘNG GỬI ẢNH QR KHI CÓ NGƯỜI GÕ TỪ KHÓA (Bao gồm cả "stk", "mã",...)
        qr_keywords = ["qr", "stk", "chuyen khoan", "ngan hang", "donate", "sodutaikhoan", "qr code", "ma so tai khoan", "mã", "sdtk", "số tài khoản"]
        if any(keyword in clean_msg for keyword in qr_keywords):
            if os.path.exists(QR_IMAGE_FILE):
                try:
                    self.sendLocalImage(
                        QR_IMAGE_FILE,
                        message=Message(text="💳 **THÔNG TIN CHUYỂN KHOẢN / QR CODE**"),
                        thread_id=thread_id,
                        thread_type=thread_type
                    )
                except Exception as e:
                    print("❌ Lỗi gửi ảnh QR:", e)
            else:
                self.send_text("⚠️ Chưa tìm thấy file ảnh `qr_bank.png` trong thư mục!", thread_id, thread_type)
            return

        # =========================================================
        # 2. LỆNH !help
        # =========================================================
        if clean_msg.startswith("!help"):
            text = (
                "🤖 [FREE FIRE UID TOURNAMENT BOT]\n"
                "═══════════════════════════\n"
                "🎯 **Cú pháp nhập điểm theo UID:**\n"
                "`!td <UID> <Tên> <Top> <Kills>`\n"
                "Ví dụ: `!td 123456789 TunG 1 8`\n\n"
                "📊 **Xem bảng xếp hạng:**\n"
                "Gõ: `!bxh`\n\n"
                "💳 **Lấy mã QR / STK ngân hàng:**\n"
                "Gõ: `qr` hoặc `stk`\n\n"
                "🔄 **Làm mới dữ liệu:**\n"
                "Gõ: `!reset`\n"
                "═══════════════════════════"
            )
            self.send_text(text, thread_id, thread_type)
            return

        # =========================================================
        # 3. LỆNH !td (CẬP NHẬT THEO UID)
        # =========================================================
        if clean_msg.startswith("!td"):
            try:
                parts = msg_text.split()
                if len(parts) < 5:
                    self.send_text("⚠️ **SAI CÚ PHÁP!**\nDùng chuẩn: `!td <UID> <Tên> <Top> <Kills>`\nVí dụ: `!td 123456789 TunG 1 8`", thread_id, thread_type)
                    return

                uid = parts[1]
                name = parts[2]
                top = int(parts[3])
                kills = int(parts[4])

                if not 1 <= top <= 12 or kills < 0:
                    self.send_text("⚠️ **LỖI:** Top phải từ 1 đến 12 và số Kills không được âm!", thread_id, thread_type)
                    return

                rank_point, kill_point, match_total = calculate_score(top, kills)

                if uid not in data:
                    data[uid] = {"name": name, "kills": 0, "rank_pts": 0, "total": 0}
                
                data[uid]["name"] = name
                data[uid]["kills"] += kills
                data[uid]["rank_pts"] += rank_point
                data[uid]["total"] += match_total

                if save_data(data):
                    text = (
                        f"🎯 **CẬP NHẬT KẾT QUẢ THÀNH CÔNG**\n"
                        f"═══════════════════════════\n"
                        f"🆔 **UID:** `{uid}`\n"
                        f"👤 **Game thủ:** `{name}`\n"
                        f"🏆 **Top trận:** `Top {top}` (+{rank_point}đ)\n"
                        f"🔫 **Số Kills:** `{kills}` Kills (+{kill_point}đ)\n"
                        f"🔥 **Tổng điểm trận:** `+{match_total}đ`\n"
                        f"───────────────────────────\n"
                        f"📊 **TỔNG KẾT NGƯỜI CHƠI:**\n"
                        f"• Tổng điểm: **{data[uid]['total']}** điểm\n"
                        f"• Tổng Kills: **{data[uid]['kills']}** mạng\n"
                        f"═══════════════════════════"
                    )
                    self.send_text(text, thread_id, thread_type)
            except Exception as e:
                print("❌ Lỗi lệnh !td:", e)
                self.send_text("⚠️ **Lỗi cú pháp!** Dùng đúng: `!td 123456789 TunG 1 8`", thread_id, thread_type)
            return

        # =========================================================
        # 4. LỆNH !bxh
        # =========================================================
        if clean_msg.startswith("!bxh"):
            if not data:
                self.send_text("❌ **Chưa có dữ liệu điểm!** Hãy dùng lệnh `!td` để cập nhật điểm người chơi.", thread_id, thread_type)
                return
            try:
                image_path = create_leaderboard(data)
                self.sendLocalImage(
                    image_path,
                    message=Message(text="🏆 **BẢNG XẾP HẠNG FREE FIRE THEO UID**"),
                    thread_id=thread_id,
                    thread_type=thread_type
                )
            except Exception as e:
                print("❌ Lỗi gửi ảnh BXH:", e)
                self.send_text("❌ Không thể tạo hoặc gửi ảnh bảng xếp hạng!", thread_id, thread_type)
            return

        # =========================================================
        # 5. LỆNH !reset
        # =========================================================
        if clean_msg.startswith("!reset"):
            save_data({})
            self.send_text("🔄 **ĐÃ RESET DỮ LIỆU!** Toàn bộ điểm số của các UID đã được xóa sạch về 0.", thread_id, thread_type)
            return

# =========================================================
# KHỞI CHẠY CHƯƠNG TRÌNH
# =========================================================

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"

def main():
    print("======================================")
    print("    FREE FIRE UID & BANK BOT [PRO]")
    print("======================================")

    if os.path.exists(COOKIE_FILE):
        try:
            print("⏳ Đang đọc thông tin đăng nhập...")
            with open(COOKIE_FILE, "r", encoding="utf-8") as f:
                saved_data = json.load(f)
            
            if isinstance(saved_data, dict) and "cookies" in saved_data:
                cookies = saved_data["cookies"]
                imei = saved_data.get("imei", "7b2c83d6-4b10-4e2a-8d14-3a5e6f7b8c9d")
            else:
                cookies = saved_data
                imei = "7b2c83d6-4b10-4e2a-8d14-3a5e6f7b8c9d"

            bot = FreeFireBot(cookies=cookies, imei=imei, user_agent=USER_AGENT)
            print("✅ Đăng nhập tài khoản thành công!")
            print("🤖 Bot đang chạy: Chống spam + Tính điểm UID + Tự động gửi QR/STK!\n")
            
            bot.listen()
            
        except Exception as e:
            print(f"❌ Lỗi đăng nhập: {e}")
            print("👉 Vui lòng chạy lại `python get_cookie.py` để quét lại QR.")
    else:
        print("❌ Không tìm thấy file cookies.json!")
        print("👉 Vui lòng chạy lệnh `python get_cookie.py` trước để quét mã QR.")

if __name__ == "__main__":
    main()