"""一键启动桌面英语宠物（双击运行）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "pet"))
os.chdir(HERE)
exec(open(os.path.join(HERE, "pet", "pet_tk.py"), encoding="utf-8").read())
