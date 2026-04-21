#!/usr/bin/env python3
"""
MemoryBrain 硬件接口 - 一键式记忆摄入界面
极简设计：粘贴对话 → 自动转换 → 保存记忆

重构版本：基于新的模块化架构
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from interfaces.gui import main as gui_main


def main():
    """主入口函数"""
    try:
        gui_main()
    except Exception as e:
        print(f"❌ GUI启动失败: {e}")
        print("尝试启动命令行模式...")

        try:
            from interfaces.cli import main as cli_main
            cli_main()
        except Exception as cli_error:
            print(f"❌ 命令行模式也失败了: {cli_error}")
            sys.exit(1)


if __name__ == "__main__":
    main()