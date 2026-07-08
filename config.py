"""Load DeepSeek API key from environment or .env file."""
import os

_ROOT = os.path.dirname(os.path.abspath(__file__))
_ENV_PATH = os.path.join(_ROOT, ".env")

if os.path.exists(_ENV_PATH):
    with open(_ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                k = k.strip()
                if k not in os.environ:
                    os.environ[k] = v.strip().strip('"').strip("'")

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "").strip()
if not DEEPSEEK_API_KEY:
    raise RuntimeError(
        "DEEPSEEK_API_KEY 未设置。\n"
        "请复制 .env.example 为 .env，然后填入你的 DeepSeek API key。\n"
        "获取 key: https://platform.deepseek.com/api_keys\n"
        "Copy .env.example to .env and add your DeepSeek API key."
    )
