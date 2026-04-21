#!/usr/bin/env python3
"""
MemoryBrain Knowledge Evolution
智能知识进化和聚类算法
"""

import spacy
import numpy as np
from typing import List, Dict, Set, Tuple, Optional
from collections import defaultdict, Counter
from sklearn.cluster import DBSCAN, AgglomerativeClustering
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx

from core.data_models import DiscreteMemory, KnowledgeCluster


class NLPEngine:
    """NLP处理引擎"""

    def __init__(self, model_name: str = "en_core_web_sm"):
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            print(f"NLP模型 {model_name} 未找到，使用简单分词")
            self.nlp = None

    def extract_entities(self, text: str) -> List[str]:
        """提取命名实体"""
        if self.nlp is None:
            # 简单分词作为回退
            words = text.lower().split()
            return [w for w in words if len(w) > 2 and w.isalpha()]

        doc = self.nlp(text)
        entities = []

        # 提取命名实体
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'GPE', 'PRODUCT', 'EVENT']:
                entities.append(ent.text.lower())

        # 提取名词短语
        for chunk in doc.noun_chunks:
            if len(chunk.text) > 2:
                entities.append(chunk.text.lower())

        return list(set(entities))

    def extract_keywords(self, text: str, top_k: int = 10) -> List[str]:
        """提取关键词"""
        if self.nlp is None:
            words = text.lower().split()
            return [w for w in words if len(w) > 2 and w.isalpha()][:top_k]

        doc = self.nlp(text)
        keywords = []

        # 提取重要的词（名词、动词、形容词）
        for token in doc:
            if (not token.is_stop and not token.is_punct and
                token.pos_ in ['NOUN', 'VERB', 'ADJ'] and len(token.text) > 2):
                keywords.append(token.lemma_.lower())

        return list(set(keywords))[:top_k]

    def compute_semantic_similarity(self, text1: str, text2: str) -> float:
        """计算语义相似度"""
        if self.nlp is None:
            # 简单的词重叠相似度
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            if not words1 or not words2:
                return 0.0
            return len(words1 & words2) / len(words1 | words2)

        doc1 = self.nlp(text1)
        doc2 = self.nlp(text2)
        return float(doc1.similarity(doc2))


