#!/usr/bin/env python3
"""
Mobile Web Recorder - Cute Edition v3.5
"""

import subprocess
import sys
import os
import time
import threading
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mss
from PIL import Image, ImageDraw, ImageTk
import numpy as np


# ==================== 主題管理 (Theme Manager) ====================
class Theme:
    # 定義兩種色票
    PALETTES = {
        "light": {
            "BG_BACKGROUND": "#FFF9FB",  # 極淡粉紅
            "BG_CARD": "#FFFFFF",  # 純白
            "BG_INPUT": "#F7F1F3",  # 淡灰粉
            "BTN_PRIMARY": "#FFB7B2",  # 柔和粉紅
            "BTN_SUCCESS": "#B5EAD7",  # 薄荷綠
            "BTN_DANGER": "#FF9AA2",  # 鮭魚粉
            "BTN_SECONDARY": "#E2F0CB",  # 檸檬黃綠
            "BTN_NEUTRAL": "#F0E4E8",  # 中性色
            "HOVER_LIGHT": "#FFFFFF",
            "TEXT_MAIN": "#6B5B5B",  # 暖深灰
            "TEXT_SUB": "#9E8C8C",  # 暖淺灰
            "TEXT_ON_BTN": "#5D4E4E",  # 按鈕深字
            "BORDER": "#FFDAC1",  # 蜜桃色
            "BADGE_BG": "#E2F0CB",  # 區域標籤背景
            "SCROLL_BG": "#F0E4E8",
        },
        "dark": {  # 暖棕色調 (Warm Brown / Coffee)
            "BG_BACKGROUND": "#3E3232",  # 深咖啡
            "BG_CARD": "#504040",  # 可可色
            "BG_INPUT": "#302626",  # 深黑咖 (輸入框背景)
            "BTN_PRIMARY": "#D4A5A5",  # 藕粉色 (保持粉彩)
            "BTN_SUCCESS": "#8FB396",  # 抹茶綠
            "BTN_DANGER": "#CC8080",  # 豆沙紅
            "BTN_SECONDARY": "#B5C191",  # 芥末黃
            "BTN_NEUTRAL": "#756363",  # 灰咖
            "HOVER_LIGHT": "#8F7575",
            "TEXT_MAIN": "#F2E6E6",  # 杏仁白
            "TEXT_SUB": "#C5B4B4",  # 奶茶灰
            "TEXT_ON_BTN": "#2B2222",  # 深濃縮咖
            "BORDER": "#756363",
            "BADGE_BG": "#B5C191",
            "SCROLL_BG": "#504040",
        },
    }

    current_mode = "light"
    colors = PALETTES["light"]

    @classmethod
    def toggle(cls):
        cls.current_mode = "dark" if cls.current_mode == "light" else "light"
        cls.colors = cls.PALETTES[cls.current_mode]
        return cls.current_mode

    @staticmethod
    def pointer_cursor():
        return "pointinghand" if sys.platform == "darwin" else "hand2"

    @staticmethod
    def create_button(parent, text, command, bg_key, hover_text=None, **kwargs):
        """
        創建可愛風格的按鈕
        :param hover_text: 滑鼠移上去時顯示的文字 (若無則不變)
        """
        font = kwargs.pop("font", ("微軟正黑體", 12, "bold"))
        pady = kwargs.pop("pady", 12)
        padx = kwargs.pop("padx", 24)
        fg_color = kwargs.pop("fg", Theme.colors["TEXT_ON_BTN"])
        bg_color = Theme.colors[bg_key]

        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=font,
            bg=bg_color,
            fg=fg_color,
            relief="flat",
            borderwidth=0,
            padx=padx,
            pady=pady,
            cursor=Theme.pointer_cursor(),
            activebackground=Theme.colors["HOVER_LIGHT"],
            activeforeground=fg_color,
            **kwargs,
        )

        # 儲存狀態以便動態更新
        btn.bg_key = bg_key
        btn.default_text = text  # 記住原本的 Icon/文字
        btn.hover_text = hover_text

        def on_enter(e):
            # 1. 顏色變亮
            if Theme.current_mode == "light":
                btn.config(bg="#FFFFFF")
            else:
                btn.config(bg="#9E8282")

            # 2. 顯示懸停文字
            if btn.hover_text:
                btn.config(text=btn.hover_text)

        def on_leave(e):
            # 1. 恢復顏色
            btn.config(bg=Theme.colors[btn.bg_key])

            # 2. 恢復原本文字/Icon
            if btn.hover_text:
                btn.config(text=btn.default_text)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        return btn


