import cv2
import numpy as np
import pyautogui
import time
import ctypes
import sys
from datetime import datetime

welcome_msg = r'''
 ____      _   _ _   ____  _                  _   _   _ ___ ____  
|  _ \ ___| |_(_) |_|  _ \| | __ _ _ __   ___| |_| | | |_ _|  _ \ 
| |_) / _ \ __| | __| |_) | |/ _` | '_ \ / _ \ __| | | || || | | |
|  __/  __/ |_| | |_|  __/| | (_| | | | |  __/ |_| |_| || || |_| |
|_|   \___|\__|_|\__|_|   |_|\__,_|_| |_|\___|\__|\___/|___|____/ 

    https://github.com/GamerNoTitle/PetitPlanetUID
    Telegram群组（有入群验证）：https://t.me/DohnaNyan
    虽然我也不知道有什么用，毕竟是星布谷地，但是群友还是有需求于是就做了 desu
'''

# 检查是否以管理员权限运行
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

# 以管理员权限重新运行脚本
def run_as_admin():
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, __file__, None, 1)

# 如果不是管理员，则重新以管理员权限运行脚本
if not is_admin():
    current_time = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    print(f"{current_time} 正在获取管理员权限……")
    run_as_admin()
    sys.exit()

# 调整模板图片大小
def resize_template(template, screen_width, screen_height):
    base_width, base_height = 1920, 1080
    scale_x = screen_width / base_width
    scale_y = screen_height / base_height
    new_width = int(template.shape[1] * scale_x)
    new_height = int(template.shape[0] * scale_y)
    resized_template = cv2.resize(template, (new_width, new_height))
    return resized_template

# 检测屏幕分辨率
screen_width, screen_height = pyautogui.size()

# 加载模板图像
template1 = resize_template(cv2.imread('img/home.jpg', cv2.IMREAD_GRAYSCALE), screen_width, screen_height)
template2 = resize_template(cv2.imread('img/not_opened.jpg', cv2.IMREAD_GRAYSCALE), screen_width, screen_height)

# 获取模板图像的尺寸
w1, h1 = template1.shape[::-1]
w2, h2 = template2.shape[::-1]

# 设置对应的坐标和匹配阈值
coordinates = {
    'home.png': (960, 540),
    'not_opened.png': (1150, 680),
}

thresholds = {
    'home.png': 0.5,
    'not_opened.png': 0.8,
}

def match_and_click_best():
    screenshot = pyautogui.screenshot()
    screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)

    # 同时匹配两个模板
    result1 = cv2.matchTemplate(screenshot_gray, template1, cv2.TM_CCOEFF_NORMED)
    _, max_val1, _, _ = cv2.minMaxLoc(result1)
    result2 = cv2.matchTemplate(screenshot_gray, template2, cv2.TM_CCOEFF_NORMED)
    _, max_val2, _, _ = cv2.minMaxLoc(result2)

    current_time = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    print(f"{current_time} home 相似度 = {max_val1}，not_opened 相似度 = {max_val2}")

    # 谁过阈值且相似度更高就点谁
    best = None
    if max_val1 >= thresholds['home.png'] and max_val1 >= max_val2:
        best = ('home.png', max_val1)
    if max_val2 >= thresholds['not_opened.png'] and max_val2 > max_val1:
        best = ('not_opened.png', max_val2)

    if best:
        name, val = best
        adjusted_coord = adjust_coordinates(coordinates[name])
        print(f"{current_time} 匹配到 {name}（相似度 {val}），点击坐标 {adjusted_coord}")
        pyautogui.moveTo(adjusted_coord[0], adjusted_coord[1])
        pyautogui.click()
        return True
    else:
        print(f"{current_time} 两个模板都没过阈值")
        return False

# 按比例调整坐标
def adjust_coordinates(coord):
    base_width, base_height = 1920, 1080
    adjusted_x = int(coord[0] * screen_width / base_width)
    adjusted_y = int(coord[1] * screen_height / base_height)
    return (adjusted_x, adjusted_y)

if __name__ == '__main__':
    # 欢迎信息
    print(welcome_msg)
    current_time = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    print(f"{current_time} 检测到屏幕分辨率: {screen_width}x{screen_height}")
    if screen_width/screen_height != 1920/1080:
        current_time = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        print(f'{current_time} 不支持当前分辨率：{screen_width}x{screen_height}！请使用16:9的分辨率再打开本程序！')
    # 主循环
    while True:
        match_and_click_best()