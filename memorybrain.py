#!/usr/bin/env python3
"""
MemoryBrain - 移动外置记忆大脑系统
基于三层时序记忆架构的用户数据主权记忆管理系统

重构版本：模块化架构，增强的NLP处理，异步性能优化
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from interfaces.cli import CLIInterface


def main():
    """主入口函数"""
    try:
        # 初始化CLI接口
        cli = CLIInterface()
        cli.run()
    except KeyboardInterrupt:
        print("\n👋 再见！")
    except Exception as e:
        print(f"❌ 程序启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()