# ==================== 教學視窗 ====================
class TutorialWindow:
    @staticmethod
    def show_mobile_tutorial(parent):
        win = tk.Toplevel(parent)
        win.title("🎀 Mobile Mode 教學")
        win.geometry("550x650")  # 配合 App 變窄
        win.configure(bg=Theme.colors["BG_BACKGROUND"])
        win.transient(parent)
        win.grab_set()

        win.bg_key = "BG_BACKGROUND"
        win.update_idletasks()
        try:
            x = parent.winfo_x() + (parent.winfo_width() - 550) // 2
            y = parent.winfo_y() + 50
        except:
            x, y = 100, 100
        win.geometry(f"+{int(x)}+{int(y)}")

        tk.Label(
            win,
            text="📱 如何使用開發者工具模擬手機裝置",
            font=("微軟正黑體", 18, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(pady=25)

        container = tk.Frame(win, bg=Theme.colors["BG_BACKGROUND"])
        container.pack(fill="both", expand=True, padx=30)

        steps = [
            ("步驟 1：開啟開發者工具", "Windows: 按 F12\nMac: 按 ⌘ + ⌥ + I"),
            (
                "步驟 2：切換裝置檢視",
                "點擊開發者工具左上角的「手機平板圖示」\n或按 Ctrl/⌘ + Shift + M",
            ),
            (
                "步驟 3：選擇型號",
                "在瀏覽器頂部選單，選擇您想要的手機型號\n(例如 iPhone 12 Pro)",
            ),
            ("步驟 4：重新整理", "按 F5 或重新整理頁面，\n讓網站正確載入手機版面"),
        ]

        for title, desc in steps:
            card = tk.Frame(container, bg=Theme.colors["BG_CARD"], padx=20, pady=15)
            card.pack(fill="x", pady=8)

            tk.Label(
                card,
                text=title,
                font=("微軟正黑體", 13, "bold"),
                fg=Theme.colors["TEXT_MAIN"],
                bg=Theme.colors["BG_CARD"],
            ).pack(anchor="w")

            tk.Label(
                card,
                text=desc,
                font=("微軟正黑體", 11),
                fg=Theme.colors["TEXT_SUB"],
                bg=Theme.colors["BG_CARD"],
                justify="left",
            ).pack(anchor="w", pady=(5, 0))

        Theme.create_button(
            win,
            text="我學會了！ ✨",
            command=win.destroy,
            bg_key="BTN_PRIMARY",
            font=("微軟正黑體", 12, "bold"),
        ).pack(pady=30)

    @staticmethod
    def show_help(parent):
        win = tk.Toplevel(parent)
        win.title("💡 使用說明")
        win.geometry("550x650")
        win.configure(bg=Theme.colors["BG_BACKGROUND"])
        win.transient(parent)
        win.grab_set()

        win.update_idletasks()
        try:
            x = parent.winfo_x() + (parent.winfo_width() - 550) // 2
            y = parent.winfo_y() + 50
        except:
            x, y = 100, 100
        win.geometry(f"+{int(x)}+{int(y)}")

        tk.Label(
            win,
            text="💡 操作流程",
            font=("微軟正黑體", 18, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(pady=25)

        container = tk.Frame(win, bg=Theme.colors["BG_BACKGROUND"])
        container.pack(fill="both", expand=True, padx=30)

        items = [
            ("1. 設定環境", "輸入網址並選擇模式 (手機/電腦)，\n點擊開啟瀏覽器。"),
            (
                "2. 鎖定畫面",
                "點擊「選擇錄影區域」，\n將半透明視窗覆蓋在您想錄影的位置。",
            ),
            ("3. 開始錄製", "按下「開始錄影」，進行您的操作，\n完成後點擊停止。"),
            ("4. 等待生成", "程式會自動將影片轉換為 GIF，\n並儲存到桌面。"),
        ]

        for title, desc in items:
            card = tk.Frame(container, bg=Theme.colors["BG_CARD"], padx=20, pady=15)
            card.pack(fill="x", pady=8)

            tk.Label(
                card,
                text=title,
                font=("微軟正黑體", 13, "bold"),
                fg=Theme.colors["TEXT_MAIN"],
                bg=Theme.colors["BG_CARD"],
            ).pack(anchor="w")

            tk.Label(
                card,
                text=desc,
                font=("微軟正黑體", 11),
                fg=Theme.colors["TEXT_SUB"],
                bg=Theme.colors["BG_CARD"],
                justify="left",
            ).pack(anchor="w", pady=(5, 0))

        Theme.create_button(
            win,
            text="開始使用 📍",
            command=win.destroy,
            bg_key="BTN_SUCCESS",
            font=("微軟正黑體", 12, "bold"),
        ).pack(pady=30)

    @staticmethod
    def show_macos_permission(parent):
        if sys.platform != "darwin":
            return
        win = tk.Toplevel(parent)
        win.title("📂 macOS 權限")
        win.geometry("500x420")
        win.configure(bg=Theme.colors["BG_BACKGROUND"])
        win.transient(parent)
        win.grab_set()

        win.update_idletasks()
        try:
            x = parent.winfo_x() + (parent.winfo_width() - 500) // 2
            y = parent.winfo_y() + 100
        except:
            x, y = 100, 100
        win.geometry(f"+{int(x)}+{int(y)}")

        tk.Label(
            win,
            text="🛡️",
            font=("Arial", 60),
            fg=Theme.colors["BTN_DANGER"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(pady=20)
        tk.Label(
            win,
            text="需要螢幕錄製權限",
            font=("微軟正黑體", 18, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack()
        tk.Label(
            win,
            text="為了錄製網頁畫面，\n請至「系統設定」開啟權限。\n\n1. 隱私權與安全性 > 螢幕錄製\n2. 允許 Terminal 或 Python\n3. 重啟程式",
            font=("微軟正黑體", 12),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_BACKGROUND"],
            justify="center",
        ).pack(pady=20)

        btn_frame = tk.Frame(win, bg=Theme.colors["BG_BACKGROUND"])
        btn_frame.pack(pady=10)

        def open_settings():
            subprocess.run(
                [
                    "open",
                    "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture",
                ]
            )

        Theme.create_button(
            btn_frame,
            text="前往設定 ⚙️",
            command=open_settings,
            bg_key="BTN_SECONDARY",
            font=("微軟正黑體", 11, "bold"),
        ).pack(side="left", padx=10)
        Theme.create_button(
            btn_frame,
            text="已設定完成 ☑️",
            command=win.destroy,
            bg_key="BTN_PRIMARY",
            font=("微軟正黑體", 11),
        ).pack(side="left", padx=10)


# ==================== 區域選擇器 ====================
class RegionSelector:
    def __init__(self):
        self.region = None
        self.monitors = []
        self.selected_monitor = None

    def select_monitor(self, parent=None):
        with mss.mss() as sct:
            self.monitors = list(sct.monitors)

        if len(self.monitors) <= 2:
            self.selected_monitor = self.monitors[1]
            return self.selected_monitor

        dialog = tk.Toplevel(parent) if parent else tk.Tk()
        dialog.title("選擇螢幕")
        dialog.geometry("450x350")
        dialog.configure(bg=Theme.colors["BG_BACKGROUND"])
        if parent:
            dialog.transient(parent)
        dialog.grab_set()

        dialog.update_idletasks()
        try:
            if parent:
                x = (
                    parent.winfo_x()
                    + (parent.winfo_width() - dialog.winfo_width()) // 2
                )
                y = (
                    parent.winfo_y()
                    + (parent.winfo_height() - dialog.winfo_height()) // 2
                )
            else:
                x = (dialog.winfo_screenwidth() - dialog.winfo_width()) // 2
                y = (dialog.winfo_screenheight() - dialog.winfo_height()) // 2
        except:
            x, y = 100, 100
        dialog.geometry(f"+{int(x)}+{int(y)}")

        tk.Label(
            dialog,
            text="🖥️ 請選擇操作螢幕",
            font=("微軟正黑體", 16, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(pady=25)

        selected = tk.IntVar(value=1)
        frame = tk.Frame(dialog, bg=Theme.colors["BG_BACKGROUND"])
        frame.pack(padx=40, fill="both", expand=True)

        for i, m in enumerate(self.monitors[1:], 1):
            txt = f"螢幕 {i} ({m['width']} x {m['height']})" + (
                " 🌟主畫面" if i == 1 else ""
            )

            rb_frame = tk.Frame(frame, bg=Theme.colors["BG_BACKGROUND"])
            rb_frame.pack(anchor="w", pady=8)

            tk.Radiobutton(
                rb_frame,
                text=txt,
                variable=selected,
                value=i,
                font=("微軟正黑體", 12),
                fg=Theme.colors["TEXT_MAIN"],
                bg=Theme.colors["BG_BACKGROUND"],
                selectcolor=Theme.colors["BG_INPUT"],
                activebackground=Theme.colors["BG_BACKGROUND"],
                cursor=Theme.pointer_cursor(),
            ).pack(side="left")

        result = {"ok": False}

        def confirm():
            result["ok"] = True
            self.selected_monitor = self.monitors[selected.get()]
            dialog.destroy()

        Theme.create_button(
            dialog,
            text="確定選擇 ✨",
            command=confirm,
            bg_key="BTN_PRIMARY",
            font=("微軟正黑體", 12, "bold"),
        ).pack(pady=25)

        dialog.wait_window()
        return self.selected_monitor if result["ok"] else None

    def select(self, monitor=None):
        if not monitor:
            monitor = self.selected_monitor or {
                "left": 0,
                "top": 0,
                "width": 1920,
                "height": 1080,
            }

        self.region = None
        root = tk.Tk()
        root.withdraw()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.geometry(
            f"{monitor['width']}x{monitor['height']}+{monitor['left']}+{monitor['top']}"
        )
        root.attributes("-alpha", 0.3)
        root.configure(bg="black")

        canvas = tk.Canvas(root, cursor="cross", bg="black", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        offset_x, offset_y = monitor["left"], monitor["top"]
        start = [0, 0]
        rect_id = [None]
        text_id = [None]

        canvas.create_text(
            monitor["width"] // 2,
            150,
            text="請拖曳滑鼠框選錄影區域\n( 按 ESC 取消 )",
            fill="white",
            justify="center",
            font=("微軟正黑體", 28, "bold"),
        )

        def on_press(e):
            start[0], start[1] = e.x, e.y
            if rect_id[0]:
                canvas.delete(rect_id[0])
            if text_id[0]:
                canvas.delete(text_id[0])

        def on_drag(e):
            if rect_id[0]:
                canvas.delete(rect_id[0])
            if text_id[0]:
                canvas.delete(text_id[0])
            rect_id[0] = canvas.create_rectangle(
                start[0],
                start[1],
                e.x,
                e.y,
                outline=Theme.colors["BTN_PRIMARY"],
                width=4,
                fill=Theme.colors["BG_CARD"],
                stipple="gray50",
            )
            w, h = abs(e.x - start[0]), abs(e.y - start[1])
            text_id[0] = canvas.create_text(
                (start[0] + e.x) // 2,
                (start[1] + e.y) // 2,
                text=f"{w}×{h}",
                fill=Theme.colors["BTN_PRIMARY"],
                font=("Arial", 16, "bold"),
            )

        def on_release(e):
            x1, y1 = min(start[0], e.x), min(start[1], e.y)
            x2, y2 = max(start[0], e.x), max(start[1], e.y)
            if x2 - x1 > 10 and y2 - y1 > 10:
                self.region = {
                    "left": x1 + offset_x,
                    "top": y1 + offset_y,
                    "width": x2 - x1,
                    "height": y2 - y1,
                }
            close()

        def close():
            try:
                root.quit()
                root.destroy()
            except:
                pass

        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)
        root.bind("<Escape>", lambda e: close())

        root.deiconify()
        root.focus_force()
        root.mainloop()
        return self.region


# ==================== 錄影核心 ====================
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

    def _capture_macos(self):
        import tempfile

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
                timeout=3,
            )
            if os.path.exists(path):
                img = Image.open(path).convert("RGB")
                return np.array(img)
        except:
            pass
        finally:
            try:
                os.unlink(path)
            except:
                pass
        return None

    def _capture_mss(self):
        try:
            with mss.mss() as sct:
                shot = sct.grab(self.region)
                return np.array(
                    Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
                )
        except:
            return None

    def _loop(self):
        interval = 1.0 / self.fps
        is_mac = sys.platform == "darwin"
        while self.recording:
            t0 = time.time()
            frame = self._capture_macos() if is_mac else None
            if frame is None:
                frame = self._capture_mss()
            if frame is not None:
                self.frames.append(frame)
            elapsed = time.time() - t0
            if elapsed < interval:
                time.sleep(interval - elapsed)


# ==================== GIF 處理 ====================
class GifConverter:
    @staticmethod
    def convert(frames, path, fps=15, max_width=480):
        if not frames:
            return
        processed = []
        for f in frames:
            img = Image.fromarray(f)
            if max_width and img.width > max_width:
                ratio = max_width / img.width
                img = img.resize(
                    (max_width, int(img.height * ratio)), Image.Resampling.LANCZOS
                )
            processed.append(img)
        processed[0].save(
            path,
            save_all=True,
            append_images=processed[1:],
            duration=int(1000 / fps),
            loop=0,
            optimize=True,
        )
        return path


# ==================== 瀏覽器自動化 ====================
class ChromeLauncher:
    DEVICES = {
        "iPhone 14 Pro Max": {
            "w": 430,
            "h": 932,
            "pr": 3.0,
            "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
        },
        "iPhone 14": {
            "w": 390,
            "h": 844,
            "pr": 3.0,
            "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)",
        },
        "Samsung Galaxy S21": {
            "w": 360,
            "h": 800,
            "pr": 3.0,
            "ua": "Mozilla/5.0 (Linux; Android 12; SM-G991B)",
        },
        "iPad Pro": {
            "w": 1024,
            "h": 1366,
            "pr": 2.0,
            "ua": "Mozilla/5.0 (iPad; CPU OS 16_0 like Mac OS X)",
        },
        "Desktop HD": {
            "w": 1440,
            "h": 900,
            "pr": 1.0,
            "ua": "",
        },
    }
    _driver = None

    @classmethod
    def _setup(cls):
        try:
            pass
        except:
            subprocess.check_call(
                [
                    sys.executable,
                    "-m",
                    "pip",
                    "install",
                    "selenium",
                    "webdriver-manager",
                    "--break-system-packages",
                    "-q",
                ]
            )

    @classmethod
    def launch_mobile(cls, url, device="iPhone 14 Pro Max"):
        cls._setup()
        cls.close()
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service

        d = cls.DEVICES.get(device, cls.DEVICES["iPhone 14 Pro Max"])
        opts = Options()
        opts.add_experimental_option(
            "mobileEmulation",
            {
                "deviceMetrics": {
                    "width": d["w"],
                    "height": d["h"],
                    "pixelRatio": d["pr"],
                    "touch": True,
                },
                "userAgent": d["ua"],
            },
        )
        opts.add_argument("--disable-extensions")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument(f"--window-size={d['w']},{d['h'] + 150}")
        opts.page_load_strategy = "eager"

        try:
            from webdriver_manager.chrome import ChromeDriverManager

            cls._driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()), options=opts
            )
        except:
            cls._driver = webdriver.Chrome(options=opts)
        cls._driver.get(url)
        return cls._driver

    @classmethod
    def launch_normal(cls, url):
        cls._setup()
        cls.close()
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service

        opts = Options()
        opts.add_argument("--disable-extensions")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--window-size=1280,900")
        opts.page_load_strategy = "eager"

        try:
            from webdriver_manager.chrome import ChromeDriverManager

            cls._driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()), options=opts
            )
        except:
            cls._driver = webdriver.Chrome(options=opts)
        cls._driver.get(url)
        return cls._driver

    @classmethod
    def close(cls):
        if cls._driver:
            try:
                cls._driver.quit()
            except:
                pass
            cls._driver = None


# ==================== 主應用程式 ====================
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🌸 Web Recorder Maker")
        # 3. 縮窄視窗，拉高高度
        self.root.geometry("550x950")
        self.root.configure(bg=Theme.colors["BG_BACKGROUND"])
        self.root.minsize(500, 800)

        self._set_app_icon()

        self.recorder = None
        self.region = None
        self.browser_mode = tk.StringVar(value="mobile")
        self.save_dir = Path.home() / "Desktop"

        self._setup_styles()
        self._build_ui()
        self._setup_scrolling()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _set_app_icon(self):
        try:
            size = 64
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.ellipse(
                (4, 4, size - 4, size - 4), fill="#FFB7B2", outline="#FFFFFF", width=2
            )
            draw.text(
                (size // 2 - 10, size // 2 - 8), "REC", fill="white", font_size=12
            )
            icon = ImageTk.PhotoImage(img)
            self.root.iconphoto(False, icon)
        except:
            pass

    def _switch_theme(self):
        """切換主題並刷新顏色"""
        mode = Theme.toggle()
        new_icon = "🎨"

        # 嘗試刷新全域背景與元件
        self._refresh_widgets(self.root)
        self._setup_styles()

        # 強制刷新特定元件
        self.theme_btn.config(text=new_icon)
        self.theme_btn.default_text = new_icon

    def _refresh_widgets(self, widget):
        try:
            w_type = widget.winfo_class()
            old_bg = widget.cget("bg")

            # 對照 Palette 轉換
            for key, color in Theme.PALETTES["light"].items():
                if color == old_bg:
                    if key in Theme.PALETTES["dark"]:
                        widget.config(bg=Theme.PALETTES["dark"][key])
            for key, color in Theme.PALETTES["dark"].items():
                if color == old_bg:
                    if key in Theme.PALETTES["light"]:
                        widget.config(bg=Theme.PALETTES["light"][key])

            # 按鈕特殊處理
            if hasattr(widget, "bg_key"):
                widget.config(
                    bg=Theme.colors[widget.bg_key], fg=Theme.colors["TEXT_ON_BTN"]
                )

            # 文字顏色
            try:
                fg = widget.cget("fg")
                if fg in [
                    Theme.PALETTES["light"]["TEXT_MAIN"],
                    Theme.PALETTES["dark"]["TEXT_MAIN"],
                ]:
                    widget.config(fg=Theme.colors["TEXT_MAIN"])
                elif fg in [
                    Theme.PALETTES["light"]["TEXT_SUB"],
                    Theme.PALETTES["dark"]["TEXT_SUB"],
                ]:
                    widget.config(fg=Theme.colors["TEXT_SUB"])
                elif fg in [
                    Theme.PALETTES["light"]["TEXT_ON_BTN"],
                    Theme.PALETTES["dark"]["TEXT_ON_BTN"],
                ]:
                    widget.config(fg=Theme.colors["TEXT_ON_BTN"])
            except:
                pass

            # 輸入框游標顏色與 Readonly 顏色修正
            if w_type == "Entry":
                widget.config(insertbackground=Theme.colors["TEXT_MAIN"])
                if widget.cget("state") == "readonly":
                    widget.config(readonlybackground=Theme.colors["BG_INPUT"])

            for child in widget.winfo_children():
                self._refresh_widgets(child)

        except Exception:
            pass

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # 4. Scrollbar 加寬
        style.configure(
            "Vertical.TScrollbar",
            width=25,
            arrowsize=20,
            background=Theme.colors["BG_CARD"],
            troughcolor=Theme.colors["BG_INPUT"],
        )

        # 2. 修正 Combobox 樣式，移除自定義選取色，使用系統默認以避免顏色怪異
        # 但設定列表背景色
        self.root.option_add("*TCombobox*Listbox.background", Theme.colors["BG_INPUT"])
        self.root.option_add("*TCombobox*Listbox.foreground", Theme.colors["TEXT_MAIN"])

        style.map(
            "TCombobox",
            fieldbackground=[("readonly", Theme.colors["BG_INPUT"])],
            background=[("readonly", Theme.colors["BG_INPUT"])],
        )

        style.configure(
            "TCombobox",
            fieldbackground=Theme.colors["BG_INPUT"],
            background=Theme.colors["BG_INPUT"],
            foreground=Theme.colors["TEXT_MAIN"],
            arrowcolor=Theme.colors["TEXT_MAIN"],
            borderwidth=0,
        )

        style.configure(
            "TSpinbox",
            fieldbackground=Theme.colors["BG_INPUT"],
            background=Theme.colors["BG_INPUT"],
            foreground=Theme.colors["TEXT_MAIN"],
            arrowcolor=Theme.colors["TEXT_MAIN"],
        )

        style.configure(
            "Horizontal.TProgressbar",
            background=Theme.colors["BTN_SUCCESS"],
            troughcolor=Theme.colors["BG_INPUT"],
            bordercolor=Theme.colors["BG_INPUT"],
            lightcolor=Theme.colors["BTN_SUCCESS"],
            darkcolor=Theme.colors["BTN_SUCCESS"],
        )

    def _enable_text_shortcuts(self, widget):
        def select_all(event):
            widget.select_range(0, "end")
            widget.icursor("end")
            return "break"

        modifier = "Meta" if sys.platform == "darwin" else "Control"
        widget.bind(f"<{modifier}-a>", select_all)
        widget.bind(f"<{modifier}-A>", select_all)

    def _build_ui(self):
        self.canvas = tk.Canvas(
            self.root, bg=Theme.colors["BG_BACKGROUND"], highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            self.root, orient="vertical", command=self.canvas.yview
        )
        main = tk.Frame(self.canvas, bg=Theme.colors["BG_BACKGROUND"])

        main.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        # 配合新寬度調整 Canvas 視窗
        self.canvas.create_window((0, 0), window=main, anchor="nw", width=520)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # ===== Header =====
        header = tk.Frame(main, bg=Theme.colors["BG_BACKGROUND"])
        header.pack(fill="x", padx=30, pady=(40, 20))

        tk.Label(
            header,
            text="🌸 Web Recorder",
            font=("微軟正黑體", 28, "bold"),
            fg=Theme.colors["BTN_PRIMARY"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(side="top", anchor="center")

        tk.Label(
            header,
            text="製作可愛的 Demo 影片，簡單又快速！",
            font=("微軟正黑體", 12),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(side="top", anchor="center", pady=(5, 15))

        # Function Buttons
        btn_frame = tk.Frame(header, bg=Theme.colors["BG_BACKGROUND"])
        btn_frame.pack(side="top", anchor="center")

        # 5. Icon 優化 (🌑, 🛡️, 📲, 💡)
        self.theme_btn = Theme.create_button(
            btn_frame,
            text="❤️",
            hover_text="深色模式切換",
            command=self._switch_theme,
            bg_key="BTN_NEUTRAL",
            font=("Arial", 16),
            padx=12,
            pady=8,
        )
        self.theme_btn.pack(side="left", padx=5)

        if sys.platform == "darwin":
            Theme.create_button(
                btn_frame,
                text="🧡",
                hover_text="權限設定",
                command=lambda: TutorialWindow.show_macos_permission(self.root),
                bg_key="BTN_DANGER",
                font=("Arial", 16),
                padx=12,
                pady=8,
            ).pack(side="left", padx=5)

        Theme.create_button(
            btn_frame,
            text="💛",  # Mobile Icon
            hover_text="瀏覽器切換 Mobile 模式教學",
            command=lambda: TutorialWindow.show_mobile_tutorial(self.root),
            bg_key="BTN_NEUTRAL",
            font=("Arial", 16),
            padx=12,
            pady=8,
        ).pack(side="left", padx=5)

        Theme.create_button(
            btn_frame,
            text="💚",  # Idea/Help Icon
            hover_text="功能使用說明",
            command=lambda: TutorialWindow.show_help(self.root),
            bg_key="BTN_NEUTRAL",
            font=("Arial", 16),
            padx=12,
            pady=8,
        ).pack(side="left", padx=5)

        # ===== Sections =====
        self._card(main, "🔗 網址設定 (URL)", self._url_section)
        self._card(main, "🌐 瀏覽器 (Browser)", self._browser_section)
        self._card(main, "🎬 錄影控制 (Recorder)", self._recording_section)
        self._card(main, "💾 儲存與輸出 (Save)", self._output_section)

        tk.Frame(main, height=60, bg=Theme.colors["BG_BACKGROUND"]).pack()

    def _setup_scrolling(self):
        def _scroll(delta):
            self.canvas.yview_scroll(int(delta), "units")

        def _on_mousewheel(event):
            _scroll(-1 * (event.delta / 120))

        def _on_linux_scroll_up(event):
            _scroll(-1)

        def _on_linux_scroll_down(event):
            _scroll(1)

        def _on_key_up(event):
            _scroll(-1)

        def _on_key_down(event):
            _scroll(1)

        self.root.bind_all("<MouseWheel>", _on_mousewheel)
        self.root.bind_all("<Button-4>", _on_linux_scroll_up)
        self.root.bind_all("<Button-5>", _on_linux_scroll_down)
        self.root.bind_all("<Up>", _on_key_up)
        self.root.bind_all("<Down>", _on_key_down)

    def _card(self, parent, title, content_func):
        container = tk.Frame(parent, bg=Theme.colors["BG_BACKGROUND"])
        container.pack(fill="x", padx=30, pady=15)

        tk.Label(
            container,
            text=title,
            font=("微軟正黑體", 16, "bold"),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_BACKGROUND"],
        ).pack(anchor="w", pady=(0, 10))

        card_border = tk.Frame(container, bg=Theme.colors["BORDER"], padx=1, pady=1)
        card_border.pack(fill="both")

        card = tk.Frame(card_border, bg=Theme.colors["BG_CARD"], padx=25, pady=25)
        card.pack(fill="both")

        content_func(card)

    def _url_section(self, parent):
        tk.Label(
            parent,
            text="請輸入目標網址：",
            font=("微軟正黑體", 13),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w")

        self.url_entry = tk.Entry(
            parent,
            font=("Arial", 14),
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            insertbackground=Theme.colors["TEXT_MAIN"],
            relief="flat",
        )
        self.url_entry.pack(fill="x", pady=(10, 20), ipady=10)
        self.url_entry.insert(0, "https://")
        self._enable_text_shortcuts(self.url_entry)

        tk.Label(
            parent,
            text="模擬裝置型號：",
            font=("微軟正黑體", 13),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w")

        self.device_var = tk.StringVar(value="iPhone 14 Pro Max")
        combo = ttk.Combobox(
            parent,
            textvariable=self.device_var,
            values=list(ChromeLauncher.DEVICES.keys()),
            state="readonly",
            font=("Arial", 13),
        )
        combo.pack(fill="x", pady=(10, 5), ipady=6)

    def _browser_section(self, parent):
        radio_frame = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        radio_frame.pack(fill="x", pady=(0, 20))

        rb1 = tk.Radiobutton(
            radio_frame,
            text="📱 Mobile Mode",
            variable=self.browser_mode,
            value="mobile",
            font=("微軟正黑體", 13),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
            selectcolor=Theme.colors["BG_INPUT"],
            activebackground=Theme.colors["BG_CARD"],
            cursor=Theme.pointer_cursor(),
        )
        rb1.pack(side="left", padx=(0, 20))

        rb2 = tk.Radiobutton(
            radio_frame,
            text="💻 Desktop Mode",
            variable=self.browser_mode,
            value="normal",
            font=("微軟正黑體", 13),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
            selectcolor=Theme.colors["BG_INPUT"],
            activebackground=Theme.colors["BG_CARD"],
            cursor=Theme.pointer_cursor(),
        )
        rb2.pack(side="left")

        action_area = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        action_area.pack(fill="x")

        # 稍微調整按鈕佈局以適應窄視窗
        btn_frame = tk.Frame(action_area, bg=Theme.colors["BG_CARD"])
        btn_frame.pack(side="top", anchor="w", fill="x")

        self.start_btn = Theme.create_button(
            btn_frame,
            text="開啟模擬瀏覽器",
            command=self._open_browser_by_mode,
            bg_key="BTN_PRIMARY",
            font=("微軟正黑體", 12, "bold"),
            padx=20,
            pady=10,
        )
        self.start_btn.pack(side="left", padx=(0, 10))

        self.close_btn = Theme.create_button(
            btn_frame,
            text="關閉瀏覽器",
            command=self._close_browser,
            bg_key="BTN_DANGER",
            font=("微軟正黑體", 12),
            padx=15,
            pady=10,
        )
        self.close_btn.pack(side="left")

        self.browser_status = tk.Label(
            action_area,
            text="🦊 等待啟動中...",
            font=("微軟正黑體", 11),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        )
        self.browser_status.pack(side="left", padx=15, pady=5)

    def _recording_section(self, parent):
        row1 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row1.pack(fill="x", pady=(0, 20))

        self.select_btn = Theme.create_button(
            row1,
            text="🔍 選擇區域",
            command=self._select_region,
            bg_key="BTN_SECONDARY",
            font=("微軟正黑體", 12, "bold"),
            padx=20,
            pady=10,
        )
        self.select_btn.pack(side="left")

        self.region_badge = tk.Label(
            row1,
            text="尚未選擇",
            font=("微軟正黑體", 10, "bold"),
            fg=Theme.colors["TEXT_ON_BTN"],
            bg=Theme.colors["BG_INPUT"],
            padx=10,
            pady=8,
        )
        self.region_badge.pack(side="left", padx=15)

        row2 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row2.pack(fill="x", pady=(0, 5))

        tk.Label(
            row2,
            text="FPS:",
            font=("微軟正黑體", 12),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
        ).pack(side="left")
        self.fps_var = tk.IntVar(value=15)
        fps_spin = ttk.Spinbox(
            row2,
            from_=5,
            to=30,
            textvariable=self.fps_var,
            width=4,
            font=("微軟正黑體", 12),
        )
        fps_spin.pack(side="left", padx=5)

        tk.Label(
            row2,
            text="寬度:",
            font=("微軟正黑體", 12),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
        ).pack(side="left", padx=(15, 0))
        self.width_var = tk.IntVar(value=600)
        ttk.Spinbox(
            row2,
            from_=240,
            to=1920,
            textvariable=self.width_var,
            width=5,
            font=("Arial", 12),
        ).pack(side="left", padx=5)
        tk.Label(
            row2,
            text="px",
            font=("微軟正黑體", 12),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        ).pack(side="left")

        desc_row = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        desc_row.pack(fill="x", pady=(0, 15))
        tk.Label(
            desc_row,
            text="🔮 FPS 越高越流暢，寬度越大越清晰。",
            font=("微軟正黑體", 10),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w")

        row3 = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row3.pack(fill="x", pady=10)

        self.record_btn = Theme.create_button(
            row3,
            text="🎞️ 開始錄影",
            command=self._toggle_record,
            bg_key="BTN_SUCCESS",
            font=("微軟正黑體", 14, "bold"),
            padx=35,
            pady=15,
            state="disabled",
        )
        self.record_btn.pack(side="left")

        self.status_label = tk.Label(
            row3,
            text="準備就緒 ✨",
            font=("微軟正黑體", 12),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        )
        self.status_label.pack(side="left", padx=15)

        self.progress = ttk.Progressbar(
            parent, mode="indeterminate", style="Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x", pady=(20, 0))

    def _output_section(self, parent):
        tk.Label(
            parent,
            text="儲存位置 (自動產生檔名)：",
            font=("微軟正黑體", 13),
            fg=Theme.colors["TEXT_MAIN"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w")

        row = tk.Frame(parent, bg=Theme.colors["BG_CARD"])
        row.pack(fill="x", pady=10)

        self.save_dir_var = tk.StringVar(value=str(self.save_dir))

        self.dir_entry = tk.Entry(
            row,
            textvariable=self.save_dir_var,
            font=("Arial", 12),
            bg=Theme.colors["BG_INPUT"],
            fg=Theme.colors["TEXT_MAIN"],
            insertbackground=Theme.colors["TEXT_MAIN"],
            relief="flat",
            state="readonly",
        )
        self.dir_entry.pack(side="left", fill="x", expand=True, ipady=10)

        Theme.create_button(
            row,
            text="📂",
            command=self._change_dir,
            bg_key="BTN_SECONDARY",  # Use secondary for action
            font=("微軟正黑體", 12),
            padx=15,
            pady=10,
        ).pack(side="left", padx=(10, 0))

        tk.Label(
            parent,
            text="* 錄影結束後將自動產生檔名：DemoLink_日期_時間.gif",
            font=("微軟正黑體", 10),
            fg=Theme.colors["TEXT_SUB"],
            bg=Theme.colors["BG_CARD"],
        ).pack(anchor="w", pady=(5, 0))

    # ===== Actions =====
    def _open_browser_by_mode(self):
        mode = self.browser_mode.get()
        if mode == "mobile":
            self._open_mobile()
        else:
            self._open_normal()

    def _open_mobile(self):
        url = self.url_entry.get().strip()
        if not url or url == "https://":
            messagebox.showwarning("提醒", "請輸入網址 🥺")
            return

        def run():
            # Update local browser status only
            self.root.after(
                0,
                lambda: self.browser_status.config(
                    text="正在啟動... 🔜", fg=Theme.colors["TEXT_MAIN"]
                ),
            )
            try:
                ChromeLauncher.launch_mobile(url, self.device_var.get())
                self.root.after(
                    0,
                    lambda: self.browser_status.config(
                        text=f"🆗 {self.device_var.get()}",
                        fg=Theme.colors["BTN_SUCCESS"],
                    ),
                )
            except Exception:
                self.root.after(
                    0,
                    lambda: self.browser_status.config(
                        text="啟動失敗 😭", fg=Theme.colors["BTN_DANGER"]
                    ),
                )
                self.root.after(0, lambda: messagebox.showerror("錯誤", str(e)))

        threading.Thread(target=run, daemon=True).start()

    def _open_normal(self):
        url = self.url_entry.get().strip()
        if not url or url == "https://":
            messagebox.showwarning("提醒", "請輸入網址 🥺")
            return

        def run():
            # Update local browser status only
            self.root.after(
                0,
                lambda: self.browser_status.config(
                    text="正在啟動... 🔜", fg=Theme.colors["TEXT_MAIN"]
                ),
            )
            try:
                ChromeLauncher.launch_normal(url)
                self.root.after(
                    0,
                    lambda: self.browser_status.config(
                        text="🆗 電腦模式", fg=Theme.colors["BTN_SUCCESS"]
                    ),
                )
            except Exception:
                self.root.after(
                    0,
                    lambda: self.browser_status.config(
                        text="啟動失敗 😭", fg=Theme.colors["BTN_DANGER"]
                    ),
                )
                self.root.after(0, lambda: messagebox.showerror("錯誤", str(e)))

        threading.Thread(target=run, daemon=True).start()

    def _close_browser(self):
        ChromeLauncher.close()
        self.browser_status.config(text="💤 已關閉", fg=Theme.colors["TEXT_SUB"])

    def _select_region(self):
        try:
            selector = RegionSelector()
            monitor = selector.select_monitor(self.root)
            if not monitor:
                return

            self.root.withdraw()
            self.root.update()
            time.sleep(0.5)

            self.region = selector.select(monitor)

            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()

            if self.region:
                # 更新標籤樣式
                self.region_badge.config(
                    text=f"{self.region['width']} × {self.region['height']}",
                    bg=Theme.colors["BADGE_BG"],
                    fg=Theme.colors["TEXT_ON_BTN"],
                )
                self.record_btn.config(state="normal")
                self._set_status("準備錄影 ✨")
        except Exception as e:
            self.root.deiconify()
            messagebox.showerror("錯誤", str(e))

    def _toggle_record(self):
        if self.recorder is None:
            self._start_record()
        else:
            self._stop_record()

    def _start_record(self):
        if not self.region:
            return
        self.recorder = ScreenRecorder(self.region, self.fps_var.get())
        self.recorder.start()
        # Update record button color
        self.record_btn.config(text="⏹ 停止錄影", bg=Theme.colors["BTN_DANGER"])
        self._set_status("🎥 正在錄影中...")
        self.progress.start()
        self.select_btn.config(state="disabled")

    def _stop_record(self):
        self._set_status("☕ 正在製作 GIF (請稍候)...")
        self.record_btn.config(state="disabled")

        def convert():
            frames = self.recorder.stop()
            if frames:
                filename = f"DemoLink_{datetime.now().strftime('%Y%m%d_%H%M%S')}.gif"
                path = str(self.save_dir / filename)

                try:
                    GifConverter.convert(
                        frames, path, self.fps_var.get(), self.width_var.get()
                    )
                    size = os.path.getsize(path) / 1024 / 1024
                    self.root.after(0, lambda: self._done(path, len(frames), size))
                except Exception:
                    self.root.after(0, lambda: self._error(str(e)))
            else:
                self.root.after(0, lambda: self._error("沒有錄到畫面 😱"))

        threading.Thread(target=convert, daemon=True).start()

    def _done(self, path, frames, size):
        self.progress.stop()
        self.recorder = None

        self._set_status(f"🎊 完成! 檔案大小: {size:.2f}MB")
        self.record_btn.config(
            text="🎞️ 開始錄影", bg=Theme.colors["BTN_SUCCESS"], state="normal"
        )
        self.select_btn.config(state="normal")
        messagebox.showinfo(
            "好耶 ✨", f"GIF 製作成功！\n\n📁 {path}\n 💌 {frames} 幀, {size:.2f} MB"
        )

    def _error(self, msg):
        self.progress.stop()
        self.recorder = None
        self._set_status("失敗了 😭")
        self.record_btn.config(
            text="🎞️ 開始錄影", bg=Theme.colors["BTN_SUCCESS"], state="normal"
        )
        self.select_btn.config(state="normal")
        messagebox.showerror("錯誤", msg)

    def _change_dir(self):
        directory = filedialog.askdirectory(initialdir=self.save_dir)
        if directory:
            self.save_dir = Path(directory)
            self.save_dir_var.set(str(self.save_dir))

    def _set_status(self, text):
        self.root.after(0, lambda: self.status_label.config(text=text))

    def _on_close(self):
        ChromeLauncher.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
