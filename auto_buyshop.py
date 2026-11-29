import pyautogui
import pydirectinput
import cv2
import numpy as np
import time
from PIL import ImageGrab

# ========== CẤU HÌNH ==========
TEMPLATE_BOOKMARK = "bookmark.png"
TEMPLATE_MOON = "moon.png"
CONFIDENCE = 0.85
SCROLL_AMOUNT = -500
WAIT_AFTER_CLICK = 0.3
WAIT_AFTER_REFRESH = 0.3
MAX_SCROLL_PER_CYCLE = 1

# ===== TỌA ĐỘ (1920x1080) =====
BUY_X = 1676
CONFIRM_BUY_X = 1124
CONFIRM_BUY_Y = 727

REFRESH_X = 370
REFRESH_Y = 936

CONFIRM_X = 1112
CONFIRM_Y = 663

ICON_X_MIN = 700
ICON_X_MAX = 1000

SCROLL_MOUSE_X = 1000
SCROLL_MOUSE_Y = 500

pyautogui.FAILSAFE = False
pydirectinput.FAILSAFE = False
pydirectinput.PAUSE = 0.1

def left_click(x, y):
    """Click bằng pydirectinput (tốt hơn với game)"""
    pydirectinput.moveTo(int(x), int(y))
    time.sleep(0.12)
    pydirectinput.click(button='left')
    time.sleep(0.1)

def load_template(path):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Không tìm thấy file: {path}")
    if len(img.shape) == 3 and img.shape[2] == 4:
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img

def find_templates_on_screen(templates, confidence=CONFIDENCE):
    screenshot = np.array(ImageGrab.grab())
    screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)
    results = []

    for name, tmpl in templates.items():
        h, w = tmpl.shape[:2]
        res = cv2.matchTemplate(screenshot, tmpl, cv2.TM_CCOEFF_NORMED)
        
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
        print(f"  Độ khớp cao nhất của {name}: {max_val:.3f} tại {max_loc}")
        
        loc = np.where(res >= confidence)
        
        for pt in zip(*loc[::-1]):
            x, y = pt[0], pt[1]
            if ICON_X_MIN <= x <= ICON_X_MAX:
                results.append((x, y, w, h, name))
    
    results = filter_nearby(results, threshold=45)
    return results

def filter_nearby(boxes, threshold=45):
    if not boxes:
        return []
    boxes = sorted(boxes, key=lambda b: b[1])
    filtered = [boxes[0]]
    for b in boxes[1:]:
        if abs(b[1] - filtered[-1][1]) > threshold:
            filtered.append(b)
    return filtered

def click_buy_near_icon(icon_x, icon_y, icon_w, icon_h):
    try:
        buy_y = icon_y + icon_h // 2
        
        print(f"    → Click Buy tại ({BUY_X}, {buy_y})")
        left_click(BUY_X, buy_y)
        time.sleep(WAIT_AFTER_CLICK)

        print(f"    → Click Confirm Buy tại ({CONFIRM_BUY_X}, {CONFIRM_BUY_Y})")
        left_click(CONFIRM_BUY_X, CONFIRM_BUY_Y)
        time.sleep(WAIT_AFTER_CLICK)
        return True
    except Exception as e:
        print(f"Lỗi khi click Buy: {e}")
        return False

def click_refresh_and_confirm():
    print(f"  → Click Refresh tại ({REFRESH_X}, {REFRESH_Y})")
    left_click(REFRESH_X, REFRESH_Y)
    time.sleep(WAIT_AFTER_REFRESH)

    print(f"  → Click Confirm tại ({CONFIRM_X}, {CONFIRM_Y})")
    left_click(CONFIRM_X, CONFIRM_Y)
    time.sleep(1.8)

def scroll_down():
    try:
        pydirectinput.moveTo(SCROLL_MOUSE_X, SCROLL_MOUSE_Y)
        time.sleep(0.15)
        for _ in range(3):
            pyautogui.scroll(SCROLL_AMOUNT)
            time.sleep(0.12)
        print("  → Đã cuộn xuống")
    except Exception as e:
        print(f"Lỗi khi cuộn: {e}")

def main():
    print("=== Secret Shop Auto (pydirectinput) ===")
    print("Nhấn Ctrl + C để dừng.")
    print("Bắt đầu sau 3 giây... hãy chuyển sang cửa sổ game.")
    time.sleep(3)

    templates = {
        "bookmark": load_template(TEMPLATE_BOOKMARK),
        "moon": load_template(TEMPLATE_MOON)
    }

    try:
        while True:
            found = find_templates_on_screen(templates)
            print(f"Tìm thấy {len(found)} item phù hợp.\n")

            for x, y, w, h, name in found:
                print(f"  → Mua {name} tại icon ({x}, {y})")
                click_buy_near_icon(x, y, w, h)
                time.sleep(0.4)

            for i in range(MAX_SCROLL_PER_CYCLE):
                scroll_down()
                time.sleep(0.5)

                found2 = find_templates_on_screen(templates)
                for x, y, w, h, name in found2:
                    print(f"  → Mua thêm {name}")
                    click_buy_near_icon(x, y, w, h)
                    time.sleep(0.4)

            print("→ Refresh shop...")
            click_refresh_and_confirm()
            time.sleep(1.2)

    except KeyboardInterrupt:
        print("\nĐã nhận lệnh dừng (Ctrl + C).")
    finally:
        print("Đã dừng chương trình.")

if __name__ == "__main__":
    main()