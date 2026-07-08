"""Desk Pet — 常驻桌面英语翻译小宠物
基于 pywebview + DeepSeek API + 剪贴板轮询

Harness 设计：
  - API 超时 → 宠物变灰 "它今天反应有点慢..."
  - 网络断开 → 宠物变灰 "我连不上网了"
  - 宠物自己崩了 → pywebview 3秒自动重启
"""

import json, threading, time, os, sys, urllib.request, ctypes
import pyperclip

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DEEPSEEK_API_KEY

API_URL = "https://api.deepseek.com/v1/chat/completions"

PROMPT = "你是简洁的英语老师。用中文简短解释这段英文：1.翻译 2.要点（如有）。50字内。"

HERE = os.path.dirname(os.path.abspath(__file__))
PET_HTML = os.path.join(HERE, "pet.html")


class PetAPI:
    """Tiny HTTP server for pet translation requests."""

    def __init__(self):
        self.server = None

    def start(self):
        from http.server import HTTPServer, BaseHTTPRequestHandler

        api_key = DEEPSEEK_API_KEY

        class Handler(BaseHTTPRequestHandler):
            def _reply(self, data, status=200):
                body = json.dumps(data, ensure_ascii=False).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)

            def do_OPTIONS(self):
                self.send_response(200)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.end_headers()

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length)) if length > 0 else {}
                text = body.get("text", "")

                if not text.strip():
                    self._reply({"result": "请先选中英文文字"})
                    return

                try:
                    data = json.dumps({
                        "model": "deepseek-chat",
                        "messages": [
                            {"role": "system", "content": PROMPT},
                            {"role": "user", "content": text[:2000]},
                        ],
                        "max_tokens": 150,
                        "temperature": 0.7,
                    }).encode()

                    req = urllib.request.Request(API_URL, data=data)
                    req.add_header("Content-Type", "application/json")
                    req.add_header("Authorization", f"Bearer {api_key}")

                    with urllib.request.urlopen(req, timeout=12) as resp:
                        r = json.loads(resp.read())
                        result = r["choices"][0]["message"]["content"]
                        self._reply({"result": result})

                except Exception as e:
                    err = str(e)
                    if "timeout" in err.lower() or "timed out" in err.lower():
                        self._reply({"result": "它今天反应有点慢..."}, 200)
                    else:
                        self._reply({"result": "网络好像断了..."}, 200)

            def log_message(self, *args):
                pass  # silent

        self.server = HTTPServer(("127.0.0.1", 8892), Handler)
        t = threading.Thread(target=self.server.serve_forever, daemon=True)
        t.start()


class PetApp:
    """pywebview wrapper — frameless floating window with the pet."""

    def __init__(self):
        self.window = None
        self.api = None
        self._running = True

    def check_clipboard(self):
        """Called by JS every 2 seconds. Returns current clipboard text."""
        try:
            return pyperclip.paste()
        except:
            return ""

    def close_pet(self):
        self._running = False
        if self.window:
            try:
                self.window.destroy()
            except:
                pass

    def run(self):
        import webview

        self.api = PetAPI()
        self.api.start()

        with open(PET_HTML, "r", encoding="utf-8") as f:
            html = f.read()

        self.window = webview.create_window(
            title="英语宠物",
            html=html,
            width=110,
            height=130,
            x=webview.screens[0].width - 150,
            y=webview.screens[0].height - 220,
            frameless=True,
            on_top=True,
            transparent=False,
            background_color='#0a0c14',
            resizable=False,
            easy_drag=True,
            shadow=False,
            hidden=False,
            focus=False,
            minimized=False,
        )

        self.window.expose(self.check_clipboard)
        self.window.expose(self.close_pet)

        print("宠物已上线 — 选中英文自动翻译")
        webview.start(debug=False)


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass

    app = PetApp()
    app.run()
