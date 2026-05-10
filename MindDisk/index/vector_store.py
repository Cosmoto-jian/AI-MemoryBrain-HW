#!/usr/bin/env python3
"""
MindDisk Vector Store
独立可重建的向量索引系统
"""

import numpy as np
import faiss
import pickle
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
import hashlib

from core.data_models import DiscreteMemory


class VectorMetadata:
    """向量索引元数据"""

    def __init__(self):
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
        self.version = "1.0"
        self.total_vectors = 0
        self.dimension = 0
        self.index_type = "FlatIP"
        self.memory_ids = []  # 向量ID到记忆ID的映射
        self.source_hash = ""  # 源数据的哈希值，用于验证重建

    def to_dict(self) -> Dict[str, Any]:
        return {
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'version': self.version,
            'total_vectors': self.total_vectors,
            'dimension': self.dimension,
            'index_type': self.index_type,
            'memory_ids': self.memory_ids,
            'source_hash': self.source_hash
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VectorMetadata':
        metadata = cls()
        metadata.created_at = data.get('created_at', datetime.now().isoformat())
        metadata.updated_at = data.get('updated_at', datetime.now().isoformat())
        metadata.version = data.get('version', '1.0')
        metadata.total_vectors = data.get('total_vectors', 0)
        metadata.dimension = data.get('dimension', 0)
        metadata.index_type = data.get('index_type', 'FlatIP')
        metadata.memory_ids = data.get('memory_ids', [])
        metadata.source_hash = data.get('source_hash', '')
        return metadata


class VectorStore:
    """向量存储 - 独立可重建的FAISS索引系统"""

    def __init__(self, index_path: Path):
        self.index_path = Path(index_path)
        self.index_path.mkdir(exist_ok=True, parents=True)

        self.faiss_index = None
        self.metadata = VectorMetadata()
        self.dimension = 0
        self.is_loaded = False

        # 文件路径
        self.index_file = self.index_path / "faiss" / "memory_index.faiss"
        self.metadata_file = self.index_path / "metadata" / "index_metadata.json"
        self.embeddings_cache_file = self.index_path / "embeddings" / "embeddings_cache.pkl"

    def build_index(self, memories: List[DiscreteMemory], force_rebuild: bool = False) -> bool:
        """构建向量索引"""
        try:
            if not memories:
                print("没有记忆数据可用于构建索引")
                return False

            # 检查是否可以增量更新
            if not force_rebuild and self.can_incremental_update(memories):
                return self._incremental_update(memories)

            print("开始构建新的向量索引...")

            # 准备向量数据
            vectors = np.array([memory.vector for memory in memories])
            vectors = vectors.astype('float32')

            # 获取向量维度
            self.dimension = vectors.shape[1]

            # 归一化向量以使用内积作为余弦相似度
            faiss.normalize_L2(vectors)

            # 创建新的FAISS索引
            self.faiss_index = faiss.IndexFlatIP(self.dimension)
            self.faiss_index.add(vectors)

            # 更新元数据
            self.metadata.total_vectors = len(memories)
            self.metadata.dimension = self.dimension
            self.metadata.memory_ids = [memory.id for memory in memories]
            self.metadata.updated_at = datetime.now().isoformat()
            self.metadata.source_hash = self._calculate_source_hash(memories)

            # 保存索引和元数据
            self.save_index()
            self.save_metadata()

            # 缓存嵌入向量
            self._cache_embeddings(memories)

            print(f"向量索引构建完成: {len(memories)} 个向量, {self.dimension} 维")
            self.is_loaded = True
            return True

        except Exception as e:
            print(f"构建向量索引失败: {e}")
            return False

    def _incremental_update(self, memories: List[DiscreteMemory]) -> bool:
        """增量更新索引"""
        try:
            print("执行增量更新...")

            # 获取现有的记忆ID
            existing_ids = set(self.metadata.memory_ids)
            new_memories = [m for m in memories if m.id not in existing_ids]

            if not new_memories:
                print("没有新的记忆需要添加")
                return True

            # 添加新向量
            new_vectors = np.array([memory.vector for memory in new_memories])
            new_vectors = new_vectors.astype('float32')
            faiss.normalize_L2(new_vectors)

            self.faiss_index.add(new_vectors)

            # 更新元数据
            self.metadata.memory_ids.extend([memory.id for memory in new_memories])
            self.metadata.total_vectors = len(self.metadata.memory_ids)
            self.metadata.updated_at = datetime.now().isoformat()
            self.metadata.source_hash = self._calculate_source_hash(memories)

            # 保存更新
            self.save_index()
            self.save_metadata()
            self._cache_embeddings(memories)

            print(f"增量更新完成: 添加了 {len(new_memories)} 个新向量")
            return True

        except Exception as e:
            print(f"增量更新失败: {e}")
            return False

    def can_incremental_update(self, memories: List[DiscreteMemory]) -> bool:
        """检查是否可以增量更新"""
        if not self.is_loaded or self.faiss_index is None:
            return False

        # 检查维度是否匹配
        if self.metadata.dimension != len(memories[0].vector):
            return False

        # 检查新增记忆数量是否合理（不超过现有的50%）
        existing_ids = set(self.metadata.memory_ids)
        new_count = len([m for m in memories if m.id not in existing_ids])

        if new_count > self.metadata.total_vectors * 0.5:
            return False

        return True

    def save_index(self) -> bool:
        """保存FAISS索引"""
        try:
            if self.faiss_index is None:
                return False

            # 确保目录存在
            self.index_file.parent.mkdir(exist_ok=True, parents=True)

            # 保存FAISS索引
            faiss.write_index(self.faiss_index, str(self.index_file))
            print(f"FAISS索引已保存到: {self.index_file}")
            return True

        except Exception as e:
            print(f"保存FAISS索引失败: {e}")
            return False

    def load_index(self) -> bool:
        """加载FAISS索引"""
        try:
            if not self.index_file.exists():
                print(f"索引文件不存在: {self.index_file}")
                return False

            # 加载FAISS索引
            self.faiss_index = faiss.read_index(str(self.index_file))

            # 加载元数据
            if self.metadata_file.exists():
                self.load_metadata()

            self.dimension = self.metadata.dimension
            self.is_loaded = True
            print(f"FAISS索引已从 {self.index_file} 加载")
            return True

        except Exception as e:
            print(f"加载FAISS索引失败: {e}")
            return False

    def save_metadata(self) -> bool:
        """保存索引元数据"""
        try:
            # 确保目录存在
            self.metadata_file.parent.mkdir(exist_ok=True, parents=True)

            # 保存元数据
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata.to_dict(), f, ensure_ascii=False, indent=2)

            print(f"索引元数据已保存到: {self.metadata_file}")
            return True

        except Exception as e:
            print(f"保存索引元数据失败: {e}")
            return False

    def load_metadata(self) -> bool:
        """加载索引元数据"""
        try:
            if not self.metadata_file.exists():
                return False

            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.metadata = VectorMetadata.from_dict(data)

            print(f"索引元数据已从 {self.metadata_file} 加载")
            return True

        except Exception as e:
            print(f"加载索引元数据失败: {e}")
            return False

    def _cache_embeddings(self, memories: List[DiscreteMemory]):
        """缓存嵌入向量"""
        try:
            # 确保目录存在
            self.embeddings_cache_file.parent.mkdir(exist_ok=True, parents=True)

            # 创建缓存数据
            cache_data = {
                'memories': {memory.id: memory.vector.tolist() for memory in memories},
                'cached_at': datetime.now().isoformat(),
                'total_memories': len(memories)
            }

            # 保存缓存
            with open(self.embeddings_cache_file, 'wb') as f:
                pickle.dump(cache_data, f)

            print(f"嵌入向量缓存已保存到: {self.embeddings_cache_file}")

        except Exception as e:
            print(f"缓存嵌入向量失败: {e}")

    def _load_embeddings_cache(self) -> Optional[Dict[str, Any]]:
        """加载嵌入向量缓存"""
        try:
            if not self.embeddings_cache_file.exists():
                return None

            with open(self.embeddings_cache_file, 'rb') as f:
                cache_data = pickle.load(f)

            print(f"嵌入向量缓存已从 {self.embeddings_cache_file} 加载")
            return cache_data

        except Exception as e:
            print(f"加载嵌入向量缓存失败: {e}")
            return None

    def _calculate_source_hash(self, memories: List[DiscreteMemory]) -> str:
        """计算源数据的哈希值"""
        # 基于记忆ID和内容计算哈希
        content = "".join([f"{memory.id}:{memory.content[:100]}" for memory in memories])
        return hashlib.md5(content.encode()).hexdigest()

    def can_rebuild(self, source_memories: List[DiscreteMemory] = None) -> bool:
        """检查是否可以从源数据重建索引"""
        # 检查索引文件是否存在
        if not self.index_file.exists():
            return False

        # 检查元数据是否存在
        if not self.metadata_file.exists():
            return False

        # 如果有源数据，验证哈希值
        if source_memories:
            current_hash = self._calculate_source_hash(source_memories)
            if current_hash != self.metadata.source_hash:
                print("源数据已更改，需要重建索引")
                return True  # 需要重建

        return True  # 可以重建或使用现有索引

    def search(self, query_vector: np.ndarray, top_k: int = 10) -> List[Tuple[str, float]]:
        """向量搜索"""
        if not self.is_loaded or self.faiss_index is None:
            print("索引未加载")
            return []

        if self.faiss_index.ntotal == 0:
            print("索引为空")
            return []

        try:
            # 归一化查询向量
            query_vector = query_vector.astype('float32').reshape(1, -1)
            faiss.normalize_L2(query_vector)

            # 执行搜索
            k = min(top_k, self.faiss_index.ntotal)
            scores, indices = self.faiss_index.search(query_vector, k)

            # 构建结果
            results = []
            for i, score in zip(indices[0], scores[0]):
                if i >= 0 and i < len(self.metadata.memory_ids):
                    memory_id = self.metadata.memory_ids[i]
                    results.append((memory_id, float(score)))

            return results

        except Exception as e:
            print(f"向量搜索失败: {e}")
            return []

    def add_memory(self, memory: DiscreteMemory) -> bool:
        """添加单个记忆到索引"""
        if not self.is_loaded or self.faiss_index is None:
            print("索引未加载，无法添加记忆")
            return False

        try:
            # 检查记忆是否已存在
            if memory.id in self.metadata.memory_ids:
                print(f"记忆 {memory.id} 已存在于索引中")
                return True

            # 准备向量
            vector = memory.vector.astype('float32').reshape(1, -1)
            faiss.normalize_L2(vector)

            # 添加到索引
            self.faiss_index.add(vector)

            # 更新元数据
            self.metadata.memory_ids.append(memory.id)
            self.metadata.total_vectors += 1
            self.metadata.updated_at = datetime.now().isoformat()

            # 保存更新
            self.save_index()
            self.save_metadata()

            print(f"记忆 {memory.id} 已添加到索引")
            return True

        except Exception as e:
            print(f"添加记忆到索引失败: {e}")
            return False

    def remove_memory(self, memory_id: str) -> bool:
        """从索引中移除记忆（标记为待移除）"""
        if memory_id not in self.metadata.memory_ids:
            print(f"记忆 {memory_id} 不在索引中")
            return False

        try:
            # 由于FAISS FlatIP索引不支持直接删除，我们标记为需要重建
            # 在实际应用中，可以考虑使用支持删除的索引类型，如IVF索引

            # 从元数据中移除
            index = self.metadata.memory_ids.index(memory_id)
            self.metadata.memory_ids.pop(index)
            self.metadata.total_vectors -= 1
            self.metadata.updated_at = datetime.now().isoformat()

            print(f"记忆 {memory_id} 已标记为待移除，将在下次重建时处理")

            # 保存元数据更新
            self.save_metadata()
            return True

        except Exception as e:
            print(f"移除记忆失败: {e}")
            return False

    def get_index_info(self) -> Dict[str, Any]:
        """获取索引信息"""
        info = {
            'is_loaded': self.is_loaded,
            'total_vectors': self.metadata.total_vectors,
            'dimension': self.metadata.dimension,
            'index_type': self.metadata.index_type,
            'created_at': self.metadata.created_at,
            'updated_at': self.metadata.updated_at,
            'index_file_exists': self.index_file.exists(),
            'metadata_file_exists': self.metadata_file.exists(),
            'embeddings_cache_exists': self.embeddings_cache_file.exists()
        }
        return info

    def rebuild_if_needed(self, source_memories: List[DiscreteMemory]) -> bool:
        """如果需要则重建索引"""
        if not self.can_rebuild(source_memories):
            print("无法重建索引，缺少必要的文件或数据")
            return False

        # 检查源数据是否已更改
        current_hash = self._calculate_source_hash(source_memories)
        if current_hash == self.metadata.source_hash and self.is_loaded:
            print("源数据未更改，使用现有索引")
            return True

        print("源数据已更改或索引不存在，开始重建...")
        return self.build_index(source_memories, force_rebuild=True)

    def export_index_data(self) -> Dict[str, Any]:
        """导出索引数据用于备份"""
        try:
            export_data = {
                'metadata': self.metadata.to_dict(),
                'exported_at': datetime.now().isoformat(),
                'index_path': str(self.index_path),
                'file_sizes': {
                    'index_file': self.index_file.stat().st_size if self.index_file.exists() else 0,
                    'metadata_file': self.metadata_file.stat().st_size if self.metadata_file.exists() else 0,
                    'embeddings_cache': self.embeddings_cache_file.stat().st_size if self.embeddings_cache_file.exists() else 0
                }
            }
            return export_data

        except Exception as e:
            print(f"导出索引数据失败: {e}")
            return {}

    def cleanup_old_files(self, days_threshold: int = 30):
        """清理旧的索引文件"""
        try:
            cutoff_time = datetime.now().timestamp() - (days_threshold * 24 * 3600)

            # 清理旧的备份文件
            backup_patterns = ["*.faiss.bak", "*.json.bak", "*.pkl.bak"]

            for pattern in backup_patterns:
                for file_path in self.index_path.rglob(pattern):
                    if file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                        print(f"已删除旧备份文件: {file_path}")

        except Exception as e:
            print(f"清理旧文件失败: {e}")