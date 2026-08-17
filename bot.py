```python
import os
import json
from PIL import Image, ImageDraw, ImageFont

from zlapi import ZaloAPI
from zlapi.models import Message


# =========================================================
# 1. CẤU HÌNH
# =========================================================

DATA_FILE = "data_teams.json"
BXH_IMAGE = "bxh_result.png"

# Điểm TOP
RANK_POINTS = {
    1: 12,
    2: 9,
    3: 8,
    4: 7,
    5: 6,
    6: 5,
    7: 4,
    8: 3,
    9: 2,
    10: 1,
    11: 0,
    12: 0
}

# 1 kill = 1 điểm
KILL_POINT = 1


# =========================================================
# 2. ĐỌC / LƯU DỮ LIỆU
# =========================================================

def load_data():
    """Đọc dữ liệu team từ file JSON."""

    if not os.path.exists(DATA_FILE):
        return {}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            return {}

        return data

    except Exception as e:
        print(f"⚠️ Không đọc được {DATA_FILE}: {e}")
        return {}


def save_data(data):
    """Lưu dữ liệu team."""

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

        return True

    except Exception as e:
        print(f"❌ Lỗi lưu dữ liệu: {e}")
        return False


# =========================================================
# 3. TẠO TEAM MỚI
# =========================================================

def create_team(data, team_name):
    """Tạo team nếu chưa tồn tại."""

    if team_name not in data:
        data[team_name] = {
            "kills": 0,
            "rank_pts": 0,
            "total": 0
        }

    return data


# =========================================================
# 4. TÍNH ĐIỂM
# =========================================================

def calculate_score(top, kills):
    """Tính điểm một trận."""

    rank_point = RANK_POINTS.get(top, 0)
    kill_point = kills * KILL_POINT

    total = rank_point + kill_point

    return rank_point, kill_point, total


# =========================================================
# 5. TẠO ẢNH BẢNG XẾP HẠNG
# =========================================================

def create_leaderboard_image(data):

    # Sắp xếp theo tổng điểm
    sorted_teams = sorted(
        data.items(),
        key=lambda item: (
            item[1]["total"],
            item[1]["kills"],
            item[1]["rank_pts"]
        ),
        reverse=True
    )

    width = 1000
    row_height = 55
    header_height = 150

    height = max(
        400,
        header_height + len(sorted_teams) * row_height + 30
    )

    img = Image.new(
        "RGB",
        (width, height),
        (15, 23, 42)
    )

    draw = ImageDraw.Draw(img)

    # Font
    try:
        font_bold = ImageFont.truetype(
            "arialbd.ttf",
            28
        )

        font_normal = ImageFont.truetype(
            "arial.ttf",
            23
        )

    except:
        font_bold = ImageFont.load_default()
        font_normal = ImageFont.load_default()

    # =====================================================
    # TIÊU ĐỀ
    # =====================================================

    title = "BANG XEP HANG FREE FIRE"

    draw.text(
        (width // 2, 25),
        title,
        fill=(255, 215, 0),
        font=font_bold,
        anchor="ma"
    )

    draw.text(
        (30, 90),
        "TOP",
        fill=(148, 163, 184),
        font=font_normal
    )

    draw.text(
        (120, 90),
        "TEAM",
        fill=(148, 163, 184),
        font=font_normal
    )

    draw.text(
        (560, 90),
        "KILLS",
        fill=(148, 163, 184),
        font=font_normal
    )

    draw.text(
        (690, 90),
        "DIEM HANG",
        fill=(148, 163, 184),
        font=font_normal
    )

    draw.text(
        (870, 90),
        "TONG",
        fill=(148, 163, 184),
        font=font_normal
    )

    draw.line(
        [(25, 130), (975, 130)],
        fill=(51, 65, 85),
        width=2
    )

    # =====================================================
    # DANH SÁCH TEAM
    # =====================================================

    y = header_height

    for index, (team_name, info) in enumerate(
        sorted_teams,
        start=1
    ):

        # Màu TOP 1
        if index == 1:
            text_color = (255, 215, 0)

        elif index == 2:
            text_color = (192, 192, 192)

        elif index == 3:
            text_color = (205, 127, 50)

        else:
            text_color = (226, 232, 240)

        draw.text(
            (30, y),
            str(index),
            fill=text_color,
            font=font_normal
        )

        draw.text(
            (120, y),
            str(team_name)[:25],
            fill=text_color,
            font=font_normal
        )

        draw.text(
            (580, y),
            str(info["kills"]),
            fill=text_color,
            font=font_normal
        )

        draw.text(
            (730, y),
            str(info["rank_pts"]),
            fill=text_color,
            font=font_normal
        )

        draw.text(
            (900, y),
            str(info["total"]),
            fill=text_color,
            font=font_normal
        )

        y += row_height

    # =====================================================
    # LƯU ẢNH
    # =====================================================

    img.save(BXH_IMAGE)

    return BXH_IMAGE


# =========================================================
# 6. BOT ZALO
# =========================================================

class FreeFireBot(ZaloAPI):

    def onMessage(
        self,
        mid,
        author_id,
        message,
        message_object,
        thread_id,
        thread_type
    ):

        # Chỉ xử lý tin nhắn dạng text
        if not isinstance(message, str):
            return

        message = message.strip()

        if not message:
            return

        print(
            f"📩 Tin nhắn: {message}"
        )

        data = load_data()

        # =================================================
        # !HELP
        # =================================================

        if message.lower() == "!help":

            reply = (
                "🤖 BOT TÍNH ĐIỂM FREE FIRE\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "🎯 Nhập điểm:\n"
                "!td TeamA 1 8\n\n"
                "📊 Xem BXH:\n"
                "!bxh\n\n"
                "🗑 Reset điểm:\n"
                "!reset\n\n"
                "❓ Trợ giúp:\n"
                "!help\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "📌 Ví dụ:\n"
                "!td GX 1 8"
            )

            self.replyMessage(
                Message(text=reply),
                message_object,
                thread_id,
                thread_type
            )

            return

        # =================================================
        # !TD
        # =================================================

        if message.lower().startswith("!td"):

            parts = message.split()

            # Cú pháp:
            # !td TeamA 1 8

            if len(parts) != 4:

                reply = (
                    "⚠️ SAI CÚ PHÁP!\n\n"
                    "Dùng:\n"
                    "!td <TênTeam> <Top> <Kills>\n\n"
                    "Ví dụ:\n"
                    "!td TeamA 1 8"
                )

                self.replyMessage(
                    Message(text=reply),
                    message_object,
                    thread_id,
                    thread_type
                )

                return

            try:

                team = parts[1]
                top = int(parts[2])
                kills = int(parts[3])

            except ValueError:

                self.replyMessage(
                    Message(
                        text=(
                            "⚠️ TOP và KILLS phải là số!\n\n"
                            "Ví dụ:\n"
                            "!td TeamA 1 8"
                        )
                    ),
                    message_object,
                    thread_id,
                    thread_type
                )

                return

            # Kiểm tra dữ liệu
            if not 1 <= top <= 12:

                self.replyMessage(
                    Message(
                        text="⚠️ TOP phải từ 1 đến 12!"
                    ),
                    message_object,
                    thread_id,
                    thread_type
                )

                return

            if kills < 0:

                self.replyMessage(
                    Message(
                        text="⚠️ Kills không được âm!"
                    ),
                    message_object,
                    thread_id,
                    thread_type
                )

                return

            # Tính điểm
            rank_pt, kill_pt, total_match = calculate_score(
                top,
                kills
            )

            # Tạo team nếu chưa có
            create_team(data, team)

            # Cộng điểm
            data[team]["kills"] += kills
            data[team]["rank_pts"] += rank_pt
            data[team]["total"] += total_match

            # Lưu
            if not save_data(data):

                self.replyMessage(
                    Message(
                        text="❌ Không thể lưu dữ liệu!"
                    ),
                    message_object,
                    thread_id,
                    thread_type
                )

                return

            # Trả kết quả
            reply = (
                f"✅ ĐÃ CẬP NHẬT TEAM [{team}]\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🏆 Top: {top}\n"
                f"⭐ Điểm hạng: +{rank_pt}\n"
                f"🔫 Kills: {kills}\n"
                f"💥 Điểm kill: +{kill_pt}\n"
                f"🔥 Trận này: +{total_match} điểm\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"📊 Tổng điểm: {data[team]['total']}\n"
                f"🔫 Tổng kills: {data[team]['kills']}"
            )

            self.replyMessage(
                Message(text=reply),
                message_object,
                thread_id,
                thread_type
            )

            return

        # =================================================
        # !BXH
        # =================================================

        if message.lower() == "!bxh":

            if not data:

                self.replyMessage(
                    Message(
                        text="❌ Chưa có dữ liệu điểm!"
                    ),
                    message_object,
                    thread_id,
                    thread_type
                )

                return

            try:

                image_path = create_leaderboard_image(data)

                self.sendLocalImage(
                    image_path,
                    thread_id=thread_id,
                    thread_type=thread_type,
                    message=Message(
                        text="🏆 BẢNG XẾP HẠNG FREE FIRE"
                    )
                )

            except Exception as e:

                print(
                    f"❌ Lỗi tạo BXH: {e}"
                )

                self.replyMessage(
                    Message(
                        text="❌ Không thể tạo bảng xếp hạng!"
                    ),
                    message_object,
                    thread_id,
                    thread_type
                )

            return

        # =================================================
        # !RESET
        # =================================================

        if message.lower() == "!reset":

            save_data({})

            self.replyMessage(
                Message(
                    text=(
                        "🔄 ĐÃ RESET BẢNG ĐIỂM!\n"
                        "Tất cả dữ liệu team đã được xoá."
                    )
                ),
                message_object,
                thread_id,
                thread_type
            )

            return


# =========================================================
# 7. ĐĂNG NHẬP
# =========================================================
#
# KHÔNG dán cookie thật vào đây khi gửi code cho người khác.
#
# Bạn phải điền:
#
# COOKIES = {
#     "cookie_1": "giá_trị",
#     "cookie_2": "giá_trị",
#     ...
# }
#
# IMEI = "IMEI_CỦA_PHIÊN_ZALO"
#
# =========================================================

COOKIES = {
    # Dán COOKIE CỦA CHÍNH BẠN vào đây
}

IMEI = ""


# =========================================================
# 8. CHẠY BOT
# =========================================================

def main():

    print("====================================")
    print("      FREE FIRE ZALO BOT")
    print("====================================")

    # Kiểm tra cấu hình
    if not COOKIES:

        print(
            "❌ CHƯA CẤU HÌNH COOKIES!"
        )

        print(
            "Hãy điền COOKIES của phiên Zalo của bạn."
        )

        return

    if not IMEI:

        print(
            "❌ CHƯA CẤU HÌNH IMEI!"
        )

        return

    try:

        print("⏳ Đang kết nối Zalo...")

        bot = FreeFireBot(
            cookies=COOKIES,
            imei=IMEI
        )

        print("✅ Kết nối thành công!")
        print("🤖 Bot đang hoạt động...")
        print("")
        print("Lệnh:")
        print("  !td TeamA 1 8")
        print("  !bxh")
        print("  !reset")
        print("  !help")
        print("")

        bot.listen(
            run_forever=True
        )

    except Exception as e:

        print(
            "❌ KHÔNG THỂ ĐĂNG NHẬP!"
        )

        print(
            f"Lỗi: {type(e).__name__}: {e}"
        )

        print("")
        print(
            "Kiểm tra lại COOKIES + IMEI "
            "và phiên bản zlapi."
        )


if __name__ == "__main__":
    main()
```
