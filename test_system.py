#!/usr/bin/env python3
"""
MemoryBrain 系统测试脚本
验证模块化重构后的系统功能
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")

    try:
        # 测试核心模块
        from core import MemoryBrain, DiscreteMemory, KnowledgeCluster, ContextualMemory
        print("✅ 核心模块导入成功")

        # 测试存储模块
        from storage import DatabaseManager, MemoryCompressor
        print("✅ 存储模块导入成功")

        # 测试处理模块
        from processing import MemoryEmbedder, HybridRetriever, KnowledgeEvolver, ContextBuilder
        print("✅ 处理模块导入成功")

        # 测试接口模块
        from interfaces import CLIInterface, IngestionInterface
        print("✅ 接口模块导入成功")

        # 测试工具模块
        from utils import AsyncProcessor, PerformanceMonitor, ConfigManager, DataValidator, BackupManager, Logger
        print("✅ 工具模块导入成功")

        return True

    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_memory_brain_initialization():
    """测试MemoryBrain初始化"""
    print("\n🧠 测试MemoryBrain初始化...")

    try:
        from core import MemoryBrain

        # 使用内存数据库进行测试
        brain = MemoryBrain(":memory:")
        print("✅ MemoryBrain初始化成功")

        # 检查组件是否正确初始化
        assert hasattr(brain, 'database')
        assert hasattr(brain, 'compressor')
        assert hasattr(brain, 'embedder')
        assert hasattr(brain, 'retriever')
        assert hasattr(brain, 'evolver')
        assert hasattr(brain, 'context_builder')
        print("✅ 所有组件正确初始化")

        return True

    except Exception as e:
        print(f"❌ MemoryBrain初始化失败: {e}")
        return False

def test_memory_ingestion():
    """测试记忆摄入功能"""
    print("\n💾 测试记忆摄入...")

    try:
        from core import MemoryBrain

        brain = MemoryBrain(":memory:")

        # 测试记忆摄入
        test_content = """
        User: 什么是人工智能？
        Assistant: 人工智能是模拟人类智能行为的技术，包括学习、推理、感知、语言理解等能力。
        """

        metadata = {
            'platform': 'test-model',
            'importance': 'high',
            'tags': ['AI', '学习']
        }

        memory_id = brain.ingest_conversation(test_content, metadata)
        print(f"✅ 记忆摄入成功，ID: {memory_id}")

        # 验证记忆已保存
        assert len(brain.discrete_memories) == 1
        assert memory_id in brain.discrete_memories
        print("✅ 记忆正确保存到内存")

        return True

    except Exception as e:
        print(f"❌ 记忆摄入测试失败: {e}")
        return False

def test_memory_search():
    """测试记忆搜索功能"""
    print("\n🔍 测试记忆搜索...")

    try:
        from core import MemoryBrain

        brain = MemoryBrain(":memory:")

        # 添加测试记忆
        test_memories = [
            ("人工智能是模拟人类智能的技术", {'topic': 'AI'}),
            ("机器学习是人工智能的重要分支", {'topic': 'ML'}),
            ("深度学习使用神经网络进行学习", {'topic': 'DL'})
        ]

        for content, metadata in test_memories:
            brain.ingest_conversation(content, metadata)

        # 测试搜索
        results = brain.search_memories("人工智能", top_k=5)
        print(f"✅ 搜索成功，找到 {len(results)} 个结果")

        # 验证结果
        assert len(results) > 0
        assert all(hasattr(result, 'relevance_score') for result in results)
        print("✅ 搜索结果格式正确")

        return True

    except Exception as e:
        print(f"❌ 记忆搜索测试失败: {e}")
        return False

def test_knowledge_evolution():
    """测试知识进化功能"""
    print("\n🧬 测试知识进化...")

    try:
        from core import MemoryBrain

        brain = MemoryBrain(":memory:")

        # 添加相关记忆以触发知识进化
        ai_memories = [
            "人工智能是计算机科学的一个分支",
            "机器学习让计算机能够从数据中学习",
            "深度学习是机器学习的一个子领域",
            "神经网络模仿人脑的结构和功能"
        ]

        for content in ai_memories:
            brain.ingest_conversation(content, {'topic': 'AI'})

        # 等待知识进化完成
        import time
        time.sleep(3)

        # 检查是否生成了知识聚类
        initial_clusters = len(brain.knowledge_clusters)
        print(f"✅ 知识聚类数量: {initial_clusters}")

        # 检查是否生成了情境记忆
        initial_contexts = len(brain.contextual_memories)
        print(f"✅ 情境记忆数量: {initial_contexts}")

        return True

    except Exception as e:
        print(f"❌ 知识进化测试失败: {e}")
        return False

def test_data_export():
    """测试数据导出功能"""
    print("\n📤 测试数据导出...")

    try:
        from core import MemoryBrain

        brain = MemoryBrain(":memory:")

        # 添加测试数据
        brain.ingest_conversation("测试记忆内容", {'test': True})

        # 测试JSON导出
        json_export = brain.export_memories("json")
        assert isinstance(json_export, str)
        assert "测试记忆内容" in json_export
        print("✅ JSON导出成功")

        # 测试Markdown导出
        md_export = brain.export_memories("markdown")
        assert isinstance(md_export, str)
        assert "测试记忆内容" in md_export
        print("✅ Markdown导出成功")

        return True

    except Exception as e:
        print(f"❌ 数据导出测试失败: {e}")
        return False

def test_statistics():
    """测试统计功能"""
    print("\n📊 测试统计功能...")

    try:
        from core import MemoryBrain

        brain = MemoryBrain(":memory:")

        # 添加测试数据
        brain.ingest_conversation("测试记忆1", {'test': True})
        brain.ingest_conversation("测试记忆2", {'test': True})

        # 获取统计信息
        stats = brain.get_statistics()

        # 验证统计信息
        assert 'discrete_memories' in stats
        assert 'knowledge_clusters' in stats
        assert 'contextual_memories' in stats
        assert stats['discrete_memories'] == 2
        print("✅ 统计信息正确")

        return True

    except Exception as e:
        print(f"❌ 统计功能测试失败: {e}")
        return False

def run_all_tests():
    """运行所有测试"""
    print("🧪 MemoryBrain 系统测试")
    print("=" * 50)

    tests = [
        test_imports,
        test_memory_brain_initialization,
        test_memory_ingestion,
        test_memory_search,
        test_knowledge_evolution,
        test_data_export,
        test_statistics
    ]

    passed = 0
    total = len(tests)

    for test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ 测试 {test_func.__name__} 异常: {e}")

    print("\n" + "=" * 50)
    print(f"🧪 测试结果: {passed}/{total} 通过")

    if passed == total:
        print("🎉 所有测试通过！系统工作正常。")
        return True
    else:
        print("⚠️  部分测试失败，请检查系统配置。")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)