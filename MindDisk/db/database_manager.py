#!/usr/bin/env python3
"""
MindDisk Database Manager
模块化数据库管理系统 - 支持多数据库架构
"""

import sqlite3
import json
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Union
from contextlib import contextmanager
import shutil

from core.data_models import DiscreteMemory, KnowledgeCluster, ContextualMemory


class StorageConfig:
    """存储配置类"""

    def __init__(self, base_path: Union[str, Path]):
        self.base_path = Path(base_path)
        self.main_db_path = self.base_path / "db" / "main.db"
        self.temp_db_path = self.base_path / "db" / "temp.db"
        self.archive_db_path = self.base_path / "db" / "archive"

        # 存储策略配置
        self.compression_level = 6
        self.archive_threshold_days = 90
        self.backup_frequency = 'daily'  # daily, weekly, monthly
        self.index_rebuild_strategy = 'incremental'  # incremental, full


class SQLiteDatabase:
    """SQLite数据库封装"""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_database()

    def _init_database(self):
        """初始化数据库表结构"""
        with self.get_connection() as conn:
            # 离散记忆表
            conn.execute("""
                CREATE TABLE IF NOT EXISTS discrete_memories (
                    id TEXT PRIMARY KEY,
                    content TEXT,
                    event_time TEXT,
                    ingestion_time TEXT,
                    metadata TEXT,
                    vector BLOB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # 知识聚类表
            conn.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_clusters (
                    id TEXT PRIMARY KEY,
                    entities TEXT,
                    relationships TEXT,
                    summary TEXT,
                    confidence REAL,
                    source_memories TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # 情境记忆表
            conn.execute("""
                CREATE TABLE IF NOT EXISTS contextual_memories (
                    id TEXT PRIMARY KEY,
                    what TEXT,
                    where_info TEXT,
                    who_info TEXT,
                    why_info TEXT,
                    context_time TEXT,
                    source_cluster TEXT,
                    related_memories TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # 创建索引
            self._create_indexes(conn)

    def _create_indexes(self, conn):
        """创建数据库索引"""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_discrete_memories_event_time ON discrete_memories(event_time)",
            "CREATE INDEX IF NOT EXISTS idx_discrete_memories_created_at ON discrete_memories(created_at)",
            "CREATE INDEX IF NOT EXISTS idx_contextual_memories_context_time ON contextual_memories(context_time)",
            "CREATE INDEX IF NOT EXISTS idx_knowledge_clusters_updated_at ON knowledge_clusters(updated_at)"
        ]

        for index_sql in indexes:
            conn.execute(index_sql)

    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


class DatabaseManager:
    """数据库管理器 - 支持多数据库切换"""

    def __init__(self, config: StorageConfig):
        self.config = config
        self.main_db = SQLiteDatabase(config.main_db_path)
        self.temp_db = SQLiteDatabase(config.temp_db_path)
        self.archive_db = SQLiteDatabase(config.archive_db_path)

        self.current_mode = 'main'  # main, temp, archive
        self.current_db = self.main_db

    def switch_database(self, mode: str):
        """切换数据库模式"""
        valid_modes = ['main', 'temp', 'archive']
        if mode not in valid_modes:
            raise ValueError(f"Invalid mode. Must be one of {valid_modes}")

        self.current_mode = mode
        if mode == 'main':
            self.current_db = self.main_db
        elif mode == 'temp':
            self.current_db = self.temp_db
        else:  # archive
            self.current_db = self.archive_db

    def save_discrete_memory(self, memory: DiscreteMemory) -> bool:
        """保存离散记忆"""
        try:
            with self.current_db.get_connection() as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO discrete_memories
                    (id, content, event_time, ingestion_time, metadata, vector, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    memory.id,
                    memory.content,
                    memory.event_time.isoformat(),
                    memory.ingestion_time.isoformat(),
                    json.dumps(memory.metadata),
                    memory.vector.tobytes()
                ))
            return True
        except Exception as e:
            print(f"保存离散记忆失败: {e}")
            return False

    def load_discrete_memories(self, mode: str = None) -> Dict[str, DiscreteMemory]:
        """加载所有离散记忆"""
        if mode:
            self.switch_database(mode)

        memories = {}
        try:
            with self.current_db.get_connection() as conn:
                cursor = conn.execute("SELECT * FROM discrete_memories ORDER BY event_time DESC")
                for row in cursor.fetchall():
                    memory_data = {
                        'id': row['id'],
                        'content': row['content'],
                        'event_time': row['event_time'],
                        'ingestion_time': row['ingestion_time'],
                        'metadata': json.loads(row['metadata']),
                        'vector': np.frombuffer(row['vector'], dtype=np.float32)
                    }
                    memories[row['id']] = DiscreteMemory.from_dict(memory_data)
        except Exception as e:
            print(f"加载离散记忆失败: {e}")

        return memories

    def save_knowledge_cluster(self, cluster: KnowledgeCluster) -> bool:
        """保存知识聚类"""
        try:
            with self.current_db.get_connection() as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO knowledge_clusters
                    (id, entities, relationships, summary, confidence, source_memories, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (
                    cluster.id,
                    json.dumps(cluster.entities),
                    json.dumps([list(r) for r in cluster.relationships]),
                    cluster.summary,
                    cluster.confidence,
                    json.dumps(cluster.source_memories)
                ))
            return True
        except Exception as e:
            print(f"保存知识聚类失败: {e}")
            return False

    def load_knowledge_clusters(self, mode: str = None) -> Dict[str, KnowledgeCluster]:
        """加载所有知识聚类"""
        if mode:
            self.switch_database(mode)

        clusters = {}
        try:
            with self.current_db.get_connection() as conn:
                cursor = conn.execute("SELECT * FROM knowledge_clusters ORDER BY updated_at DESC")
                for row in cursor.fetchall():
                    cluster = KnowledgeCluster(
                        id=row['id'],
                        entities=json.loads(row['entities']),
                        relationships=[tuple(r) for r in json.loads(row['relationships'])],
                        summary=row['summary'],
                        confidence=row['confidence'],
                        source_memories=json.loads(row['source_memories'])
                    )
                    clusters[row['id']] = cluster
        except Exception as e:
            print(f"加载知识聚类失败: {e}")

        return clusters

    def save_contextual_memory(self, context: ContextualMemory) -> bool:
        """保存情境记忆"""
        try:
            with self.current_db.get_connection() as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO contextual_memories
                    (id, what, where_info, who_info, why_info, context_time, source_cluster, related_memories)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    context.id,
                    context.what,
                    context.where,
                    json.dumps(context.who),
                    context.why,
                    context.context_time.isoformat(),
                    context.source_cluster,
                    json.dumps(context.related_memories)
                ))
            return True
        except Exception as e:
            print(f"保存情境记忆失败: {e}")
            return False

    def load_contextual_memories(self, mode: str = None) -> Dict[str, ContextualMemory]:
        """加载所有情境记忆"""
        if mode:
            self.switch_database(mode)

        contexts = {}
        try:
            with self.current_db.get_connection() as conn:
                cursor = conn.execute("SELECT * FROM contextual_memories ORDER BY context_time DESC")
                for row in cursor.fetchall():
                    context_memory = ContextualMemory(
                        id=row['id'],
                        what=row['what'],
                        where=row['where_info'],
                        who=json.loads(row['who_info']),
                        why=row['why_info'],
                        context_time=datetime.fromisoformat(row['context_time']),
                        source_cluster=row['source_cluster'],
                        related_memories=json.loads(row['related_memories'])
                    )
                    contexts[row['id']] = context_memory
        except Exception as e:
            print(f"加载情境记忆失败: {e}")

        return contexts

    def get_statistics(self, mode: str = None) -> Dict[str, Any]:
        """获取数据库统计信息"""
        if mode:
            self.switch_database(mode)

        stats = {}
        try:
            with self.current_db.get_connection() as conn:
                # 统计各表记录数
                cursor = conn.execute("SELECT COUNT(*) as count FROM discrete_memories")
                stats['discrete_memories'] = cursor.fetchone()['count']

                cursor = conn.execute("SELECT COUNT(*) as count FROM knowledge_clusters")
                stats['knowledge_clusters'] = cursor.fetchone()['count']

                cursor = conn.execute("SELECT COUNT(*) as count FROM contextual_memories")
                stats['contextual_memories'] = cursor.fetchone()['count']

                # 计算总存储大小
                cursor = conn.execute("SELECT SUM(LENGTH(content)) as total_size FROM discrete_memories")
                stats['total_storage_size'] = cursor.fetchone()['total_size'] or 0

                stats['database_mode'] = self.current_mode
                stats['last_updated'] = datetime.now().isoformat()

        except Exception as e:
            print(f"获取统计信息失败: {e}")
            stats = {
                'discrete_memories': 0,
                'knowledge_clusters': 0,
                'contextual_memories': 0,
                'total_storage_size': 0,
                'database_mode': self.current_mode,
                'last_updated': datetime.now().isoformat()
            }

        return stats

    def cleanup_old_data(self, days_threshold: int = None):
        """清理过期数据"""
        if days_threshold is None:
            days_threshold = self.config.archive_threshold_days

        try:
            cutoff_date = (datetime.now() - timedelta(days=days_threshold)).isoformat()

            with self.current_db.get_connection() as conn:
                # 标记需要归档的数据
                conn.execute("""
                    UPDATE discrete_memories
                    SET updated_at = CURRENT_TIMESTAMP
                    WHERE event_time < ?
                    AND id NOT IN (
                        SELECT DISTINCT json_each.value
                        FROM knowledge_clusters, json_each(knowledge_clusters.source_memories)
                    )
                """, (cutoff_date,))

                # 获取需要归档的记录数
                cursor = conn.execute("""
                    SELECT COUNT(*) as count FROM discrete_memories
                    WHERE event_time < ?
                """, (cutoff_date,))

                archived_count = cursor.fetchone()['count']
                print(f"标记了 {archived_count} 条记录待归档")

        except Exception as e:
            print(f"清理过期数据失败: {e}")

    def archive_old_data(self, days_threshold: int = None):
        """归档旧数据到归档数据库"""
        if days_threshold is None:
            days_threshold = self.config.archive_threshold_days

        try:
            cutoff_date = (datetime.now() - timedelta(days=days_threshold)).isoformat()

            # 切换到主数据库读取数据
            self.switch_database('main')

            with self.main_db.get_connection() as main_conn:
                # 获取需要归档的数据
                cursor = main_conn.execute("""
                    SELECT * FROM discrete_memories
                    WHERE event_time < ?
                    AND id NOT IN (
                        SELECT DISTINCT json_each.value
                        FROM knowledge_clusters, json_each(knowledge_clusters.source_memories)
                    )
                """, (cutoff_date,))

                memories_to_archive = cursor.fetchall()

                if memories_to_archive:
                    # 切换到归档数据库
                    self.switch_database('archive')

                    with self.archive_db.get_connection() as archive_conn:
                        # 保存到归档数据库
                        for row in memories_to_archive:
                            archive_conn.execute("""
                                INSERT OR REPLACE INTO discrete_memories
                                (id, content, event_time, ingestion_time, metadata, vector, created_at, updated_at)
                                VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                            """, (
                                row['id'], row['content'], row['event_time'],
                                row['ingestion_time'], row['metadata'], row['vector'],
                                row['created_at']
                            ))

                        # 从主数据库删除已归档的数据
                        self.switch_database('main')
                        with self.main_db.get_connection() as main_conn2:
                            for row in memories_to_archive:
                                main_conn2.execute(
                                    "DELETE FROM discrete_memories WHERE id = ?",
                                    (row['id'],)
                                )

                    print(f"成功归档 {len(memories_to_archive)} 条记录")

        except Exception as e:
            print(f"数据归档失败: {e}")

    def backup_database(self, backup_name: str = None) -> Optional[Path]:
        """备份当前数据库"""
        try:
            if backup_name is None:
                backup_name = f"backup_{self.current_mode}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            backup_dir = self.config.base_path / "raw" / "backups"
            backup_dir.mkdir(exist_ok=True)

            backup_path = backup_dir / f"{backup_name}.db"

            # 复制当前数据库文件
            shutil.copy2(self.current_db.db_path, backup_path)

            print(f"数据库备份已创建: {backup_path}")
            return backup_path

        except Exception as e:
            print(f"数据库备份失败: {e}")
            return None

    def restore_database(self, backup_path: Union[str, Path], target_mode: str = 'main'):
        """从备份恢复数据库"""
        try:
            backup_path = Path(backup_path)
            if not backup_path.exists():
                raise FileNotFoundError(f"备份文件不存在: {backup_path}")

            # 确定目标数据库
            if target_mode == 'main':
                target_db = self.main_db
            elif target_mode == 'temp':
                target_db = self.temp_db
            else:
                raise ValueError("target_mode must be 'main' or 'temp'")

            # 恢复数据库
            shutil.copy2(backup_path, target_db.db_path)

            # 重新初始化数据库结构
            target_db._init_database()

            print(f"数据库已从 {backup_path} 恢复到 {target_mode} 模式")

        except Exception as e:
            print(f"数据库恢复失败: {e}")
            raise