#!/usr/bin/env python3
"""
MemoryBrain Storage Management
数据库管理和持久化存储
"""

import sqlite3
import json
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from contextlib import contextmanager

from core.data_models import DiscreteMemory, KnowledgeCluster, ContextualMemory


class DatabaseManager:
    """数据库管理器"""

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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

            # 创建索引以提高查询性能
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_discrete_memories_event_time
                ON discrete_memories(event_time)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_contextual_memories_context_time
                ON contextual_memories(context_time)
            """)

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

    def save_discrete_memory(self, memory: DiscreteMemory) -> bool:
        """保存离散记忆"""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO discrete_memories
                    (id, content, event_time, ingestion_time, metadata, vector)
                    VALUES (?, ?, ?, ?, ?, ?)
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

    def load_discrete_memories(self) -> Dict[str, DiscreteMemory]:
        """加载所有离散记忆"""
        memories = {}
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("SELECT * FROM discrete_memories")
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
            with self.get_connection() as conn:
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

    def load_knowledge_clusters(self) -> Dict[str, KnowledgeCluster]:
        """加载所有知识聚类"""
        clusters = {}
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("SELECT * FROM knowledge_clusters")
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
            with self.get_connection() as conn:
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

    def load_contextual_memories(self) -> Dict[str, ContextualMemory]:
        """加载所有情境记忆"""
        contexts = {}
        try:
            with self.get_connection() as conn:
                cursor = conn.execute("SELECT * FROM contextual_memories")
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

    def get_statistics(self) -> Dict[str, Any]:
        """获取数据库统计信息"""
        stats = {}
        try:
            with self.get_connection() as conn:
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

                stats['last_updated'] = datetime.now().isoformat()

        except Exception as e:
            print(f"获取统计信息失败: {e}")
            stats = {
                'discrete_memories': 0,
                'knowledge_clusters': 0,
                'contextual_memories': 0,
                'total_storage_size': 0,
                'last_updated': datetime.now().isoformat()
            }

        return stats

    def cleanup_old_data(self, days_threshold: int = 30):
        """清理过期数据"""
        try:
            cutoff_date = (datetime.now() - timedelta(days=days_threshold)).isoformat()

            with self.get_connection() as conn:
                # 清理过期的离散记忆（保留有聚类关联的）
                conn.execute("""
                    DELETE FROM discrete_memories
                    WHERE event_time < ?
                    AND id NOT IN (
                        SELECT DISTINCT json_each.value
                        FROM knowledge_clusters, json_each(knowledge_clusters.source_memories)
                    )
                """, (cutoff_date,))

                deleted_count = conn.total_changes
                print(f"清理了 {deleted_count} 条过期记忆")

        except Exception as e:
            print(f"清理过期数据失败: {e}")