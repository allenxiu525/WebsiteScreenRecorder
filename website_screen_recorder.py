#!/usr/bin/env python3
"""
Website Screen Recorder - Cute & Functional v5.8
Features:
- Renamed to "Website Screen Recorder"
- Fixed missing text in Help Window (pack parameter bug)
- Fonts: Calibri (EN) & Microsoft JhengHei (ZH)
- Start Button & Badge Color: Matching Pink (#F48FB1)
- Enhanced Tutorials: Larger text, better layout
- Added Author Credit (Subtle but visible)
- Compressed Layout (No Scrollbar)
- New Cute REC Icon (Pink circle + White text)
- Adjusted window sizes
- Optimized Chrome Launch Speed (Background pre-load + Path caching)
"""

import subprocess
import sys
import os
import time
import threading
import json
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mss
from PIL import Image, ImageDraw, ImageTk, ImageFont
import numpy as np

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    import customtkinter as ctk
except ImportError:
    print(
        "請先安裝依賴: pip install selenium webdriver-manager pillow mss numpy customtkinter"
    )


# ==================== 字體設定 (Fonts) ====================
FONT_ZH = "微軟正黑體"
FONT_EN = "Calibri"


def get_font(family, size, weight="normal"):
    return (family, size, weight)


# ==================== 主題與樣式管理 (Theme Manager) ====================
class Theme:
    # 統一色票：淺色(櫻花) / 深色(可可)
    PALETTES = {
        "light": {
            "BG_APP": "#FFF5F7",  # App 背景 (極淡粉)
            "BG_CARD": "#FFFFFF",  # 卡片背景 (純白)
            "BG_INPUT": "#F9F9F9",  # 輸入框 (極淺灰)
            "BTN_MAIN": "#FFB7C5",  # 主按鈕 (櫻花粉)
            "BTN_SUB": "#F0F0F0",  # 次要按鈕 (淺灰)
            "BTN_DANGER": "#FFC8C8",  # 危險操作 (淺紅)
            "BTN_SUCCESS": "#F48FB1",  # 成功/開始 (改為亮粉紅，符合主題)
            "TEXT_MAIN": "#555555",  # 主要文字 (深灰)
            "TEXT_SUB": "#888888",  # 次要文字 (灰)
            "TEXT_ON_BTN": "#FFFFFF",  # 主按鈕字 (白)
            "TEXT_DARK": "#555555",  # 淺色按鈕上的深色字
            "BORDER": "#FFDEE9",  # 邊框
            "BADGE_BG": "#F48FB1",  # 標籤背景 (與開始按鈕同色)
        },
        "dark": {
            "BG_APP": "#2C2426",  # App 背景 (深咖啡)
            "BG_CARD": "#382E30",  # 卡片背景 (稍淺咖啡)
            "BG_INPUT": "#241D1F",  # 輸入框 (黑咖)
            "BTN_MAIN": "#F48FB1",  # 主按鈕 (亮粉紅)
            "BTN_SUB": "#5C4C50",  # 次要按鈕 (淺咖灰)
            "BTN_DANGER": "#E57373",  # 危險
            "BTN_SUCCESS": "#81C784",  # 成功
            "TEXT_MAIN": "#FCE4EC",  # 主要文字 (很淺的粉白)
            "TEXT_SUB": "#B0A0A4",  # 次要文字
            "TEXT_ON_BTN": "#FFFFFF",  # 主按鈕字
            "TEXT_DARK": "#FCE4EC",  # 次要按鈕上的字 (淺色)
            "BORDER": "#5C4C50",
            "BADGE_BG": "#5C4C50",
        },
    }

    current_mode = "light"
    colors = PALETTES["light"]

    @classmethod
    def toggle(cls):
        cls.current_mode = "dark" if cls.current_mode == "light" else "light"
        cls.colors = cls.PALETTES[cls.current_mode]
        # 設定 CTk 全域模式，輔助 Scrollbar 等原生元件
        ctk.set_appearance_mode("Dark" if cls.current_mode == "dark" else "Light")
        return cls.current_mode

    @staticmethod
    def pointer_cursor():
        return "pointinghand" if sys.platform == "darwin" else "hand2"

    @staticmethod
    def create_button(parent, text, command, kind="main", hover_text=None, **kwargs):
        """
        創建統一風格的 CTkButton
        kind: 'main'(粉), 'sub'(灰), 'success'(綠/粉), 'danger'(紅)
        """
        font = kwargs.pop("font", (FONT_ZH, 12, "bold"))

        # 轉換 Tkinter 字體格式為 CTkFont
        if isinstance(font, tuple):
            ctk_font = ctk.CTkFont(
                family=font[0],
                size=font[1],
                weight=font[2] if len(font) > 2 else "normal",
            )
        else:
            ctk_font = ctk.CTkFont(family=FONT_ZH, size=12, weight="bold")

        # 預設尺寸
        width = kwargs.pop("width", 120)
        height = kwargs.pop("height", 38)

        # 配色邏輯
        if kind == "main":
            fg = Theme.colors["BTN_MAIN"]
            txt = Theme.colors["TEXT_ON_BTN"]
        elif kind == "success":
            fg = Theme.colors["BTN_SUCCESS"]
            txt = Theme.colors["TEXT_ON_BTN"]
        elif kind == "danger":
            fg = Theme.colors["BTN_DANGER"]
            txt = Theme.colors["TEXT_ON_BTN"]
        else:  # sub
            fg = Theme.colors["BTN_SUB"]
            txt = Theme.colors["TEXT_DARK"]

        corner_radius = height // 2

        # 自動偵測父容器背景色 (解決白邊問題的關鍵)
        try:
            parent_bg = parent.cget("bg")
        except:
            parent_bg = Theme.colors["BG_APP"]

        btn = ctk.CTkButton(
            master=parent,
            text=text,
            command=command,
            font=ctk_font,
            fg_color=fg,
            bg_color=parent_bg,  # 這裡設定角落顏色，防止白邊
            text_color=txt,
            corner_radius=corner_radius,
            width=width,
            height=height,
            cursor=Theme.pointer_cursor(),
            border_width=0,
            hover_color=fg,  # 暫不變色保持簡潔
            **kwargs,
        )

        # 綁定屬性供 Theme 切換使用
        btn.kind = kind
        btn.default_text = text
        btn.hover_text = hover_text

        if hover_text:

            def on_enter(e):
                btn.configure(text=btn.hover_text)

            def on_leave(e):
                btn.configure(text=btn.default_text)

            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)

        return btn


