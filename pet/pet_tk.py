"""Desk Pet — tkinter floater on Windows desktop.
No PySide6. No pywebview. Just a round widget always on top.
"""
import tkinter as tk
import threading, json, urllib.request, time, math, random, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DEEPSEEK_API_KEY

API_URL = "https://api.deepseek.com/v1/chat/completions"


class DeskPet:
    def __init__(self):
        self.win = tk.Tk()
        self.win.overrideredirect(True)
        self.win.attributes('-topmost', True)
        self.win.attributes('-transparentcolor', '#010101')
        self.win.configure(bg='#010101')
        self.win.geometry("+%d+%d" % (
            self.win.winfo_screenwidth() - 100,
            self.win.winfo_screenheight() - 160,
        ))

        # Canvas
        self.cv = tk.Canvas(self.win, width=72, height=72, bg='#010101', highlightthickness=0)
        self.cv.pack()

        # Pet body
        self.body = self.cv.create_oval(8, 10, 64, 66, fill='#8b8cfc', outline='')
        self.eyeL = self.cv.create_oval(24, 24, 32, 32, fill='white', outline='')
        self.eyeR = self.cv.create_oval(40, 24, 48, 32, fill='white', outline='')
        self.pupL = self.cv.create_oval(26, 26, 30, 30, fill='#1a1b1e', outline='')
        self.pupR = self.cv.create_oval(42, 26, 46, 30, fill='#1a1b1e', outline='')
        self.mouth = self.cv.create_arc(32, 34, 40, 42, start=0, extent=-180, style=tk.ARC, outline='white', width=2)

        # Bubble window (hidden by default)
        self.bubble_win = None

        # Clipboard polling
        self._last_text = ""
        self._poll_clipboard()

        # Drag
        self._drag_x = 0
        self._drag_y = 0
        self.win.bind("<Button-1>", self._drag_start)
        self.win.bind("<B1-Motion>", self._drag_move)
        # Right-click to close
        self.win.bind("<Button-3>", lambda e: self.win.destroy())

        self.win.mainloop()

    def _drag_start(self, e):
        self._drag_x = e.x
        self._drag_y = e.y

    def _drag_move(self, e):
        x = self.win.winfo_x() + e.x - self._drag_x
        y = self.win.winfo_y() + e.y - self._drag_y
        self.win.geometry("+%d+%d" % (x, y))

    def _poll_clipboard(self):
        """Check clipboard every 2 seconds for English text."""
        try:
            import pyperclip
            text = pyperclip.paste()
            if text and text != self._last_text and len(text.strip()) > 3:
                if any('a' <= c.lower() <= 'z' for c in text):
                    self._last_text = text
                    threading.Thread(target=self._translate, args=(text.strip(),), daemon=True).start()
        except:
            pass
        self.win.after(2000, self._poll_clipboard)

    def _translate(self, text):
        """Call DeepSeek, show bubble."""
        self._set_alert(True)
        result = self._call_api(text)
        self._show_bubble(result[:200] if result else "翻译失败...")
        self._set_alert(False)

    def _call_api(self, text):
        try:
            data = json.dumps({
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "你是简洁的英语老师。用中文解释这段英文：1.翻译 2.要点。50字内。"},
                    {"role": "user", "content": text[:2000]},
                ],
                "max_tokens": 150, "temperature": 0.7,
            }).encode()
            req = urllib.request.Request(API_URL, data=data)
            req.add_header("Content-Type", "application/json")
            req.add_header("Authorization", "Bearer " + DEEPSEEK_API_KEY)
            with urllib.request.urlopen(req, timeout=10) as resp:
                return json.loads(resp.read())["choices"][0]["message"]["content"]
        except Exception as e:
            return f"唔... {e}"

    def _set_alert(self, on):
        color = '#f59e0b' if on else '#8b8cfc'
        self.cv.itemconfig(self.body, fill=color)
        if on:
            self.cv.coords(self.mouth, 32, 34, 40, 46)
            self.cv.itemconfig(self.mouth, start=0, extent=359)
        else:
            self.cv.coords(self.mouth, 32, 34, 40, 42)
            self.cv.itemconfig(self.mouth, start=0, extent=-180)

    def _show_bubble(self, text):
        """Show a speech bubble floating above the pet."""
        if self.bubble_win:
            try:
                self.bubble_win.destroy()
            except:
                pass

        bw = tk.Toplevel(self.win)
        bw.overrideredirect(True)
        bw.attributes('-topmost', True)
        bw.attributes('-transparentcolor', '#010102')
        bw.configure(bg='#010102')

        x = self.win.winfo_x() - 150
        y = self.win.winfo_y() - 100
        bw.geometry("+%d+%d" % (x, y))

        lbl = tk.Label(bw, text=text, bg='#1e1f2b', fg='#c1c2c5',
                       font=("Microsoft YaHei", 10), wraplength=240,
                       justify=tk.LEFT, padx=10, pady=8)
        lbl.pack()

        self.bubble_win = bw
        bw.after(8000, lambda: self._dismiss_bubble(bw))

    def _dismiss_bubble(self, bw):
        try:
            bw.destroy()
        except:
            pass
        self.bubble_win = None


if __name__ == "__main__":
    DeskPet()
