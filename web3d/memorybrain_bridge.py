#!/usr/bin/env python3
"""
MemoryBrain Web Bridge
连接前端Web界面和后端MemoryBrain核心系统
"""

import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import uuid

# 添加核心模块路径
current_dir = Path(__file__).parent.parent
sys.path.insert(0, str(current_dir))

try:
    from core import MemoryBrain
    from core.data_models import DiscreteMemory, SearchResult
    from utils import Logger
except ImportError as e:
    print(f"警告: 无法导入核心模块: {e}")
    print("请确保已安装所有依赖并正确配置路径")
    MemoryBrain = None


class MemoryBrainBridge:
    """MemoryBrain Web桥接器"""

    def __init__(self, storage_path: str = "./memorybrain_data"):
        self.storage_path = storage_path
        self.brain = None
        self.logger = Logger(Path(storage_path) / "web_bridge.log")
        self.is_initialized = False

    def initialize(self) -> bool:
        """初始化MemoryBrain系统"""
        try:
            if MemoryBrain is None:
                self.logger.error("MemoryBrain核心模块不可用")
                return False

            self.brain = MemoryBrain(self.storage_path)
            self.is_initialized = True
            self.logger.info("MemoryBrain桥接器初始化成功")
            return True

        except Exception as e:
            self.logger.error(f"MemoryBrain桥接器初始化失败: {e}")
            return False

    def ingest_document(self, content: str, filename: str, file_type: str) -> Optional[Dict[str, Any]]:
        """摄入文档到MemoryBrain系统"""
        if not self.is_initialized or self.brain is None:
            return None

        try:
            # 生成元数据
            metadata = {
                'platform': 'file_upload',
                'importance': '中',
                'tags': ['document', 'uploaded', filename.split('.')[0]],
                'timestamp': datetime.now().isoformat(),
                'file_type': file_type,
                'file_size': len(content),
                'original_filename': filename
            }

            # 使用MemoryBrain摄入内容
            memory_id = self.brain.ingest_conversation(content, metadata)

            # 获取摄入的记忆对象
            if memory_id in self.brain.discrete_memories:
                memory = self.brain.discrete_memories[memory_id]

                # 转换为前端格式
                return {
                    'id': f"mem_{memory_id}",
                    'title': f"Document: {filename}",
                    'content': content[:500] + "..." if len(content) > 500 else content,
                    'theme': 'Document',
                    'color': '#FF6B6B',
                    'size': min(50, max(20, len(content) // 100)),
                    'connections': ['Document', 'Uploaded', 'External'],
                    'metadata': metadata,
                    'position': {
                        'x': 0,  # 将在前端分配
                        'y': 0,
                        'z': 0
                    },
                    'created_at': memory.event_time.isoformat(),
                    'is_uploaded': True,
                    'memory_id': memory_id  # 保留原始ID用于后续处理
                }

            return None

        except Exception as e:
            self.logger.error(f"文档摄入失败: {e}")
            return None

    def get_all_memories_for_web(self) -> Dict[str, Any]:
        """获取所有记忆数据（转换为前端格式）"""
        if not self.is_initialized or self.brain is None:
            return self._generate_fallback_data()

        try:
            nodes = []

            # 转换离散记忆
            for memory in self.brain.discrete_memories.values():
                # 从内容提取主题（简化版本）
                theme = self._extract_theme_from_content(memory.content)

                node = {
                    'id': f"mem_{memory.id}",
                    'title': self._generate_title(memory.content),
                    'content': memory.content[:300] + "..." if len(memory.content) > 300 else memory.content,
                    'theme': theme,
                    'color': self._get_theme_color(theme),
                    'size': self._calculate_node_size(memory),
                    'connections': self._extract_connections(memory),
                    'metadata': {
                        'platform': memory.metadata.get('platform', 'unknown'),
                        'importance': memory.metadata.get('importance', '中'),
                        'tags': memory.metadata.get('tags', []),
                        'timestamp': memory.event_time.isoformat(),
                        'location': memory.metadata.get('location', 'Not set'),
                        'file_type': memory.metadata.get('file_type'),
                        'file_size': memory.metadata.get('file_size'),
                        'original_filename': memory.metadata.get('original_filename')
                    },
                    'position': {
                        'x': 0,  # 将在前端分配
                        'y': 0,
                        'z': 0
                    },
                    'created_at': memory.event_time.isoformat(),
                    'is_uploaded': memory.metadata.get('platform') == 'file_upload',
                    'memory_id': memory.id
                }
                nodes.append(node)

            # 生成连接关系
            connections = self._generate_real_connections(nodes)

            return {
                'success': True,
                'nodes': nodes,
                'connections': connections,
                'total_nodes': len(nodes),
                'total_connections': len(connections)
            }

        except Exception as e:
            self.logger.error(f"获取记忆数据失败: {e}")
            return self._generate_fallback_data()

    def search_memories(self, query: str, top_k: int = 10) -> Dict[str, Any]:
        """搜索记忆"""
        if not self.is_initialized or self.brain is None:
            return {'success': False, 'error': 'MemoryBrain未初始化', 'nodes': [], 'connections': []}

        try:
            # 使用MemoryBrain进行搜索
            search_results = self.brain.search_memories(query, top_k)

            # 转换为前端格式
            nodes = []
            for result in search_results:
                if result.memory_id in self.brain.discrete_memories:
                    memory = self.brain.discrete_memories[result.memory_id]

                    theme = self._extract_theme_from_content(memory.content)

                    node = {
                        'id': f"mem_{memory.id}",
                        'title': self._generate_title(memory.content),
                        'content': memory.content[:300] + "..." if len(memory.content) > 300 else memory.content,
                        'theme': theme,
                        'color': self._get_theme_color(theme),
                        'size': self._calculate_node_size(memory),
                        'connections': self._extract_connections(memory),
                        'metadata': {
                            'platform': memory.metadata.get('platform', 'unknown'),
                            'importance': memory.metadata.get('importance', '中'),
                            'tags': memory.metadata.get('tags', []),
                            'timestamp': memory.event_time.isoformat(),
                            'location': memory.metadata.get('location', 'Not set')
                        },
                        'position': {
                            'x': 0,  # 将在前端分配
                            'y': 0,
                            'z': 0
                        },
                        'created_at': memory.event_time.isoformat(),
                        'relevance_score': result.relevance_score
                    }
                    nodes.append(node)

            # 生成连接关系
            connections = self._generate_real_connections(nodes)

            return {
                'success': True,
                'nodes': nodes,
                'connections': connections,
                'total_nodes': len(nodes),
                'total_connections': len(connections)
            }

        except Exception as e:
            self.logger.error(f"搜索失败: {e}")
            return {'success': False, 'error': str(e), 'nodes': [], 'connections': []}

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.is_initialized or self.brain is None:
            return {
                'total_memories': 0,
                'total_themes': 0,
                'total_connections': 0,
                'network_density': 0,
                'avg_connections_per_node': 0,
                'time_span_days': 0
            }

        try:
            stats = self.brain.get_statistics()

            # 计算主题数量
            themes = set()
            for memory in self.brain.discrete_memories.values():
                theme = self._extract_theme_from_content(memory.content)
                themes.add(theme)

            # 计算连接数
            total_connections = 0
            if self.brain.discrete_memories:
                memories_list = list(self.brain.discrete_memories.values())
                for i, mem1 in enumerate(memories_list):
                    for mem2 in memories_list[i+1:]:
                        if self._should_connect(mem1, mem2):
                            total_connections += 1

            return {
                'total_memories': len(self.brain.discrete_memories),
                'total_themes': len(themes),
                'total_connections': total_connections,
                'network_density': round(total_connections / (len(self.brain.discrete_memories) * (len(self.brain.discrete_memories) - 1) / 2) if len(self.brain.discrete_memories) > 1 else 0, 3),
                'avg_connections_per_node': round(total_connections * 2 / len(self.brain.discrete_memories) if self.brain.discrete_memories else 0, 2),
                'time_span_days': self._calculate_time_span(),
                'knowledge_clusters': len(self.brain.knowledge_clusters),
                'contextual_memories': len(self.brain.contextual_memories)
            }

        except Exception as e:
            self.logger.error(f"获取统计信息失败: {e}")
            return {
                'total_memories': 0,
                'total_themes': 0,
                'total_connections': 0,
                'network_density': 0,
                'avg_connections_per_node': 0,
                'time_span_days': 0
            }

    def _extract_theme_from_content(self, content: str) -> str:
        """从内容中提取主题"""
        # 简单的主题提取逻辑
        content_lower = content.lower()

        # 关键词映射
        theme_keywords = {
            'AI发展': ['ai', 'artificial intelligence', '人工智能'],
            '机器学习': ['machine learning', 'ml', '机器学习'],
            '深度学习': ['deep learning', 'dl', '深度学习'],
            '神经网络': ['neural network', '神经网络'],
            '算法优化': ['algorithm', 'optimization', '算法', '优化'],
            '数据处理': ['data processing', 'data analysis', '数据处理', '数据分析'],
            '计算机视觉': ['computer vision', 'cv', '计算机视觉'],
            '自然语言处理': ['nlp', 'natural language processing', '自然语言处理'],
            '强化学习': ['reinforcement learning', '强化学习'],
            'Document': ['document', 'file', 'uploaded', '文档']
        }

        for theme, keywords in theme_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    return theme

        return 'General'  # 默认主题

    def _get_theme_color(self, theme: str) -> str:
        """获取主题对应的颜色"""
        theme_colors = {
            'AI发展': '#FF6B6B',
            '机器学习': '#4ECDC4',
            '深度学习': '#45B7D1',
            '神经网络': '#96CEB4',
            '算法优化': '#FFEAA7',
            '数据处理': '#DDA0DD',
            '计算机视觉': '#98D8C8',
            '自然语言处理': '#F7DC6F',
            '强化学习': '#BB8FCE',
            'Document': '#FF6B6B',
            'General': '#95A5A6'
        }
        return theme_colors.get(theme, '#95A5A6')

    def _calculate_node_size(self, memory: DiscreteMemory) -> int:
        """计算节点大小"""
        base_size = 20
        content_length_factor = min(30, len(memory.content) // 50)
        importance_factor = {'高': 10, '中': 5, '低': 0}.get(memory.metadata.get('importance', '中'), 5)
        return base_size + content_length_factor + importance_factor

    def _extract_connections(self, memory: DiscreteMemory) -> List[str]:
        """提取连接关键词"""
        # 简单的连接提取
        connections = []
        content_lower = memory.content.lower()

        possible_connections = [
            '机器学习', '深度学习', '神经网络', 'AI发展', '算法优化',
            '数据处理', '计算机视觉', '自然语言处理', '强化学习'
        ]

        for conn in possible_connections:
            if conn.lower() in content_lower:
                connections.append(conn)

        return connections[:3]  # 限制数量

    def _should_connect(self, mem1: DiscreteMemory, mem2: DiscreteMemory) -> bool:
        """判断两个记忆是否应该连接"""
        # 基于主题的连接
        theme1 = self._extract_theme_from_content(mem1.content)
        theme2 = self._extract_theme_from_content(mem2.content)

        if theme1 == theme2:
            return True

        # 基于关键词重叠的连接
        words1 = set(mem1.content.lower().split())
        words2 = set(mem2.content.lower().split())
        overlap = len(words1 & words2)

        if overlap >= 3:  # 至少有3个共同词汇
            return True

        return False

    def _generate_real_connections(self, nodes: List[Dict]) -> List[Dict]:
        """生成真实的连接关系"""
        connections = []

        for i, node1 in enumerate(nodes):
            for j, node2 in enumerate(nodes[i+1:], i+1):
                # 基于主题的连接
                if node1['theme'] == node2['theme']:
                    connections.append({
                        'source': node1['id'],
                        'target': node2['id'],
                        'strength': 2,
                        'type': 'theme'
                    })
                # 基于标签重叠的连接
                elif set(node1['metadata'].get('tags', [])) & set(node2['metadata'].get('tags', [])):
                    connections.append({
                        'source': node1['id'],
                        'target': node2['id'],
                        'strength': 1,
                        'type': 'tag'
                    })

        return connections

    def _generate_title(self, content: str) -> str:
        """生成节点标题"""
        # 取前50个字符作为标题
        title = content[:50].strip()
        if len(content) > 50:
            title += "..."
        return title if title else "Untitled Memory"

    def _calculate_time_span(self) -> int:
        """计算时间跨度（天）"""
        if not self.brain.discrete_memories:
            return 0

        times = [memory.event_time for memory in self.brain.discrete_memories.values()]
        if not times:
            return 0

        min_time = min(times)
        max_time = max(times)

        return (max_time - min_time).days

    def _generate_fallback_data(self) -> Dict[str, Any]:
        """生成备用数据（当MemoryBrain不可用时）"""
        return {
            'success': True,
            'nodes': [],
            'connections': [],
            'total_nodes': 0,
            'total_connections': 0
        }


# 全局桥接器实例
_bridge = None


def get_memorybrain_bridge() -> MemoryBrainBridge:
    """获取MemoryBrain桥接器实例"""
    global _bridge

    if _bridge is None:
        _bridge = MemoryBrainBridge()
        _bridge.initialize()

    return _bridge