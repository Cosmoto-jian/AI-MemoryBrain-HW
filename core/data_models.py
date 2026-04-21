#!/usr/bin/env python3
"""
MemoryBrain Core Data Models
定义三层记忆架构的数据结构
"""

import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
import uuid


@dataclass
class DiscreteMemory:
    """离散记忆单元 - 定义2.1"""
    id: str
    content: str
    event_time: datetime
    ingestion_time: datetime
    metadata: Dict[str, Any]
    vector: np.ndarray

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        data = asdict(self)
        data['event_time'] = self.event_time.isoformat()
        data['ingestion_time'] = self.ingestion_time.isoformat()
        data['vector'] = self.vector.tolist()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DiscreteMemory':
        """从字典创建实例"""
        data['event_time'] = datetime.fromisoformat(data['event_time'])
        data['ingestion_time'] = datetime.fromisoformat(data['ingestion_time'])
        data['vector'] = np.array(data['vector'])
        return cls(**data)


@dataclass
class KnowledgeCluster:
    """知识聚类 - 定义2.2"""
    id: str
    entities: List[str]
    relationships: List[Tuple[str, str, str]]  # (subject, relation, object)
    summary: str
    confidence: float
    source_memories: List[str]


@dataclass
class ContextualMemory:
    """情境记忆 - 定义2.3"""
    id: str
    what: str  # 发生了什么
    where: str  # 在哪里发生
    who: List[str]  # 谁参与
    why: str  # 为何发生
    context_time: datetime
    source_cluster: str
    related_memories: List[str]


@dataclass
class SearchResult:
    """搜索结果数据类"""
    memory_id: str
    content: str
    relevance_score: float
    memory_type: str  # 'discrete', 'contextual', 'cluster'
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class ProcessingStats:
    """处理统计信息"""
    total_memories: int
    total_clusters: int
    total_contexts: int
    average_compression_ratio: float
    last_evolution_time: Optional[datetime]
    index_size: int