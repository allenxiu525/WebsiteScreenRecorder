# 🌸 Website Screen Recorder

**Website Screen Recorder** is a cute, user-friendly desktop application designed to record screen interactions—specifically mobile web emulations—and save them as lightweight GIF animations. It is perfect for developers, designers, and PMs who need to create quick demos of mobile web experiences.

## ✨ Features

*   **Mobile Emulation Launcher**: Automatically launches Google Chrome in mobile emulation mode (e.g., iPhone 14, Samsung Galaxy) or standard desktop mode.
*   **Region Recording**: Easily select a specific area of your screen to record.
*   **GIF Export**: Automatically converts recordings into high-quality GIFs.
*   **Cute UI**: A clean, pink-themed interface built with Python `tkinter` and `customtkinter`.
*   **Cross-Platform**: Works on Windows and macOS.

---

## 🛠️ Prerequisites & Installation

### 1. Install Python
Ensure you have **Python 3.8+** installed.
*   [Download Python](https://www.python.org/downloads/)

### 2. Install Google Chrome
The application uses Selenium to control Google Chrome. Make sure you have the latest version of the Chrome browser installed.

### 3. Install Dependencies
Open your terminal or command prompt and run the following command to install the required Python libraries:

```bash
pip install selenium webdriver-manager pillow mss numpy customtkinter
```

**Note for macOS Users:**
If you encounter issues with `tkinter`, you may need to install it explicitly (though it is usually included with Python):
```bash
brew install python-tk
```

---

## 🚀 How to Run

To run the application from the source code:

1.  Navigate to the directory containing `website_screen_recorder.py`.
2.  Run the script:

```bash
python website_screen_recorder.py
```
*(On some systems, you may need to use `python3 website_screen_recorder.py`)*

---

## 📖 Usage Guide

### General Workflow
1.  **URL Setup**: Enter the target URL in the "Target URL" field.
2.  **Device Selection**: Choose a device profile (e.g., iPhone 14 Pro Max) from the dropdown.
3.  **Browser Mode**:
    *   **Mobile Mode**: Simulates a mobile device with touch events.
    *   **Desktop Mode**: Opens a standard desktop browser window.
4.  **Launch Browser**: Click **"Open Browser"** to start the Chrome instance.
5.  **Select Region**:
    *   Click **"Select Region"**.
    *   The screen will dim slightly. Click and drag to draw a box around the area you want to record (usually the Chrome window).
    *   Press `ESC` if you wish to cancel selection.
6.  **Record**:
    *   Adjust **FPS** (Frames Per Second) and **Width** (Output width of the GIF) if desired.
    *   Click **"Start Recording"**.
    *   A 3-second countdown will begin. Perform your actions in the browser.
    *   Click **"Stop Recording"** when finished.
7.  **Save**: The application will process the frames and save the GIF to your Desktop (or selected folder).

### 🪟 Windows Users
*   **Shortcuts**: You can use `F12` inside the Chrome window to inspect elements if needed.
*   **Display Scaling**: If you have high DPI settings (e.g., 150% text size), ensure the region selection matches visually. The app uses `mss` which handles multi-monitor setups well, but verify the recording once to ensure alignment.

### 🍎 macOS Users
**Critical Permission Step**:
macOS requires explicit permission for applications to record the screen.
1.  When you first run the app and try to record, macOS might prompt you to allow **Terminal** (or your IDE/Python) to record the screen.
2.  Go to **System Settings** > **Privacy & Security** > **Screen Recording**.
3.  Enable the toggle for your Terminal app (e.g., iTerm, Terminal) or Python.
4.  **Restart the application** for changes to take effect.

---

## 📦 Building & Deployment

To package the application as a standalone executable (`.exe` for Windows or `.app` for macOS) so users don't need to install Python, use **PyInstaller**.

### 1. Install PyInstaller

```bash
pip install pyinstaller
```

### 2. Build for Windows

Run the following command in your terminal:

```bash
pyinstaller --noconfirm --onefile --windowed --name "WebsiteScreenRecorder" website_screen_recorder.py
```

*   `--onefile`: Bundles everything into a single `.exe` file.
*   `--windowed`: Hides the command prompt window when running the app.

The output executable will be in the `dist/` folder.

### 3. Build for macOS

Run the following command:

```bash
pyinstaller --noconfirm --onefile --windowed --name "WebsiteScreenRecorder" website_screen_recorder.py
```

The output will be in the `dist/` folder.

**Note on macOS Distribution:**
If you send the `.app` or executable to another Mac user, they might see a warning that the developer is unidentified. They can bypass this by:
1.  Right-clicking the app.
2.  Holding the `Control` key and clicking **Open**.
3.  Clicking **Open** in the dialog box.

---

## 🧪 Testing

Since this is a GUI application involving screen recording and browser automation, automated unit testing is limited. Manual testing is recommended:

1.  **Launch Test**: Verify the app opens without errors.
2.  **Browser Test**: Ensure Chrome opens with the correct mobile dimensions when "Mobile Mode" is selected.
3.  **Recording Test**:
    *   Select a region.
    *   Record for 5 seconds.
    *   Verify the generated GIF exists in the saved directory.
    *   Check the GIF for playback speed and colors.
4.  **Monitor Test**: If you have multiple monitors, test selecting a region on the secondary monitor.

---

## 📝 Author

**Hsiuchu Liu**

---