# ==================== 教學與說明 (Tutorial) ====================
class TutorialWindow:
    @staticmethod
    def _create_win(parent, title):
        win = tk.Toplevel(parent)
        win.title(title)
        # 彈窗寬度調整 (380 -> 420)
        win.geometry("420x650")
        win.configure(bg=Theme.colors["BG_APP"])
        win.transient(parent)
        win.grab_set()

        # 置中邏輯 (以 420 為基準)
        try:
            x = parent.winfo_x() + (parent.winfo_width() - 420) // 2
            y = parent.winfo_y() + 50
            win.geometry(f"+{int(x)}+{int(y)}")
        except:
            pass
        return win

    @staticmethod
    def show_mobile_tutorial(parent):
        win = TutorialWindow._create_win(parent, "📱 手機模擬教學")

        tk.Label(
            win,
            text="如何啟用 Chrome 手機模擬",
            font=(FONT_ZH, 22, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack(pady=20)

        card = tk.Frame(win, bg=Theme.colors["BG_CARD"], padx=25, pady=25)
        card.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        steps = [
            (
                "步驟 1: 開發者工具",
                "Windows: 按 F12 或 Ctrl+Shift+I\nMac: 按 Cmd+Option+I",
            ),
            (
                "步驟 2: 切換裝置模式",
                "Windows: 按 Ctrl+Shift+M\nMac: 按 Cmd+Shift+M\n(或點擊左上角的手機平板圖示)",
            ),
            ("步驟 3: 選擇型號", "在頂部選單選擇要模擬的裝置\n(例如 iPhone 12/14)"),
            (
                "步驟 4: 重新整理",
                "Windows: 按 F5\nMac: 按 Cmd+R\n(讓網頁重新載入以生效)",
            ),
        ]

        for title, desc in steps:
            f = tk.Frame(card, bg=Theme.colors["BG_CARD"], pady=10)
            f.pack(fill="x")
            tk.Label(
                f,
                text=title,
                font=(FONT_ZH, 16, "bold"),
                fg=Theme.colors["BTN_SUCCESS"],
                bg=Theme.colors["BG_CARD"],
                anchor="w",
            ).pack(fill="x")
            tk.Label(
                f,
                text=desc,
                font=(FONT_ZH, 14),
                fg=Theme.colors["TEXT_MAIN"],
                bg=Theme.colors["BG_CARD"],
                justify="left",
                anchor="w",
            ).pack(fill="x")

        Theme.create_button(
            win, "我學會了", win.destroy, kind="main", width=140, height=45
        ).pack(pady=10)

    @staticmethod
    def show_help(parent):
        win = TutorialWindow._create_win(parent, "💡 使用說明")

        tk.Label(
            win,
            text="Website Screen Recorder 操作流程",
            font=(FONT_ZH, 20, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack(pady=25)

        card = tk.Frame(win, bg=Theme.colors["BG_CARD"], padx=25, pady=25)
        # 減少外部 padding 以增加文字可用空間
        card.pack(fill="x", padx=15)

        steps = [
            ("1. 設定網址", "輸入網址與選擇模擬裝置"),
            ("2. 模式選擇", "選擇 Mobile (手機) 或 Desktop (電腦)"),
            ("3. 開啟瀏覽器", "點擊按鈕啟動 Chrome"),
            ("4. 選擇區域", "點擊後框選要錄製的螢幕範圍"),
            ("5. 開始錄影", "倒數後開始，結束將自動產生 GIF"),
        ]

        for t, d in steps:
            f = tk.Frame(card, bg=Theme.colors["BG_CARD"], pady=5)
            f.pack(fill="x")
            # 修正：寬度設定在 Label 本身，而不是 pack 裡面
            # 縮小標題寬度 (13 -> 11) 以避免擠壓右側說明
            tk.Label(
                f,
                text=t,
                font=(FONT_ZH, 15, "bold"),
                fg=Theme.colors["BTN_MAIN"],
                bg=Theme.colors["BG_CARD"],
                anchor="w",
                width=11,
            ).pack(side="left")
            # 修正：說明文字自動填滿右側，並加入自動換行 (wraplength)
            tk.Label(
                f,
                text=d,
                font=(FONT_ZH, 13),
                fg=Theme.colors["TEXT_MAIN"],
                bg=Theme.colors["BG_CARD"],
                anchor="w",
                wraplength=200,
                justify="left",
            ).pack(side="left", fill="x", expand=True)

        tk.Label(
            card,
            text="* 支援 Windows 與 Mac 系統",
            font=(FONT_ZH, 11),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        ).pack(pady=(15, 0))

        Theme.create_button(
            win, "開始使用", win.destroy, kind="success", width=140, height=45
        ).pack(pady=30)

    @staticmethod
    def show_macos_permission(parent):
        if sys.platform != "darwin":
            return
        win = TutorialWindow._create_win(parent, "macOS 權限設定")

        # 替換 emoji 為鎖頭
        tk.Label(
            win,
            text="🔒",
            font=(FONT_EN, 60),
            fg=Theme.colors["BTN_DANGER"],
            bg=Theme.colors["BG_APP"],
        ).pack(pady=10)

        tk.Label(
            win,
            text="需要螢幕錄製權限",
            font=(FONT_ZH, 18, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack(pady=5)

        card = tk.Frame(win, bg=Theme.colors["BG_CARD"], padx=25, pady=25)
        card.pack(fill="x", padx=30)

        tk.Label(
            card,
            text="為了錄製畫面，請至系統設定開啟權限：\n",
            font=(FONT_ZH, 14),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
            justify="left",
        ).pack(anchor="w")

        rules = [
            "1. 開啟「系統設定」",
            "2. 進入「隱私權與安全性」>「螢幕錄製」",
            "3. 加入 WebsiteScreenRecorder 並勾選",
            "4. 重新啟動程式",
        ]
        for r in rules:
            tk.Label(
                card,
                text=r,
                font=(FONT_ZH, 13),
                fg=Theme.colors["TEXT_MAIN"],
                bg=Theme.colors["BG_CARD"],
                justify="left",
            ).pack(anchor="w", pady=2)

        def open_settings():
            subprocess.run(
                [
                    "open",
                    "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture",
                ]
            )

        frame = tk.Frame(win, bg=Theme.colors["BG_APP"])
        frame.pack(pady=25)
        Theme.create_button(frame, "前往設定", open_settings, kind="sub").pack(
            side="left", padx=5
        )
        Theme.create_button(frame, "已完成", win.destroy, kind="main").pack(
            side="left", padx=5
        )


# ==================== 錄影核心 (Region, Recorder, Gif) ====================
class RegionSelector:
    def __init__(self):
        self.region = None
        self.monitors = []
        self.selected_monitor = None

    def select_monitor(self, parent):
        with mss.mss() as sct:
            self.monitors = list(sct.monitors)
        if len(self.monitors) <= 2:
            return self.monitors[1]

        # 多螢幕選擇視窗
        dialog = tk.Toplevel(parent)
        dialog.title("選擇螢幕")
        dialog.geometry("350x250")
        dialog.configure(bg=Theme.colors["BG_APP"])
        dialog.transient(parent)
        dialog.grab_set()

        try:
            x = parent.winfo_x() + (parent.winfo_width() - 350) // 2
            y = parent.winfo_y() + (parent.winfo_height() - 250) // 2
            dialog.geometry(f"+{int(x)}+{int(y)}")
        except:
            pass

        tk.Label(
            dialog,
            text="請選擇操作螢幕",
            font=(FONT_ZH, 14, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack(pady=20)

        selected = tk.IntVar(value=1)
        frame = tk.Frame(dialog, bg=Theme.colors["BG_APP"])
        frame.pack(fill="x", padx=40)

        for i, m in enumerate(self.monitors[1:], 1):
            tk.Radiobutton(
                frame,
                text=f"螢幕 {i} ({m['width']}x{m['height']})",
                variable=selected,
                value=i,
                bg=Theme.colors["BG_APP"],
                fg=Theme.colors["TEXT_MAIN"],
                font=(FONT_ZH, 11),
                selectcolor=Theme.colors["BG_INPUT"],
                activebackground=Theme.colors["BG_APP"],
            ).pack(anchor="w", pady=5)

        result = [None]

        def ok():
            result[0] = self.monitors[selected.get()]
            dialog.destroy()

        Theme.create_button(dialog, "確定", ok, kind="main", width=100).pack(pady=20)
        parent.wait_window(dialog)
        return result[0]

    def select(self, parent, monitor):
        if not monitor:
            return None
        self.region = None

        root = tk.Toplevel(parent)
        root.withdraw()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-alpha", 0.3)
        root.configure(bg="black")
        root.geometry(
            f"{monitor['width']}x{monitor['height']}+{monitor['left']}+{monitor['top']}"
        )

        canvas = tk.Canvas(root, cursor="cross", bg="black", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        start = [0, 0]
        rect = [None]
        txt = [None]

        canvas.create_text(
            monitor["width"] // 2,
            200,
            text="拖曳滑鼠框選錄影區域 (ESC 取消)",
            fill="white",
            font=(FONT_ZH, 20, "bold"),
        )

        def on_press(e):
            start[0], start[1] = e.x, e.y
            if rect[0]:
                canvas.delete(rect[0])
            if txt[0]:
                canvas.delete(txt[0])

        def on_drag(e):
            if rect[0]:
                canvas.delete(rect[0])
            if txt[0]:
                canvas.delete(txt[0])
            rect[0] = canvas.create_rectangle(
                start[0],
                start[1],
                e.x,
                e.y,
                outline=Theme.colors["BTN_MAIN"],
                width=3,
                fill="white",
                stipple="gray50",
            )
            w, h = abs(e.x - start[0]), abs(e.y - start[1])
            txt[0] = canvas.create_text(
                (start[0] + e.x) // 2,
                (start[1] + e.y) // 2,
                text=f"{w}x{h}",
                fill=Theme.colors["BTN_MAIN"],
                font=(FONT_EN, 14, "bold"),
            )

        def on_release(e):
            x1, y1 = min(start[0], e.x), min(start[1], e.y)
            x2, y2 = max(start[0], e.x), max(start[1], e.y)
            if x2 - x1 > 10 and y2 - y1 > 10:
                self.region = {
                    "left": x1 + monitor["left"],
                    "top": y1 + monitor["top"],
                    "width": x2 - x1,
                    "height": y2 - y1,
                }
            root.destroy()

        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)
        root.bind("<Escape>", lambda e: root.destroy())

        root.deiconify()
        root.wait_window()
        return self.region


class ScreenRecorder:
    def __init__(self, region, fps=15):
        self.region = region
        self.fps = fps
        self.frames = []
        self.recording = False

    def start(self):
        self.recording = True
        self.frames = []
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self.recording = False
        time.sleep(0.2)
        return self.frames

    def _loop(self):
        interval = 1.0 / self.fps
        is_mac = sys.platform == "darwin"
        import tempfile

        while self.recording:
            t0 = time.time()
            frame = None
            if is_mac:
                fd, path = tempfile.mkstemp(suffix=".png")
                os.close(fd)
                try:
                    r = self.region
                    subprocess.run(
                        [
                            "screencapture",
                            "-R",
                            f"{r['left']},{r['top']},{r['width']},{r['height']}",
                            "-x",
                            path,
                        ],
                        capture_output=True,
                        timeout=1,
                    )
                    if os.path.exists(path):
                        frame = np.array(Image.open(path).convert("RGB"))
                except:
                    pass
                finally:
                    if os.path.exists(path):
                        os.unlink(path)

            if frame is None:
                try:
                    with mss.mss() as sct:
                        shot = sct.grab(self.region)
                        frame = np.array(
                            Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
                        )
                except:
                    pass

            if frame is not None:
                self.frames.append(frame)

            elapsed = time.time() - t0
            if elapsed < interval:
                time.sleep(interval - elapsed)


class GifConverter:
    @staticmethod
    def convert(frames, path, fps=15, max_width=480):
        if not frames:
            return
        imgs = []
        for f in frames:
            img = Image.fromarray(f)
            if max_width and img.width > max_width:
                ratio = max_width / img.width
                img = img.resize(
                    (max_width, int(img.height * ratio)), Image.Resampling.LANCZOS
                )
            imgs.append(img)
        imgs[0].save(
            path,
            save_all=True,
            append_images=imgs[1:],
            duration=int(1000 / fps),
            loop=0,
            optimize=True,
        )


# ==================== Chrome Launcher ====================
class ChromeLauncher:
    DEVICES = {
        "iPhone 14 Pro Max": {
            "w": 430,
            "h": 932,
            "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
        },
        "iPhone 14": {
            "w": 390,
            "h": 844,
            "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)",
        },
        "Samsung Galaxy S21": {
            "w": 360,
            "h": 800,
            "ua": "Mozilla/5.0 (Linux; Android 12; SM-G991B)",
        },
        "Desktop HD": {"w": 1440, "h": 900, "ua": ""},
    }
    _driver = None
    _driver_path = None  # Cache for driver path

    @classmethod
    def prepare(cls):
        """背景預先載入 Driver，減少啟動時的等待"""
        if cls._driver_path:
            return
        try:
            # 讓 ChromeDriverManager 檢查並下載驅動，儲存路徑
            cls._driver_path = ChromeDriverManager().install()
            print(f"Driver prepared at: {cls._driver_path}")
        except Exception as e:
            print(f"Driver preparation error: {e}")

    @classmethod
    def _create_driver(cls, opts):
        """統一的 Driver 建立邏輯，優先使用快取"""
        # 1. 嘗試使用快取的路徑
        if cls._driver_path:
            try:
                return webdriver.Chrome(service=Service(cls._driver_path), options=opts)
            except Exception as e:
                print(f"Cached driver failed ({e}), retrying install...")

        # 2. 若無快取或失敗，嘗試透過 Manager 取得 (這步會較慢)
        try:
            path = ChromeDriverManager().install()
            cls._driver_path = path  # 更新快取
            return webdriver.Chrome(service=Service(path), options=opts)
        except Exception:
            # 3. 最後手段：直接啟動 (依賴系統 PATH 或 Selenium Manager)
            return webdriver.Chrome(options=opts)

    @classmethod
    def launch_mobile(cls, url, device_name):
        cls.close()
        d = cls.DEVICES.get(device_name, cls.DEVICES["iPhone 14 Pro Max"])
        opts = Options()
        opts.add_experimental_option(
            "mobileEmulation",
            {
                "deviceMetrics": {
                    "width": d["w"],
                    "height": d["h"],
                    "pixelRatio": 3.0,
                    "touch": True,
                },
                "userAgent": d["ua"],
            },
        )
        opts.add_argument("--disable-extensions")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-gpu")  # 額外優化：禁用 GPU 加速可能加快啟動
        opts.add_argument(f"--window-size={d['w']},{d['h'] + 150}")

        cls._driver = cls._create_driver(opts)
        cls._driver.get(url)

    @classmethod
    def launch_normal(cls, url):
        cls.close()
        opts = Options()
        opts.add_argument("--disable-extensions")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--window-size=1280,900")

        cls._driver = cls._create_driver(opts)
        cls._driver.get(url)

    @classmethod
    def close(cls):
        if cls._driver:
            try:
                cls._driver.quit()
            except:
                pass
            cls._driver = None


# ==================== 主應用程式 (Full App) ====================
class App:
    def __init__(self):
        # 1. 初始化
        ctk.set_appearance_mode("Light")
        # 設定 className 可幫助系統識別程式名稱 (解決部分顯示 python3 問題)
        self.root = tk.Tk(className="WebsiteScreenRecorder")
        self.root.title("🌸 Website Screen Recorder - 可愛錄影小工具")
        self.root.iconname("Website Screen Recorder")
        # 增加高度：550x850 確保所有功能顯示完整
        self.root.geometry("550x850")

        self._load_config()
        if self.config["theme"] == "dark":
            Theme.toggle()

        self.root.configure(bg=Theme.colors["BG_APP"])

        # 2. 設置變數
        self.save_dir = Path(self.config["save_dir"])
        if not self.save_dir.exists():
            self.save_dir = Path.home() / "Desktop"
        self.save_dir_var = tk.StringVar(value=str(self.save_dir))
        self.device_var = tk.StringVar(value=self.config["device"])
        self.browser_mode = tk.StringVar(value=self.config["browser_mode"])
        self.fps_var = tk.IntVar(value=self.config["fps"])
        self.width_var = tk.IntVar(value=self.config["width"])
        self.region = None
        self.recorder = None

        # 3. 建構 UI
        self._setup_icon()
        self._setup_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # [最佳化] 背景預先載入 Chrome Driver，解決啟動慢的問題
        threading.Thread(target=ChromeLauncher.prepare, daemon=True).start()

    def _setup_icon(self):
        try:
            size = 64
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)

            # 圓形背景 (粉色)
            color = "#FFB7C5"
            draw.ellipse((2, 2, size - 2, size - 2), fill=color)

            # 繪製可愛文字 "REC" (白字)
            text_drawn = False
            try:
                # 嘗試使用系統常用字體 (Arial or Calibri)
                font_names = [
                    "Arial.ttf",
                    "Calibri.ttf",
                    "/System/Library/Fonts/Helvetica.ttc",
                    "C:\\Windows\\Fonts\\arial.ttf",
                ]
                font = None
                for fn in font_names:
                    try:
                        font = ImageFont.truetype(fn, 16)  # 字體稍微縮小 (20 -> 16)
                        break
                    except:
                        continue

                if font:
                    # 計算文字位置 (大致置中)
                    draw.text((18, 22), "REC", font=font, fill="#FFFFFF")
                    text_drawn = True
            except:
                pass

            if not text_drawn:
                # Fallback: 畫一個可愛的紅圓點代表錄影
                draw.ellipse((20, 20, 44, 44), fill="#FFFFFF")

            self.icon_photo = ImageTk.PhotoImage(img)
            self.root.iconphoto(True, self.icon_photo)
        except Exception:
            pass

    def _load_config(self):
        self.config_file = Path.home() / ".cute_recorder_config.json"
        self.config = {
            "url": "https://",
            "device": "iPhone 14 Pro Max",
            "browser_mode": "mobile",
            "fps": 15,
            "width": 600,
            "save_dir": str(Path.home() / "Desktop"),
            "theme": "light",
        }
        try:
            if self.config_file.exists():
                with open(self.config_file, "r") as f:
                    self.config.update(json.load(f))
        except:
            pass

    def _save_config(self):
        try:
            self.config["url"] = self.url_entry.get()
            self.config["device"] = self.device_var.get()
            self.config["browser_mode"] = self.browser_mode.get()
            self.config["fps"] = self.fps_var.get()
            self.config["width"] = self.width_var.get()
            self.config["save_dir"] = str(self.save_dir)
            self.config["theme"] = Theme.current_mode
            with open(self.config_file, "w") as f:
                json.dump(self.config, f, indent=2)
        except:
            pass

    def _setup_ui(self):
        # 移除 Scrollbar 與 Canvas，改用直接佈局以節省空間
        self.main_frame = tk.Frame(self.root, bg=Theme.colors["BG_APP"])
        self.main_frame.pack(fill="both", expand=True)

        # Author Label - 顯眼且有版權感，置於底部右下角
        tk.Label(
            self.main_frame,
            text="Author: Hsiuchu Liu",
            font=(FONT_EN, 9, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack(side="bottom", anchor="e", padx=20, pady=20)

        # UI 建構
        self._build_header()
        self._create_card("🔗 網址設定 (URL)", self._ui_url)
        self._create_card("🌐 瀏覽器 (Browser)", self._ui_browser)
        self._create_card("🎬 錄影控制 (Recorder)", self._ui_recorder)
        self._create_card("💾 儲存設定 (Output)", self._ui_output)

        # Spacer
        # tk.Frame(self.main_frame, height=10, bg=Theme.colors["BG_APP"]).pack()

        # 移除滑鼠滾輪綁定，因為已無 Canvas
        # self._setup_mousewheel()

    def _build_header(self):
        # 減少 Padding (30 -> 15)
        header = tk.Frame(self.main_frame, bg=Theme.colors["BG_APP"], pady=15)
        header.pack(fill="x")

        # 標題使用 Calibri，字體微調 (26 -> 24)
        tk.Label(
            header,
            text="Website Screen Recorder",
            font=(FONT_EN, 24, "bold"),
            fg=Theme.colors["BTN_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack()
        tk.Label(
            header,
            text="製作可愛的 Demo 影片，簡單又快速！",
            font=(FONT_ZH, 11),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_APP"],
        ).pack(pady=2)

        btn_row = tk.Frame(header, bg=Theme.colors["BG_APP"])
        btn_row.pack(pady=5)

        # 按鈕高度微調 (35 -> 30)
        Theme.create_button(
            btn_row,
            "使用說明",
            lambda: TutorialWindow.show_help(self.root),
            kind="sub",
            width=100,
            height=30,
        ).pack(side="left", padx=5)
        if sys.platform == "darwin":
            Theme.create_button(
                btn_row,
                "Mac權限",
                lambda: TutorialWindow.show_macos_permission(self.root),
                kind="sub",
                width=100,
                height=30,
            ).pack(side="left", padx=5)

        Theme.create_button(
            btn_row,
            "手機模式教學",
            lambda: TutorialWindow.show_mobile_tutorial(self.root),
            kind="sub",
            width=120,
            height=30,
        ).pack(side="left", padx=5)

    def _create_card(self, title, content_fn):
        # 減少 Card 間距 (pady 10 -> 5)
        container = tk.Frame(
            self.main_frame, bg=Theme.colors["BG_APP"], padx=20, pady=5
        )
        container.pack(fill="x")

        tk.Label(
            container,
            text=title,
            font=(FONT_ZH, 14, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_APP"],
        ).pack(anchor="w", pady=(0, 2))

        # 減少 Card 內部間距 (pady 20 -> 10)
        card = tk.Frame(container, bg=Theme.colors["BG_CARD"], padx=20, pady=10)
        card.pack(fill="both")
        content_fn(card)

    def _ui_url(self, parent):
        tk.Label(
            parent,
            text="目標網址",
            font=(FONT_ZH, 11),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w")

        # 減少 Entry ipady (8 -> 5)
        self.url_entry = tk.Entry(
            parent,
            font=(FONT_ZH, 13),
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            relief="flat",
            insertbackground=Theme.colors["TEXT_MAIN"],
        )
        self.url_entry.pack(fill="x", ipady=5, pady=(0, 10))
        self.url_entry.insert(0, self.config["url"])

        tk.Label(
            parent,
            text="模擬裝置型號",
            font=(FONT_ZH, 11),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w")

        wrapper = tk.Frame(parent, bg=Theme.colors["BG_INPUT"])
        wrapper.pack(fill="x", ipady=2)

        om = tk.OptionMenu(wrapper, self.device_var, *ChromeLauncher.DEVICES.keys())
        om.config(
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_ZH, 12),
            highlightthickness=0,
            borderwidth=0,
            activebackground=Theme.colors["BG_INPUT"],
        )
        om["menu"].config(bg=Theme.colors["BG_CARD"], fg=Theme.colors["TEXT_MAIN"])
        om.pack(fill="x")

    def _ui_browser(self, parent):
        row1 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row1.pack(fill="x", pady=(0, 10))

        rb1 = tk.Radiobutton(
            row1,
            text="📱 Mobile Mode",
            variable=self.browser_mode,
            value="mobile",
            bg=Theme.colors["BG_CARD"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_EN, 11),
            selectcolor=Theme.colors["BG_INPUT"],
            activebackground=Theme.colors["BG_CARD"],
        )
        rb1.pack(side="left", padx=(0, 5))

        rb2 = tk.Radiobutton(
            row1,
            text="💻 Desktop Mode",
            variable=self.browser_mode,
            value="normal",
            bg=Theme.colors["BG_CARD"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_EN, 11),
            selectcolor=Theme.colors["BG_INPUT"],
            activebackground=Theme.colors["BG_CARD"],
        )
        rb2.pack(side="left")

        row2 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row2.pack(fill="x")

        Theme.create_button(
            row2, "開啟瀏覽器", self._open_browser, kind="main", width=150
        ).pack(side="left", padx=(0, 10))
        Theme.create_button(
            row2, "關閉", lambda: ChromeLauncher.close(), kind="danger", width=80
        ).pack(side="left")

        self.lbl_browser_status = tk.Label(
            row2,
            text="...",
            font=(FONT_ZH, 10),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        )
        self.lbl_browser_status.pack(side="left", padx=10)

    def _ui_recorder(self, parent):
        row1 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row1.pack(fill="x", pady=(0, 10))

        Theme.create_button(
            row1, "🔍 選擇錄影區域", self._select_region, kind="sub", width=140
        ).pack(side="left")

        # 區域標籤：背景色與 Start 按鈕相同 (亮粉紅)，文字為白色
        self.lbl_region = tk.Label(
            row1,
            text="尚未選擇",
            font=(FONT_ZH, 11, "bold"),
            fg=Theme.colors["TEXT_DARK"],
            bg=Theme.colors["BG_INPUT"],
            padx=10,
            pady=5,
        )
        self.lbl_region.pack(side="left", padx=15)

        row2 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row2.pack(fill="x", pady=(0, 10))

        tk.Label(
            row2,
            text="FPS:",
            bg=Theme.colors["BG_CARD"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_EN, 11),
        ).pack(side="left")
        tk.Spinbox(
            row2,
            from_=5,
            to=30,
            textvariable=self.fps_var,
            width=4,
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_EN, 11),
            relief="flat",
        ).pack(side="left", padx=5)

        tk.Label(
            row2,
            text="寬度:",
            bg=Theme.colors["BG_CARD"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_ZH, 11),
        ).pack(side="left", padx=(15, 0))
        tk.Spinbox(
            row2,
            from_=300,
            to=1920,
            textvariable=self.width_var,
            width=6,
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            font=(FONT_EN, 11),
            relief="flat",
        ).pack(side="left", padx=5)
        tk.Label(
            row2,
            text="px",
            bg=Theme.colors["BG_CARD"],
            fg=Theme.colors["TEXT_SUB"],
            font=(FONT_EN, 11),
        ).pack(side="left")

        # 開始錄影按鈕：變為亮粉紅
        self.btn_record = Theme.create_button(
            parent,
            "開始錄影",
            self._toggle_record,
            kind="success",
            width=200,
            height=45,
        )
        self.btn_record.pack(fill="x", pady=(5, 0))
        self.btn_record.configure(state="disabled", fg_color=Theme.colors["BTN_SUB"])

        self.lbl_status = tk.Label(
            parent,
            text="準備就緒",
            font=(FONT_ZH, 11),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        )
        self.lbl_status.pack(pady=(5, 0))

        self.progress = ttk.Progressbar(parent, mode="indeterminate")
        self.progress.pack(fill="x", pady=(5, 0))

    def _ui_output(self, parent):
        row = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row.pack(fill="x")

        self.entry_path = tk.Entry(
            row,
            textvariable=self.save_dir_var,
            font=(FONT_EN, 11),
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            relief="flat",
            state="readonly",
        )
        self.entry_path.pack(side="left", fill="x", expand=True, ipady=5)

        Theme.create_button(
            row, "📂", self._browse_dir, kind="sub", width=50, height=35
        ).pack(side="left", padx=(5, 0))

    # ==================== Logic ====================
    def _toggle_theme(self):
        Theme.toggle()
        self._refresh_theme(self.root)

    def _refresh_theme(self, widget):
        try:
            if isinstance(widget, (tk.Tk, tk.Toplevel)):
                widget.configure(bg=Theme.colors["BG_APP"])

            elif isinstance(widget, ctk.CTkButton):
                kind = getattr(widget, "kind", "sub")
                if kind == "main":
                    fg = Theme.colors["BTN_MAIN"]
                elif kind == "success":
                    fg = Theme.colors["BTN_SUCCESS"]
                elif kind == "danger":
                    fg = Theme.colors["BTN_DANGER"]
                else:
                    fg = Theme.colors["BTN_SUB"]

                txt = (
                    Theme.colors["TEXT_ON_BTN"]
                    if kind != "sub"
                    else Theme.colors["TEXT_DARK"]
                )

                try:
                    parent_bg = widget.master.cget("bg")
                except:
                    parent_bg = Theme.colors["BG_APP"]

                widget.configure(
                    fg_color=fg, text_color=txt, bg_color=parent_bg, hover_color=fg
                )

            elif isinstance(widget, tk.Label):
                cur_bg = widget.cget("bg")
                old_pal = Theme.PALETTES[
                    "light" if Theme.current_mode == "dark" else "dark"
                ]
                if cur_bg == old_pal["BG_APP"]:
                    # 若本來的顏色是 TEXT_SUB (灰色)，切換時也保持 TEXT_SUB，否則用 TEXT_MAIN
                    is_sub = (
                        str(widget.cget("fg")).lower()
                        == str(old_pal["TEXT_SUB"]).lower()
                    )
                    widget.configure(
                        bg=Theme.colors["BG_APP"],
                        fg=(
                            Theme.colors["TEXT_SUB"]
                            if is_sub
                            else Theme.colors["TEXT_MAIN"]
                        ),
                    )
                elif cur_bg == old_pal["BG_CARD"]:
                    widget.configure(
                        bg=Theme.colors["BG_CARD"],
                        fg=(
                            Theme.colors["TEXT_MAIN"]
                            if widget.cget("fg") != old_pal["TEXT_SUB"]
                            else Theme.colors["TEXT_SUB"]
                        ),
                    )
                elif cur_bg == old_pal["BG_INPUT"]:  # Badge
                    # 若為 badge，更新背景與文字顏色
                    widget.configure(
                        bg=Theme.colors["BG_INPUT"], fg=Theme.colors["TEXT_DARK"]
                    )

            elif isinstance(widget, tk.Frame):
                cur_bg = widget.cget("bg")
                old_pal = Theme.PALETTES[
                    "light" if Theme.current_mode == "dark" else "dark"
                ]
                if cur_bg == old_pal["BG_APP"]:
                    widget.configure(bg=Theme.colors["BG_APP"])
                elif cur_bg == old_pal["BG_CARD"]:
                    widget.configure(bg=Theme.colors["BG_CARD"])
                elif cur_bg == old_pal["BG_INPUT"]:
                    widget.configure(bg=Theme.colors["BG_INPUT"])

            elif isinstance(widget, tk.Entry):
                widget.configure(
                    bg=Theme.colors["BG_INPUT"],
                    fg=Theme.colors["TEXT_MAIN"],
                    insertbackground=Theme.colors["TEXT_MAIN"],
                )

            elif isinstance(widget, tk.Spinbox):
                widget.configure(
                    bg=Theme.colors["BG_INPUT"], fg=Theme.colors["TEXT_MAIN"]
                )

            elif isinstance(widget, tk.Radiobutton):
                widget.configure(
                    bg=Theme.colors["BG_CARD"],
                    fg=Theme.colors["TEXT_MAIN"],
                    selectcolor=Theme.colors["BG_INPUT"],
                    activebackground=Theme.colors["BG_CARD"],
                )

            elif isinstance(widget, tk.OptionMenu):
                widget.configure(
                    bg=Theme.colors["BG_INPUT"],
                    fg=Theme.colors["TEXT_MAIN"],
                    activebackground=Theme.colors["BG_INPUT"],
                )
                widget["menu"].configure(
                    bg=Theme.colors["BG_CARD"], fg=Theme.colors["TEXT_MAIN"]
                )

        except Exception:
            pass

        for child in widget.winfo_children():
            self._refresh_theme(child)

    def _open_browser(self):
        url = self.url_entry.get()
        if not url:
            return
        self.lbl_browser_status.config(text="啟動中...")

        def run():
            try:
                if self.browser_mode.get() == "mobile":
                    ChromeLauncher.launch_mobile(url, self.device_var.get())
                else:
                    ChromeLauncher.launch_normal(url)
                self.root.after(
                    0,
                    lambda: self.lbl_browser_status.config(
                        text="已開啟", fg=Theme.colors["BTN_SUCCESS"]
                    ),
                )
            except Exception:
                self.root.after(0, lambda: messagebox.showerror("錯誤", str(e)))
                self.root.after(
                    0,
                    lambda: self.lbl_browser_status.config(
                        text="失敗", fg=Theme.colors["BTN_DANGER"]
                    ),
                )

        threading.Thread(target=run, daemon=True).start()

    def _select_region(self):
        sel = RegionSelector()
        mon = sel.select_monitor(self.root)
        self.root.withdraw()
        time.sleep(0.5)
        # 修正：傳入 root 以建立 Toplevel
        region = sel.select(self.root, mon)
        self.root.deiconify()

        if region:
            self.region = region
            # 選定後，標籤背景改為 Badge 顏色 (亮粉紅)，文字改為白色 (TEXT_ON_BTN)
            self.lbl_region.config(
                text=f"{region['width']}x{region['height']}",
                bg=Theme.colors["BADGE_BG"],
                fg=Theme.colors["TEXT_ON_BTN"],
            )
            self.btn_record.configure(
                state="normal", fg_color=Theme.colors["BTN_SUCCESS"]
            )

    def _toggle_record(self):
        if not hasattr(self, "recorder") or not self.recorder:
            # Start
            self.btn_record.configure(state="disabled")

            count = 3

            def tick():
                nonlocal count
                if count > 0:
                    self.lbl_status.config(
                        text=f"倒數 {count}...", fg=Theme.colors["BTN_MAIN"]
                    )
                    self.btn_record.configure(
                        text=f"準備 {count}...", fg_color=Theme.colors["BTN_SUB"]
                    )
                    self.root.after(1000, tick)
                    count -= 1
                else:
                    self.recorder = ScreenRecorder(self.region, self.fps_var.get())
                    self.recorder.start()
                    self.btn_record.configure(
                        text="停止錄影",
                        state="normal",
                        fg_color=Theme.colors["BTN_DANGER"],
                    )
                    self.lbl_status.config(
                        text="● 錄影中...", fg=Theme.colors["BTN_DANGER"]
                    )
                    self.progress.start()

            tick()
        else:
            # Stop
            self.lbl_status.config(
                text="處理 GIF 中，請稍候...", fg=Theme.colors["TEXT_MAIN"]
            )
            self.btn_record.configure(state="disabled")

            def process():
                frames = self.recorder.stop()
                self.recorder = None
                if frames:
                    name = f"Demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.gif"
                    path = os.path.join(self.save_dir, name)
                    GifConverter.convert(
                        frames, path, self.fps_var.get(), self.width_var.get()
                    )
                    self.root.after(0, lambda: self._done(path, len(frames)))
                else:
                    self.root.after(0, lambda: self._done(None, 0))

            threading.Thread(target=process, daemon=True).start()

    def _done(self, path, frames):
        self.progress.stop()
        if path:
            self.lbl_status.config(
                text=f"完成！共 {frames} 幀", fg=Theme.colors["BTN_SUCCESS"]
            )
            messagebox.showinfo("成功", f"GIF 已儲存：\n{path}")
        else:
            self.lbl_status.config(
                text="錄製失敗或無畫面", fg=Theme.colors["BTN_DANGER"]
            )

        self.btn_record.configure(
            text="開始錄影", state="normal", fg_color=Theme.colors["BTN_SUCCESS"]
        )

    def _browse_dir(self):
        d = filedialog.askdirectory(initialdir=self.save_dir)
        if d:
            self.save_dir = Path(d)
            self.save_dir_var.set(str(self.save_dir))

    def _setup_mousewheel(self):
        # 因為移除 Canvas，此功能可移除或留空
        pass

    def _on_close(self):
        self._save_config()
        ChromeLauncher.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
