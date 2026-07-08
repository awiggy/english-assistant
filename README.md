# 英语助手

桌面英语学习工具，选中英文自动翻译。两种形态可选：

- **浮动翻译窗** — 选中英文按 `Ctrl+Shift+E`，弹窗显示翻译
- **桌面宠物** — 常驻桌面右下角，选中英文自动弹出翻译气泡

## 安装

```bash
pip install -r requirements.txt
```

> `keyboard` 在 Windows 上可能需要管理员权限。如果热键不生效，以管理员身份运行终端。

## 配置 API Key

本项目需要 DeepSeek API key。免费注册即可获取：

1. 打开 https://platform.deepseek.com/api_keys
2. 注册/登录，点击"创建 API key"
3. 复制 key

然后在项目根目录创建 `.env` 文件：

```bash
# 方式一：复制模板
copy .env.example .env

# 方式二：直接创建
echo DEEPSEEK_API_KEY=sk-你的key > .env
```

用文本编辑器打开 `.env`，把 `your_deepseek_api_key_here` 替换为你的真实 key：

```
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> 也可以设置系统环境变量 `DEEPSEEK_API_KEY`，效果相同，优先级高于 `.env`。

## 运行

### 桌面宠物（推荐）

```bash
python pet/pet_tk.py
```

或者双击项目根目录的 `run_pet.pyw`（无命令行窗口）。

### 桌面宠物（pywebview 版）

```bash
python pet/pet_server.py
```

> 此版本基于 pywebview，窗口更美观，但首次运行需下载 webview 运行时（~50MB）。

### 浮动翻译窗

```bash
python float_server.py
```

启动后：
- **选中英文** → 按 `Ctrl+Shift+E` → 浏览器弹窗显示翻译
- **无选中** → 按 `Ctrl+Shift+E` → 进入口语对话模式

## 桌面快捷方式（Windows）

1. 右键 `run_pet.pyw` → 发送到 → 桌面快捷方式
2. 在桌面上右键快捷方式 → 属性 → 更改图标（可选）
3. 双击即可启动

## 启动失败？

- **提示 "DEEPSEEK_API_KEY 未设置"** → 检查 `.env` 是否创建且内容正确
- **热键无效** → 以管理员身份运行终端
- **pywebview 报错** → 换用 `pet_tk.py`（tkinter 版，无需 pywebview）
- **翻译无反应** → 检查网络和 API key 是否有效

## 三个入口对比

| 文件 | 形态 | 额外依赖 | 占用 |
|------|------|---------|------|
| `pet/pet_tk.py` | 桌面悬浮宠物 | 无（tkinter 系统自带） | 极小 |
| `pet/pet_server.py` | 桌面悬浮宠物 | pywebview | ~50MB |
| `float_server.py` | 浏览器弹窗 | keyboard | 无 |
