#!/usr/bin/env python3
"""
MindDisk Engine
MindDisk核心引擎 - 集成所有组件提供统一接口
"""

import asyncio
import time
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime

from MindDisk.config.config_manager import ConfigManager
from MindDisk.db.database_manager import DatabaseManager, StorageConfig
from MindDisk.index.vector_store import VectorStore
from MindDisk.memory.templates.memory_template import TemplateFactory

from core.data_models import DiscreteMemory, KnowledgeCluster, ContextualMemory, SearchResult
from processing.embedding import MemoryEmbedder
from processing.knowledge_evolution import KnowledgeEvolver
from processing.context_builder import ContextBuilder


class MindDiskEngine:
    """MindDisk核心引擎"""

    def __init__(self, storage_path: Union[str, Path] = None):
        self.storage_path = Path(storage_path) if storage_path else Path("MindDisk")
        self.storage_path.mkdir(exist_ok=True, parents=True)

        print("🧠 正在初始化MindDisk引擎...")

        # 初始化配置管理器
        self.config_manager = ConfigManager(self.storage_path / "config")

        # 初始化存储配置
        storage_config = StorageConfig(self.storage_path)
        self.db_manager = DatabaseManager(storage_config)

        # 初始化向量存储
        self.vector_store = VectorStore(self.storage_path / "index")

        # 初始化处理组件
        self.embedder = MemoryEmbedder(self.config_manager.processing.embedding_model)
        self.evolver = KnowledgeEvolver(self.config_manager.processing.nlp_model)
        self.context_builder = ContextBuilder()

        # 性能监控
        self.performance_stats = {
            'total_ingestions': 0,
            'total_searches': 0,
            'avg_ingestion_time': 0,
            'avg_search_time': 0,
            'last_evolution': None
        }

        print("✅ MindDisk引擎初始化完成")

    def ingest_memory(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """摄入新的记忆（同步接口）"""
        if metadata is None:
            metadata = {}

        # 添加时间戳
        now = datetime.now()
        if 'event_time' not in metadata:
            metadata['event_time'] = now.isoformat()

        # 创建记忆对象
        memory = DiscreteMemory(
            content=content,
            metadata=metadata,
            event_time=now,
            ingestion_time=now
        )

        # 生成向量
        memory.vector = self.embedder.encode_text(content)

        # 保存到数据库
        self.db_manager.save_discrete_memory(memory)

        # 添加到向量索引
        self.vector_store.add_memory(memory)

        # 更新性能统计
        self.performance_stats['total_ingestions'] += 1

        print(f"✅ 记忆已摄入: {memory.id[:8]}")
        return memory.id

    async def ingest_memory_async(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """异步摄入记忆"""
        start_time = time.time()

        if metadata is None:
            metadata = {}

        # 添加时间戳
        now = datetime.now()
        if 'event_time' not in metadata:
            metadata['event_time'] = now.isoformat()

        # 创建记忆对象
        memory = DiscreteMemory(
            content=content,
            metadata=metadata,
            event_time=now,
            ingestion_time=now
        )

        # 异步生成向量
        memory.vector = await self.embedder.encode_text_async(content)

        # 保存到数据库
        self.db_manager.save_discrete_memory(memory)

        # 异步添加到向量索引
        await asyncio.get_event_loop().run_in_executor(
            None, self.vector_store.add_memory, memory
        )

        # 触发知识进化（异步）
        asyncio.create_task(self._trigger_knowledge_evolution())

        # 更新性能统计
        ingestion_time = time.time() - start_time
        self.performance_stats['total_ingestions'] += 1
        self.performance_stats['avg_ingestion_time'] = (
            self.performance_stats['avg_ingestion_time'] * (self.performance_stats['total_ingestions'] - 1) +
            ingestion_time
        ) / self.performance_stats['total_ingestions']

        print(f"✅ 记忆已异步摄入: {memory.id[:8]} ({ingestion_time:.3f}s)")
        return memory.id

    def search_memories(self, query: str, top_k: int = 10,
                       search_type: str = "hybrid") -> List[SearchResult]:
        """搜索记忆（混合搜索）"""
        start_time = time.time()

        # 生成查询向量
        query_vector = self.embedder.encode_text(query)

        # 向量搜索
        vector_results = self.vector_store.search(query_vector, top_k * 2)

        # 获取记忆对象
        memories = self.db_manager.load_discrete_memories()

        # 构建搜索结果
        search_results = []
        for memory_id, similarity_score in vector_results:
            if memory_id in memories:
                memory = memories[memory_id]

                # 计算关键词相似度
                keyword_score = self._calculate_keyword_similarity(query, memory.content)

                # 混合得分
                if search_type == "semantic":
                    final_score = similarity_score
                elif search_type == "keyword":
                    final_score = keyword_score
                else:  # hybrid
                    final_score = 0.7 * similarity_score + 0.3 * keyword_score

                search_results.append(SearchResult(
                    memory=memory,
                    relevance_score=final_score,
                    search_method=search_type
                ))

        # 按相关性排序并限制数量
        search_results.sort(key=lambda x: x.relevance_score, reverse=True)
        search_results = search_results[:top_k]

        # 更新性能统计
        search_time = time.time() - start_time
        self.performance_stats['total_searches'] += 1
        self.performance_stats['avg_search_time'] = (
            self.performance_stats['avg_search_time'] * (self.performance_stats['total_searches'] - 1) +
            search_time
        ) / self.performance_stats['total_searches']

        print(f"🔍 搜索完成: '{query}' -> {len(search_results)} 结果 ({search_time:.3f}s)")
        return search_results

    def _calculate_keyword_similarity(self, query: str, content: str) -> float:
        """计算关键词相似度"""
        query_words = set(query.lower().split())
        content_words = set(content.lower().split())

        if not query_words:
            return 0.0

        intersection = query_words.intersection(content_words)
        return len(intersection) / len(query_words)

    async def _trigger_knowledge_evolution(self):
        """触发知识进化"""
        # 检查是否需要进化
        memories = self.db_manager.load_discrete_memories()

        if len(memories) < self.config_manager.evolution.min_memories_for_evolution:
            return

        # 检查进化间隔
        if self.performance_stats['last_evolution']:
            time_since_last = datetime.now() - self.performance_stats['last_evolution']
            if time_since_last.total_seconds() < self.config_manager.evolution.evolution_interval_minutes * 60:
                return

        print("🧬 开始知识进化...")
        await self._perform_knowledge_evolution(list(memories.values()))
        self.performance_stats['last_evolution'] = datetime.now()
        print("✅ 知识进化完成")

    async def _perform_knowledge_evolution(self, memories: List[DiscreteMemory]):
        """执行知识进化"""
        # 切换到临时数据库进行进化处理
        self.db_manager.switch_database('temp')

        try:
            # 知识聚类
            clusters = await self.evolver.evolve_knowledge_async(memories)

            # 保存聚类
            for cluster in clusters:
                self.db_manager.save_knowledge_cluster(cluster)

            # 构建情境记忆
            contexts = await self.context_builder.build_contexts_async(clusters, memories)

            # 保存情境记忆
            for context in contexts:
                self.db_manager.save_contextual_memory(context)

            # 切换回主数据库并合并结果
            self.db_manager.switch_database('main')

            for cluster in clusters:
                self.db_manager.save_knowledge_cluster(cluster)

            for context in contexts:
                self.db_manager.save_contextual_memory(context)

        finally:
            # 清理临时数据库
            self.db_manager.switch_database('temp')
            # 这里可以添加清理临时数据的逻辑

    def get_knowledge_clusters(self, min_confidence: float = 0.0) -> List[KnowledgeCluster]:
        """获取知识聚类"""
        clusters = self.db_manager.load_knowledge_clusters()
        return [c for c in clusters.values() if c.confidence >= min_confidence]

    def get_contextual_memories(self, limit: int = 10) -> List[ContextualMemory]:
        """获取情境记忆"""
        contexts = self.db_manager.load_contextual_memories()
        sorted_contexts = sorted(contexts.values(), key=lambda x: x.context_time, reverse=True)
        return sorted_contexts[:limit]

    def export_memories(self, format_type: str = "markdown",
                       template_type: str = "discrete") -> str:
        """导出记忆"""
        # 获取所有记忆
        memories = list(self.db_manager.load_discrete_memories().values())

        if not memories:
            return "暂无记忆数据"

        # 创建模板
        template = TemplateFactory.create_template(template_type, format_type)

        # 格式化输出
        return template.format_memories(memories, title="MemoryBrain 记忆导出")

    def get_statistics(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        # 数据库统计
        db_stats = self.db_manager.get_statistics()

        # 向量索引统计
        index_info = self.vector_store.get_index_info()

        # 性能统计
        perf_stats = self.performance_stats.copy()

        # 配置信息
        config_summary = self.config_manager.get_config_summary()

        return {
            'database': db_stats,
            'vector_index': index_info,
            'performance': perf_stats,
            'configuration': config_summary,
            'system_info': {
                'engine_version': '2.0.0',
                'storage_path': str(self.storage_path),
                'last_updated': datetime.now().isoformat()
            }
        }

    def optimize_performance(self):
        """性能优化"""
        print("⚡ 开始性能优化...")

        # 优化存储配置
        self.config_manager.storage_strategy.apply_optimal_settings(
            available_memory_mb=1024,
            data_size_gb=self._estimate_data_size()
        )

        # 重建向量索引以优化性能
        memories = list(self.db_manager.load_discrete_memories().values())
        if memories:
            self.vector_store.build_index(memories, force_rebuild=True)

        # 清理过期数据
        self.db_manager.cleanup_old_data()

        print("✅ 性能优化完成")

    def _estimate_data_size(self) -> float:
        """估算数据大小（GB）"""
        stats = self.db_manager.get_statistics()
        # 假设平均每条记忆占用1KB
        estimated_size_mb = stats.get('discrete_memories', 0) * 1024 / 1024
        return estimated_size_mb / 1024  # 转换为GB

    def backup_system(self, backup_name: str = None) -> Dict[str, Path]:
        """系统备份"""
        if backup_name is None:
            backup_name = f"mindisk_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        backup_paths = {}

        # 备份配置
        config_backup = self.config_manager.create_backup()
        backup_paths['config'] = config_backup

        # 备份数据库
        db_backup = self.db_manager.backup_database(backup_name)
        backup_paths['database'] = db_backup

        # 备份向量索引
        index_backup_dir = self.storage_path / "backups" / "index" / backup_name
        index_backup_dir.mkdir(exist_ok=True, parents=True)

        import shutil
        for file_path in [self.vector_store.index_file, self.vector_store.metadata_file]:
            if file_path.exists():
                shutil.copy2(file_path, index_backup_dir / file_path.name)

        backup_paths['vector_index'] = index_backup_dir

        print(f"💾 系统备份已创建: {backup_name}")
        return backup_paths

    def shutdown(self):
        """优雅关闭系统"""
        print("🔄 正在关闭MindDisk引擎...")

        # 保存所有配置
        self.config_manager.save_all_configs()

        # 保存向量索引
        if self.vector_store.is_loaded:
            self.vector_store.save_index()
            self.vector_store.save_metadata()

        # 创建最终备份
        self.backup_system("shutdown_backup")

        print("✅ MindDisk引擎已安全关闭")

    def print_system_status(self):
        """打印系统状态"""
        stats = self.get_statistics()

        print("\n" + "="*60)
        print("🧠 MindDisk 系统状态")
        print("="*60)

        # 数据库状态
        db_stats = stats['database']
        print(f"\n💾 数据库状态 ({db_stats['database_mode']}模式):")
        print(f"  离散记忆: {db_stats['discrete_memories']} 条")
        print(f"  知识聚类: {db_stats['knowledge_clusters']} 个")
        print(f"  情境记忆: {db_stats['contextual_memories']} 个")
        print(f"  存储大小: {db_stats['total_storage_size'] / 1024 / 1024:.1f} MB")

        # 向量索引状态
        index_info = stats['vector_index']
        print(f"\n🔍 向量索引状态:")
        print(f"  已加载: {'是' if index_info['is_loaded'] else '否'}")
        print(f"  向量数量: {index_info['total_vectors']}")
        print(f"  向量维度: {index_info['dimension']}")
        print(f"  索引类型: {index_info['index_type']}")

        # 性能统计
        perf_stats = stats['performance']
        print(f"\n⚡ 性能统计:")
        print(f"  总摄入次数: {perf_stats['total_ingestions']}")
        print(f"  总搜索次数: {perf_stats['total_searches']}")
        print(f"  平均摄入时间: {perf_stats['avg_ingestion_time']:.3f}s")
        print(f"  平均搜索时间: {perf_stats['avg_search_time']:.3f}s")

        # 配置状态
        print(f"\n🔧 配置状态:")
        storage_config = stats['configuration']['storage']
        print(f"  压缩级别: {storage_config.get('compression_level', 'N/A')}")
        print(f"  压缩算法: {storage_config.get('algorithm', 'N/A')}")

        print("\n" + "="*60)