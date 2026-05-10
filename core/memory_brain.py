#!/usr/bin/env python3
"""
MemoryBrain Core System
核心系统集成 - 整合所有模块化组件
"""

import asyncio
import threading
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import uuid

from core.data_models import DiscreteMemory, KnowledgeCluster, ContextualMemory, SearchResult
from storage import DatabaseManager, MemoryCompressor
from processing import MemoryEmbedder, HybridRetriever, KnowledgeEvolver, ContextBuilder
from utils import AsyncProcessor, PerformanceMonitor, ConfigManager, DataValidator, BackupManager, Logger


class MemoryBrain:
    """MemoryBrain 核心系统（模块化重构版）"""

    def __init__(self, storage_path: str = "./memorybrain_data", config_path: str = "config.json"):
        # 初始化路径
        self.storage_path = Path(storage_path)
        self.config_path = config_path

        # 初始化工具组件
        self.config = ConfigManager(config_path)
        self.logger = Logger(self.storage_path / "memorybrain.log")
        self.performance_monitor = PerformanceMonitor()
        self.async_processor = AsyncProcessor()

        # 初始化存储组件
        db_path = self.storage_path / "memorybrain.db"
        self.database = DatabaseManager(db_path)
        self.compressor = MemoryCompressor(
            compression_level=self.config.get('storage.compression_level', 6)
        )

        # 初始化处理组件
        embedding_model = self.config.get('processing.embedding_model', 'all-MiniLM-L6-v2')
        self.embedder = MemoryEmbedder(embedding_model)
        self.retriever = HybridRetriever(self.embedder)
        self.evolver = KnowledgeEvolver(
            self.config.get('processing.nlp_model', 'en_core_web_sm')
        )
        self.context_builder = ContextBuilder()

        # 数据管理
        self.discrete_memories = {}  # id -> DiscreteMemory
        self.knowledge_clusters = {}  # id -> KnowledgeCluster
        self.contextual_memories = {}  # id -> ContextualMemory

        # 后台任务控制
        self.background_tasks = []
        self.is_running = False

        # 初始化系统
        self._initialize_system()

    def _initialize_system(self):
        """初始化系统"""
        try:
            self.logger.info("开始初始化MemoryBrain系统")

            # 确保存储目录存在
            self.storage_path.mkdir(exist_ok=True)

            # 加载现有数据
            self._load_data()

            # 启动后台处理器
            self._start_background_processor()

            self.logger.info("MemoryBrain系统初始化完成")

        except Exception as e:
            self.logger.error(f"系统初始化失败: {e}")
            raise

    def _load_data(self):
        """加载已有数据"""
        try:
            # 加载离散记忆
            self.discrete_memories = self.database.load_discrete_memories()
            self.logger.info(f"加载了 {len(self.discrete_memories)} 条离散记忆")

            # 加载知识聚类
            self.knowledge_clusters = self.database.load_knowledge_clusters()
            self.logger.info(f"加载了 {len(self.knowledge_clusters)} 个知识聚类")

            # 加载情境记忆
            self.contextual_memories = self.database.load_contextual_memories()
            self.logger.info(f"加载了 {len(self.contextual_memories)} 个情境记忆")

            # 重建检索索引
            if self.discrete_memories:
                memories_list = list(self.discrete_memories.values())
                self.retriever.build_index(memories_list)
                self.logger.info("检索索引重建完成")

        except Exception as e:
            self.logger.error(f"数据加载失败: {e}")
            raise

    def _start_background_processor(self):
        """启动后台处理器"""
        self.is_running = True

        # 启动异步事件循环
        def run_async_loop():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_forever()

        self.async_thread = threading.Thread(target=run_async_loop, daemon=True)
        self.async_thread.start()

        # 启动定期任务
        self._schedule_periodic_tasks()

    def _schedule_periodic_tasks(self):
        """调度定期任务"""
        def run_periodic_tasks():
            while self.is_running:
                try:
                    # 知识进化（每5分钟）
                    self._evolve_knowledge_async()

                    # 自动备份（每小时）
                    if datetime.now().minute == 0:
                        self._create_auto_backup()

                    # 清理旧数据（每天）
                    if datetime.now().hour == 2 and datetime.now().minute == 0:
                        self._cleanup_old_data()

                except Exception as e:
                    self.logger.error(f"定期任务执行失败: {e}")

                # 等待5分钟
                for _ in range(300):  # 5分钟 = 300秒
                    if not self.is_running:
                        break
                    threading.Event().wait(1)

        task_thread = threading.Thread(target=run_periodic_tasks, daemon=True)
        task_thread.start()

    def ingest_conversation(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """摄入对话记忆（增强版）"""
        if metadata is None:
            metadata = {}

        try:
            # 验证输入
            if not DataValidator.validate_memory_content(content):
                raise ValueError("记忆内容无效或太短")
            content = DataValidator.sanitize_text(content)
            if not DataValidator.validate_metadata(metadata):
                raise ValueError("无效的元数据")

            # 创建离散记忆
            memory_id = str(uuid.uuid4())
            current_time = datetime.now()

            # 生成语义向量
            vector = self.embedder.encode_text(content)

            memory = DiscreteMemory(
                id=memory_id,
                content=content,
                event_time=current_time,
                ingestion_time=current_time,
                metadata=metadata,
                vector=vector
            )

            # 保存到数据库
            if self.database.save_discrete_memory(memory):
                # 更新内存索引
                self.discrete_memories[memory_id] = memory
                self.retriever.add_memory(memory)

                # 异步触发知识进化
                self._trigger_async_evolution()

                self.logger.info(f"记忆摄入成功: {memory_id}")
                return memory_id
            else:
                raise Exception("数据库保存失败")

        except Exception as e:
            self.logger.error(f"记忆摄入失败: {e}")
            raise

    def _trigger_async_evolution(self):
        """触发异步知识进化"""
        async def evolution_task():
            try:
                await asyncio.sleep(2)  # 等待2秒，收集更多记忆
                self._evolve_knowledge_async()
            except Exception as e:
                self.logger.error(f"异步知识进化失败: {e}")

        # 在后台线程中调度任务
        asyncio.run_coroutine_threadsafe(evolution_task(), asyncio.new_event_loop())

    def _evolve_knowledge_async(self):
        """异步知识进化处理"""
        try:
            memories = list(self.discrete_memories.values())
            if len(memories) < 2:
                return

            # 知识进化
            clusters = self.evolver.evolve(memories)

            # 保存新聚类
            new_clusters = 0
            for cluster in clusters:
                if cluster.id not in self.knowledge_clusters:
                    if self.database.save_knowledge_cluster(cluster):
                        self.knowledge_clusters[cluster.id] = cluster
                        new_clusters += 1

            # 构建情境记忆
            if new_clusters > 0:
                all_clusters = list(self.knowledge_clusters.values())
                contextual_memories = self.context_builder.build_context(all_clusters, memories)

                # 保存情境记忆
                for ctx_memory in contextual_memories:
                    if ctx_memory.id not in self.contextual_memories:
                        if self.database.save_contextual_memory(ctx_memory):
                            self.contextual_memories[ctx_memory.id] = ctx_memory

            if new_clusters > 0:
                self.logger.info(f"知识进化完成: 新增 {new_clusters} 个聚类")

        except Exception as e:
            self.logger.error(f"知识进化失败: {e}")

    def search_memories(self, query: str, top_k: int = 10) -> List[SearchResult]:
        """搜索记忆（增强版）"""
        try:
            # 混合搜索
            results = self.retriever.search(query, top_k)

            self.logger.info(f"搜索完成: '{query}' -> {len(results)} 结果")
            return results

        except Exception as e:
            self.logger.error(f"搜索失败: {e}")
            return []

    def get_contextual_memories(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取情境记忆"""
        try:
            contextual_list = list(self.contextual_memories.values())
            contextual_list.sort(key=lambda x: x.context_time, reverse=True)

            results = []
            for ctx in contextual_list[:limit]:
                result = {
                    'id': ctx.id,
                    'what': ctx.what,
                    'where': ctx.where,
                    'who': ctx.who,
                    'why': ctx.why,
                    'context_time': ctx.context_time.isoformat(),
                    'related_memories': len(ctx.related_memories)
                }
                results.append(result)

            return results

        except Exception as e:
            self.logger.error(f"获取情境记忆失败: {e}")
            return []

    def get_statistics(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        try:
            db_stats = self.database.get_statistics()
            compression_ratio = self.compressor.get_compression_ratio()
            performance_stats = self.performance_monitor.get_statistics()

            return {
                'discrete_memories': len(self.discrete_memories),
                'knowledge_clusters': len(self.knowledge_clusters),
                'contextual_memories': len(self.contextual_memories),
                'total_storage_size': db_stats.get('total_storage_size', 0),
                'compression_ratio': f"{compression_ratio:.1f}%",
                'last_updated': datetime.now().isoformat(),
                'performance_metrics': performance_stats
            }

        except Exception as e:
            self.logger.error(f"获取统计信息失败: {e}")
            return {}

    def export_memories(self, format_type: str = "json") -> str:
        """导出记忆数据"""
        try:
            if format_type == "json":
                export_data = {
                    'discrete_memories': [
                        memory.to_dict() for memory in self.discrete_memories.values()
                    ],
                    'knowledge_clusters': [
                        {
                            'id': cluster.id,
                            'entities': cluster.entities,
                            'relationships': cluster.relationships,
                            'summary': cluster.summary,
                            'confidence': cluster.confidence,
                            'source_memories': cluster.source_memories
                        }
                        for cluster in self.knowledge_clusters.values()
                    ],
                    'contextual_memories': [
                        {
                            'id': ctx.id,
                            'what': ctx.what,
                            'where': ctx.where,
                            'who': ctx.who,
                            'why': ctx.why,
                            'context_time': ctx.context_time.isoformat(),
                            'source_cluster': ctx.source_cluster,
                            'related_memories': ctx.related_memories
                        }
                        for ctx in self.contextual_memories.values()
                    ],
                    'export_metadata': {
                        'export_time': datetime.now().isoformat(),
                        'total_memories': len(self.discrete_memories),
                        'total_clusters': len(self.knowledge_clusters),
                        'total_contexts': len(self.contextual_memories)
                    }
                }
                return json.dumps(export_data, ensure_ascii=False, indent=2)

            elif format_type == "markdown":
                md_content = "# MemoryBrain 记忆导出\n\n"
                md_content += f"导出时间: {datetime.now().isoformat()}\n\n"

                # 情境记忆
                md_content += "## 情境记忆\n\n"
                for ctx in sorted(self.contextual_memories.values(),
                                key=lambda x: x.context_time, reverse=True):
                    md_content += f"### {ctx.what}\n\n"
                    md_content += f"- **时间**: {ctx.context_time.isoformat()}\n"
                    md_content += f"- **地点**: {ctx.where}\n"
                    md_content += f"- **参与者**: {', '.join(ctx.who)}\n"
                    md_content += f"- **原因**: {ctx.why}\n\n"

                # 知识聚类
                md_content += "## 知识聚类\n\n"
                for cluster in self.knowledge_clusters.values():
                    md_content += f"### {cluster.summary}\n\n"
                    md_content += f"- **实体**: {', '.join(cluster.entities)}\n"
                    md_content += f"- **置信度**: {cluster.confidence}\n"
                    md_content += f"- **源记忆**: {len(cluster.source_memories)} 条\n\n"

                # 离散记忆
                md_content += "## 详细记忆\n\n"
                for memory in sorted(self.discrete_memories.values(),
                                   key=lambda x: x.event_time, reverse=True):
                    md_content += f"### {memory.event_time.isoformat()}\n\n"
                    md_content += f"{memory.content}\n\n"
                    if memory.metadata:
                        md_content += f"**元数据**: {memory.metadata}\n\n"

                return md_content

            else:
                raise ValueError(f"不支持的导出格式: {format_type}")

        except Exception as e:
            self.logger.error(f"导出失败: {e}")
            raise

    def _create_auto_backup(self):
        """创建自动备份"""
        try:
            backup_manager = BackupManager(str(self.storage_path))
            backup_name = f"auto_{datetime.now().strftime('%Y%m%d_%H')}"
            backup_manager.create_backup(backup_name)

            # 清理旧备份
            backup_manager.cleanup_old_backups(
                self.config.get('storage.cleanup_threshold_days', 30)
            )

        except Exception as e:
            self.logger.error(f"自动备份失败: {e}")

    def _cleanup_old_data(self):
        """清理旧数据"""
        try:
            days_threshold = self.config.get('storage.cleanup_threshold_days', 30)
            self.database.cleanup_old_data(days_threshold)
            self.logger.info(f"清理了 {days_threshold} 天前的旧数据")

        except Exception as e:
            self.logger.error(f"清理旧数据失败: {e}")

    def shutdown(self):
        """关闭系统"""
        try:
            self.is_running = False

            # 保存配置
            self.config.save_config()

            # 创建最终备份
            self._create_auto_backup()

            self.logger.info("MemoryBrain系统正常关闭")

        except Exception as e:
            self.logger.error(f"系统关闭失败: {e}")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.shutdown()