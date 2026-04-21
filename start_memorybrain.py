#!/usr/bin/env python3
"""
MemoryBrain 启动脚本
统一的系统入口点 - 模块化重构版本
"""

import sys
import argparse
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))


def start_gui_mode():
    """启动图形界面模式"""
    from interfaces.gui import main as gui_main
    gui_main()


def start_cli_mode():
    """启动命令行模式"""
    from interfaces.cli import main as cli_main
    cli_main()


def show_info():
    """显示系统信息"""
    from core import MemoryBrain

    print("🧠 MemoryBrain 移动外置记忆大脑系统")
    print("=" * 50)
    print("基于三层时序记忆架构的智能知识管理系统")
    print("模块化重构版本 v2.0")
    print("\n核心特性:")
    print("  ✓ 模块化架构设计")
    print("  ✓ 增强的NLP处理能力")
    print("  ✓ 异步性能优化")
    print("  ✓ 混合检索策略")
    print("  ✓ 智能知识进化")
    print("  ✓ 自动备份机制")
    print("\n使用方式:")
    print("  --gui     : 启动图形界面")
    print("  --cli     : 启动命令行界面")
    print("  --info    : 显示系统信息")
    print("  无参数    : 默认启动图形界面")


def main():
    """主入口函数"""
    parser = argparse.ArgumentParser(description='MemoryBrain 启动脚本')
    parser.add_argument('--gui', action='store_true', help='启动图形界面模式')
    parser.add_argument('--cli', action='store_true', help='启动命令行模式')
    parser.add_argument('--info', action='store_true', help='显示系统信息')
    parser.add_argument('--storage', default='./memorybrain_data', help='数据存储路径')

    args = parser.parse_args()

    try:
        if args.info:
            show_info()
        elif args.cli:
            start_cli_mode()
        elif args.gui or not any(vars(args).values()):  # 默认启动GUI
            start_gui_mode()
        else:
            show_info()

    except KeyboardInterrupt:
        print("\n👋 再见！")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()