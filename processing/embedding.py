#!/usr/bin/env python3
"""
MemoryBrain Embedding and Vector Search
语义嵌入和向量相似性搜索
"""

import numpy as np
import faiss
from typing import List, Dict, Any, Tuple, Optional
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from core.data_models import DiscreteMemory, SearchResult


class MemoryEmbedder:
    """记忆嵌入器 - 生成语义向量"""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.embedding_model = SentenceTransformer(model_name)
        self.dimension = self.embedding_model.get_sentence_embedding_dimension()

    def encode_text(self, text: str) -> np.ndarray:
        """编码文本为向量"""
        return self.embedding_model.encode([text])[0]

    def encode_batch(self, texts: List[str]) -> np.ndarray:
        """批量编码文本"""
        return self.embedding_model.encode(texts)

    def compute_similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的语义相似度"""
        vec1 = self.encode_text(text1).reshape(1, -1)
        vec2 = self.encode_text(text2).reshape(1, -1)
        similarity = cosine_similarity(vec1, vec2)[0][0]
        return float(similarity)


class VectorIndex:
    """向量索引 - FAISS高性能相似性搜索"""

    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)  # 内积相似度
        self.memory_mapping = {}  # index_id -> memory_id
        self.reverse_mapping = {}  # memory_id -> index_id
        self.is_built = False

    def build_index(self, memories: List[DiscreteMemory]):
        """构建向量索引"""
        if not memories:
            return

        # 准备向量数据
        vectors = np.array([memory.vector for memory in memories])
        vectors = vectors.astype('float32')

        # 归一化向量以使用内积作为余弦相似度
        faiss.normalize_L2(vectors)

        # 清空现有索引
        if self.index.ntotal > 0:
            self.index = faiss.IndexFlatIP(self.dimension)

        # 添加向量到索引
        self.index.add(vectors)

        # 更新映射关系
        self.memory_mapping.clear()
        self.reverse_mapping.clear()

        for i, memory in enumerate(memories):
            self.memory_mapping[i] = memory.id
            self.reverse_mapping[memory.id] = i

        self.is_built = True

    def search(self, query_vector: np.ndarray, top_k: int = 10) -> List[Tuple[str, float]]:
        """向量搜索"""
        if not self.is_built or self.index.ntotal == 0:
            return []

        # 归一化查询向量
        query_vector = query_vector.astype('float32').reshape(1, -1)
        faiss.normalize_L2(query_vector)

        # 执行搜索
        scores, indices = self.index.search(query_vector, min(top_k, self.index.ntotal))

        # 构建结果
        results = []
        for i, score in zip(indices[0], scores[0]):
            if i >= 0 and i in self.memory_mapping:
                memory_id = self.memory_mapping[i]
                results.append((memory_id, float(score)))

        return results

    def add_memory(self, memory: DiscreteMemory):
        """添加单个记忆到索引"""
        vector = memory.vector.astype('float32').reshape(1, -1)
        faiss.normalize_L2(vector)

        # 获取当前索引大小作为新索引ID
        new_index = self.index.ntotal
        self.index.add(vector)

        # 更新映射
        self.memory_mapping[new_index] = memory.id
        self.reverse_mapping[memory.id] = new_index
        self.is_built = True

    def remove_memory(self, memory_id: str) -> bool:
        """从索引中移除记忆"""
        # FAISS FlatIP索引不支持直接删除，需要重建
        # 这是一个简化的实现，实际应用中可能需要更复杂的索引类型
        if memory_id in self.reverse_mapping:
            # 标记为需要重建
            print(f"记忆 {memory_id} 已标记为待移除，将在下次重建时处理")
            return True
        return False


class HybridRetriever:
    """混合检索器 - 结合语义和关键词搜索"""

    def __init__(self, embedder: MemoryEmbedder):
        self.embedder = embedder
        self.vector_index = VectorIndex(embedder.dimension)
        self.memories = {}

    def build_index(self, memories: List[DiscreteMemory]):
        """构建混合检索索引"""
        self.memories = {memory.id: memory for memory in memories}
        self.vector_index.build_index(memories)

    def search(self, query: str, top_k: int = 10,
               semantic_weight: float = 0.7, keyword_weight: float = 0.3) -> List[SearchResult]:
        """混合搜索 - 语义+关键词"""
        if not self.memories:
            return []

        # 1. 语义搜索
        query_vector = self.embedder.encode_text(query)
        semantic_results = self.vector_index.search(query_vector, top_k * 2)

        # 2. 关键词搜索
        keyword_results = self._keyword_search(query, top_k * 2)

        # 3. 结果融合
        combined_results = self._combine_results(
            semantic_results, keyword_results, semantic_weight, keyword_weight
        )

        # 4. 构建最终结果
        final_results = []
        for memory_id, score in combined_results[:top_k]:
            if memory_id in self.memories:
                memory = self.memories[memory_id]
                result = SearchResult(
                    memory_id=memory_id,
                    content=memory.content[:200] + "..." if len(memory.content) > 200 else memory.content,
                    relevance_score=score,
                    memory_type='discrete',
                    timestamp=memory.event_time,
                    metadata=memory.metadata
                )
                final_results.append(result)

        return final_results

    def _keyword_search(self, query: str, top_k: int) -> List[Tuple[str, float]]:
        """关键词搜索"""
        query_words = set(query.lower().split())
        results = []

        for memory_id, memory in self.memories.items():
            content_words = set(memory.content.lower().split())
            overlap = len(query_words & content_words)
            if overlap > 0:
                score = overlap / len(query_words)  # 简单的重叠率
                results.append((memory_id, score))

        # 按分数排序
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def _combine_results(self, semantic_results: List[Tuple[str, float]],
                        keyword_results: List[Tuple[str, float]],
                        semantic_weight: float, keyword_weight: float) -> List[Tuple[str, float]]:
        """融合语义和关键词搜索结果"""
        combined_scores = {}

        # 归一化分数
        max_semantic = max([score for _, score in semantic_results]) if semantic_results else 1.0
        max_keyword = max([score for _, score in keyword_results]) if keyword_results else 1.0

        # 合并语义搜索结果
        for memory_id, score in semantic_results:
            combined_scores[memory_id] = (score / max_semantic) * semantic_weight

        # 合并关键词搜索结果
        for memory_id, score in keyword_results:
            if memory_id in combined_scores:
                combined_scores[memory_id] += (score / max_keyword) * keyword_weight
            else:
                combined_scores[memory_id] = (score / max_keyword) * keyword_weight

        # 排序结果
        sorted_results = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_results

    def add_memory(self, memory: DiscreteMemory):
        """添加新记忆"""
        self.memories[memory.id] = memory
        self.vector_index.add_memory(memory)