class KnowledgeEvolver:
    """知识进化器 - 增强的NLP处理"""

    def __init__(self, nlp_model: str = "en_core_web_sm"):
        self.nlp_engine = NLPEngine(nlp_model)
        self.clusters = {}

    def evolve(self, memories: List[DiscreteMemory]) -> List[KnowledgeCluster]:
        """知识进化 - 定理2.1 (增强版)"""
        if not memories:
            return []

        # 1. 实体提取和关系发现
        entities = self._extract_entities(memories)
        relationships = self._discover_relationships(memories, entities)

        # 2. 基于语义的聚类
        clusters = self._semantic_clustering(memories, entities, relationships)

        # 3. 知识图谱构建
        knowledge_graph = self._build_knowledge_graph(entities, relationships)

        # 4. 聚类优化
        optimized_clusters = self._optimize_clusters(clusters, knowledge_graph, memories)

        return optimized_clusters

    def _extract_entities(self, memories: List[DiscreteMemory]) -> List[str]:
        """增强的实体提取"""
        all_entities = set()

        for memory in memories:
            entities = self.nlp_engine.extract_entities(memory.content)
            keywords = self.nlp_engine.extract_keywords(memory.content)
            all_entities.update(entities)
            all_entities.update(keywords)

        return list(all_entities)

    def _discover_relationships(self, memories: List[DiscreteMemory],
                              entities: List[str]) -> List[Tuple[str, str, str]]:
        """增强的关系发现"""
        relationships = []
        entity_contexts = defaultdict(list)

        # 收集实体上下文
        for memory in memories:
            doc_entities = self.nlp_engine.extract_entities(memory.content)
            for entity in doc_entities:
                entity_contexts[entity].append(memory.content)

        # 发现共现关系
        for i, entity1 in enumerate(entities):
            for entity2 in entities[i+1:]:
                # 计算共现频率
                co_occurrence = 0
                total_contexts = 0

                for context in entity_contexts[entity1]:
                    total_contexts += 1
                    if entity2 in context.lower():
                        co_occurrence += 1

                for context in entity_contexts[entity2]:
                    if entity1 not in entity_contexts or context not in entity_contexts[entity1]:
                        total_contexts += 1
                        if entity1 in context.lower():
                            co_occurrence += 1

                # 如果共现频率超过阈值，建立关系
                if total_contexts > 0 and co_occurrence / total_contexts > 0.3:
                    relationship_type = self._infer_relationship_type(entity1, entity2, entity_contexts)
                    relationships.append((entity1, relationship_type, entity2))

        return relationships

    def _infer_relationship_type(self, entity1: str, entity2: str,
                                contexts: Dict[str, List[str]]) -> str:
        """推断关系类型"""
        # 简化的关系类型推断
        common_contexts = []
        for context in contexts[entity1]:
            if entity2 in context.lower():
                common_contexts.append(context)

        if not common_contexts:
            return "related_to"

        # 基于关键词的关系推断
        context_text = " ".join(common_contexts).lower()

        if any(word in context_text for word in ["是", "包括", "包含", "属于"]):
            return "is_a"
        elif any(word in context_text for word in ["使用", "应用", "利用"]):
            return "uses"
        elif any(word in context_text for word in ["导致", "造成", "影响"]):
            return "causes"
        elif any(word in context_text for word in ["对比", "比较", "类似"]):
            return "similar_to"
        else:
            return "related_to"

    def _semantic_clustering(self, memories: List[DiscreteMemory],
                           entities: List[str],
                           relationships: List[Tuple[str, str, str]]) -> List[KnowledgeCluster]:
        """基于语义的聚类"""
        if len(memories) < 2:
            return []

        # 准备聚类数据
        vectors = np.array([memory.vector for memory in memories])

        # 使用DBSCAN进行密度聚类
        clustering = DBSCAN(eps=0.3, min_samples=2, metric='cosine')
        cluster_labels = clustering.fit_predict(vectors)

        # 构建聚类
        clusters = []
        unique_labels = set(cluster_labels)

        for label in unique_labels:
            if label == -1:  # 噪声点
                continue

            # 获取该聚类的记忆
            cluster_memories = []
            for i, memory_label in enumerate(cluster_labels):
                if memory_label == label:
                    cluster_memories.append(memories[i])

            if len(cluster_memories) >= 2:  # 至少需要2个记忆
                cluster = self._create_cluster_from_memories(
                    cluster_memories, entities, relationships, f"cluster_{label}"
                )
                clusters.append(cluster)

        return clusters

    def _create_cluster_from_memories(self, memories: List[DiscreteMemory],
                                    entities: List[str],
                                    relationships: List[Tuple[str, str, str]],
                                    cluster_id: str) -> KnowledgeCluster:
        """从记忆创建聚类"""
        # 提取聚类中的实体
        cluster_entities = set()
        for memory in memories:
            memory_entities = self.nlp_engine.extract_entities(memory.content)
            cluster_entities.update(memory_entities)

        # 过滤相关关系
        cluster_relationships = [
            rel for rel in relationships
            if rel[0] in cluster_entities and rel[2] in cluster_entities
        ]

        # 生成聚类摘要
        all_content = " ".join([memory.content for memory in memories])
        keywords = self.nlp_engine.extract_keywords(all_content, 5)
        summary = f"涉及 {', '.join(keywords[:3])} 等相关主题"

        # 计算置信度
        confidence = min(0.9, len(memories) / 10.0)  # 基于记忆数量

        return KnowledgeCluster(
            id=cluster_id,
            entities=list(cluster_entities),
            relationships=cluster_relationships,
            summary=summary,
            confidence=confidence,
            source_memories=[memory.id for memory in memories]
        )

    def _build_knowledge_graph(self, entities: List[str],
                             relationships: List[Tuple[str, str, str]]) -> nx.DiGraph:
        """构建知识图谱"""
        graph = nx.DiGraph()

        # 添加节点
        for entity in entities:
            graph.add_node(entity, type="entity")

        # 添加边
        for subject, relation, object in relationships:
            graph.add_edge(subject, object, relation=relation)

        return graph

    def _optimize_clusters(self, clusters: List[KnowledgeCluster],
                          knowledge_graph: nx.DiGraph,
                          memories: List[DiscreteMemory]) -> List[KnowledgeCluster]:
        """聚类优化"""
        if not clusters:
            return []

        # 1. 合并相似聚类
        merged_clusters = self._merge_similar_clusters(clusters, knowledge_graph)

        # 2. 基于知识图谱增强聚类
        enhanced_clusters = []
        for cluster in merged_clusters:
            # 添加图谱中的相关实体
            enhanced_entities = set(cluster.entities)
            for entity in cluster.entities:
                if entity in knowledge_graph:
                    # 添加直接相关的实体
                    neighbors = list(knowledge_graph.neighbors(entity))
                    enhanced_entities.update(neighbors[:3])  # 限制数量

            # 更新聚类
            enhanced_cluster = KnowledgeCluster(
                id=cluster.id,
                entities=list(enhanced_entities),
                relationships=cluster.relationships,
                summary=cluster.summary,
                confidence=cluster.confidence,
                source_memories=cluster.source_memories
            )
            enhanced_clusters.append(enhanced_cluster)

        return enhanced_clusters

    def _merge_similar_clusters(self, clusters: List[KnowledgeCluster],
                               knowledge_graph: nx.DiGraph) -> List[KnowledgeCluster]:
        """合并相似聚类"""
        if len(clusters) <= 1:
            return clusters

        merged = []
        used_clusters = set()

        for i, cluster1 in enumerate(clusters):
            if i in used_clusters:
                continue

            current_cluster = cluster1
            used_clusters.add(i)

            # 查找相似聚类
            for j, cluster2 in enumerate(clusters[i+1:], i+1):
                if j in used_clusters:
                    continue

                # 计算聚类相似度
                similarity = self._compute_cluster_similarity(cluster1, cluster2)
                if similarity > 0.6:  # 相似度阈值
                    # 合并聚类
                    current_cluster = self._merge_two_clusters(current_cluster, cluster2)
                    used_clusters.add(j)

            merged.append(current_cluster)

        return merged

    def _compute_cluster_similarity(self, cluster1: KnowledgeCluster,
                                  cluster2: KnowledgeCluster) -> float:
        """计算聚类相似度"""
        entities1 = set(cluster1.entities)
        entities2 = set(cluster2.entities)

        if not entities1 or not entities2:
            return 0.0

        # 基于实体重叠的相似度
        overlap = len(entities1 & entities2)
        union = len(entities1 | entities2)

        return overlap / union if union > 0 else 0.0

    def _merge_two_clusters(self, cluster1: KnowledgeCluster,
                           cluster2: KnowledgeCluster) -> KnowledgeCluster:
        """合并两个聚类"""
        merged_entities = list(set(cluster1.entities + cluster2.entities))
        merged_relationships = list(set(cluster1.relationships + cluster2.relationships))
        merged_memories = list(set(cluster1.source_memories + cluster2.source_memories))

        # 生成新的摘要
        new_summary = f"合并聚类: {cluster1.summary} + {cluster2.summary}"

        # 计算平均置信度
        avg_confidence = (cluster1.confidence + cluster2.confidence) / 2

        return KnowledgeCluster(
            id=f"{cluster1.id}_{cluster2.id}",
            entities=merged_entities,
            relationships=merged_relationships,
            summary=new_summary,
            confidence=avg_confidence,
            source_memories=merged_memories
        )