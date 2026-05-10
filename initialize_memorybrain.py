#!/usr/bin/env python3
"""
MemoryBrain初始化脚本
确保MemoryBrain核心系统正确初始化并准备好为Web界面服务
"""

import sys
import os
from pathlib import Path

def initialize_memorybrain():
    """初始化MemoryBrain系统"""
    print("🧠 正在初始化MemoryBrain系统...")

    # 检查必要的依赖
    required_packages = [
        'flask',
        'flask_cors',
        'spacy',
        'sentence_transformers',
        'faiss',
        'sklearn',
        'networkx',
        'numpy'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")

    if missing_packages:
        print(f"\n❌ 缺少必要的依赖: {', '.join(missing_packages)}")
        print("请运行: pip install -r requirements.txt")
        return False

    # 检查spaCy模型
    try:
        import spacy
        try:
            spacy.load('en_core_web_sm')
            print("✅ spaCy英文模型已安装")
        except OSError:
            print("⚠️  spaCy英文模型未安装，将使用简单分词")
            print("如需完整NLP功能，请运行: python -m spacy download en_core_web_sm")
    except ImportError:
        print("❌ spaCy未安装")

    # 创建必要的目录
    data_dir = Path("./memorybrain_data")
    if not data_dir.exists():
        data_dir.mkdir(exist_ok=True)
        print(f"✅ 创建数据目录: {data_dir}")

    # 测试MemoryBrain桥接器
    try:
        from web3d.memorybrain_bridge import get_memorybrain_bridge
        bridge = get_memorybrain_bridge()

        if bridge.is_initialized:
            print("✅ MemoryBrain桥接器初始化成功")

            # 测试基本功能
            stats = bridge.get_statistics()
            print(f"📊 当前记忆数量: {stats.get('total_memories', 0)}")
            print(f"📊 当前主题数量: {stats.get('total_themes', 0)}")

        else:
            print("⚠️  MemoryBrain桥接器初始化失败，将使用备用模式")

    except Exception as e:
        print(f"❌ MemoryBrain桥接器测试失败: {e}")
        print("将使用备用模式运行")

    print("\n🎉 MemoryBrain初始化完成！")
    print("🌐 现在可以启动Web界面: python web.py")
    return True

if __name__ == "__main__":
    success = initialize_memorybrain()
    sys.exit(0 if success else 1)