#!/usr/bin/env python3
"""
MemoryBrain 3D 演示启动脚本
创意艺术风格的3D记忆网络可视化
"""

import os
import sys
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 设置环境变量
os.environ['FLASK_ENV'] = 'development'

try:
    from web3d.app import app
    print("🧠 MemoryBrain 3D Demo Starting...")
    print("🎨 Creative Artistic Style Interface")
    print("🌐 Access http://localhost:8090 for 3D Memory Network")
    print("🎮 Mouse drag, zoom, and node interaction supported")
    print("📁 Upload PDF/MD/TXT documents to add to memory network")
    print("\nKeyboard Shortcuts:")
    print("  ESC - Close all panels")
    print("  F - Fullscreen mode")
    print("  S - Focus search box")
    print("  T - Timeline view")
    print("  N - Network view")
    print("  1-9 - Switch to corresponding theme")
    print("\nPress Ctrl+C to stop service")

    # 运行Flask应用
    app.run(debug=True, host='0.0.0.0', port=8090)

except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print("请确保已安装所有依赖:")
    print("pip install flask flask-cors")

except Exception as e:
    print(f"❌ 启动失败: {e}")
    import traceback
    traceback.print_exc()