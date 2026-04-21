#!/usr/bin/env python3
"""
MemoryBrain 文件夹存储系统 - 物理层记忆管理
将三层记忆架构完全转换为文件夹+Markdown+JSON的物理存储结构
"""

import os
import json
import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
import uuid
import shutil
import hashlib

@dataclass
class DiscreteMemory:
    """离散记忆单元"""
    id: str
    content: str
    title: str
    event_time: datetime
    ingestion_time: datetime
    metadata: Dict[str, Any]
    tags: List[str]
    source_file: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        data = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'event_time': self.event_time.isoformat(),
            'ingestion_time': self.ingestion_time.isoformat(),
            'metadata': self.metadata,
            'tags': self.tags,
            'source_file': self.source_file
        }
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DiscreteMemory':
        """从字典创建实例"""
        data['event_time'] = datetime.fromisoformat(data['event_time'])
        data['ingestion_time'] = datetime.fromisoformat(data['ingestion_time'])
        return cls(**data)

@dataclass
class KnowledgeCluster:
    """知识聚类"""
    id: str
    name: str
    entities: List[str]
    relationships: List[Dict[str, str]]
    summary: str
    confidence: float
    source_memories: List[str]
    created_time: datetime
    last_updated: datetime

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'id': self.id,
            'name': self.name,
            'entities': self.entities,
            'relationships': self.relationships,
            'summary': self.summary,
            'confidence': self.confidence,
            'source_memories': self.source_memories,
            'created_time': self.created_time.isoformat(),
            'last_updated': self.last_updated.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'KnowledgeCluster':
        """从字典创建实例"""
        data['created_time'] = datetime.fromisoformat(data['created_time'])
        data['last_updated'] = datetime.fromisoformat(data['last_updated'])
        return cls(**data)

@dataclass
class ContextualMemory:
    """情境记忆"""
    id: str
    title: str
    what: str
    where: str
    who: List[str]
    why: str
    how: str
    context_time: datetime
    source_cluster: str
    related_memories: List[str]
    importance: str = "medium"
    status: str = "active"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'id': self.id,
            'title': self.title,
            'what': self.what,
            'where': self.where,
            'who': self.who,
            'why': self.why,
            'how': self.how,
            'context_time': self.context_time.isoformat(),
            'source_cluster': self.source_cluster,
            'related_memories': self.related_memories,
            'importance': self.importance,
            'status': self.status
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ContextualMemory':
        """从字典创建实例"""
        data['context_time'] = datetime.fromisoformat(data['context_time'])
        return cls(**data)

class FolderMemorySystem:
    """文件夹记忆管理系统"""

    def __init__(self, root_path: str):
        self.root_path = Path(root_path)
        self.discrete_path = self.root_path / "discrete_memories"
        self.evolution_path = self.root_path / "knowledge_clusters"
        self.context_path = self.root_path / "contextual_memories"
        self.metadata_path = self.root_path / "system_metadata"

        # 内存缓存
        self.discrete_memories = {}  # id -> DiscreteMemory
        self.knowledge_clusters = {}  # id -> KnowledgeCluster
        self.contextual_memories = {}  # id -> ContextualMemory

        # 初始化文件夹结构
        self._init_folder_structure()
        self._load_all_memories()

    def _init_folder_structure(self):
        """初始化文件夹结构"""
        # 创建主文件夹
        self.root_path.mkdir(exist_ok=True)

        # 创建三层架构文件夹
        self.discrete_path.mkdir(exist_ok=True)
        self.evolution_path.mkdir(exist_ok=True)
        self.context_path.mkdir(exist_ok=True)
        self.metadata_path.mkdir(exist_ok=True)

        # 创建说明文件
        self._create_readme()

        # 创建索引文件
        self._create_index_files()

    def _create_readme(self):
        """创建系统说明文件"""
        readme_content = """# MemoryBrain 物理层记忆系统

## 📁 文件夹结构

### discrete_memories/
- 存储原始对话记忆 (Markdown + JSON 元数据)
- 每个记忆一个文件夹，包含 .md 和 .json 文件

### knowledge_clusters/
- 存储知识聚类 (Markdown + YAML 配置)
- 自动生成的知识组织结构

### contextual_memories/
- 存储情境记忆 (Markdown + JSON 元数据)
- 完整的事件记忆记录

### system_metadata/
- 系统元数据文件
- 索引和统计信息

## 🏗️ 三层记忆架构

1. **离散层** - 原始记忆存储
2. **进化层** - 知识聚类整合
3. **情境层** - 完整事件记忆

## 🔄 使用方式

- 直接复制整个文件夹即可迁移记忆
- 每个子文件夹都可以独立备份
- 支持增量更新和同步
"""

        readme_file = self.root_path / "README.md"
        if not readme_file.exists():
            with open(readme_file, 'w', encoding='utf-8') as f:
                f.write(readme_content)

    def _create_index_files(self):
        """创建索引文件"""
        # 离散记忆索引
        discrete_index = self.metadata_path / "discrete_index.json"
        if not discrete_index.exists():
            with open(discrete_index, 'w') as f:
                json.dump({"memories": [], "last_updated": datetime.now().isoformat()}, f)

        # 知识聚类索引
        cluster_index = self.metadata_path / "cluster_index.json"
        if not cluster_index.exists():
            with open(cluster_index, 'w') as f:
                json.dump({"clusters": [], "last_updated": datetime.now().isoformat()}, f)

        # 情境记忆索引
        context_index = self.metadata_path / "context_index.json"
        if not context_index.exists():
            with open(context_index, 'w') as f:
                json.dump({"contexts": [], "last_updated": datetime.now().isoformat()}, f)

    def _get_memory_folder_name(self, memory_id: str) -> str:
        """生成记忆文件夹名"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{timestamp}_{memory_id[:8]}"

    def _save_discrete_memory(self, memory: DiscreteMemory) -> str:
        """保存离散记忆到文件夹"""
        # 创建记忆文件夹
        folder_name = self._get_memory_folder_name(memory.id)
        memory_folder = self.discrete_path / folder_name
        memory_folder.mkdir(exist_ok=True)

        # 保存 Markdown 文件
        md_content = f"""# {memory.title}

## 📅 基本信息

- **记忆ID**: {memory.id}
- **事件时间**: {memory.event_time.strftime('%Y-%m-%d %H:%M:%S')}
- **摄入时间**: {memory.ingestion_time.strftime('%Y-%m-%d %H:%M:%S')}
- **标签**: {', '.join(memory.tags)}

## 📝 对话内容

{memory.content}

## 🏷️ 元数据

```json
{json.dumps(memory.metadata, ensure_ascii=False, indent=2)}
```

---

*此记忆由 MemoryBrain 系统自动生成和管理*
"""

        md_file = memory_folder / "memory.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

        # 保存 JSON 元数据文件
        json_file = memory_folder / "metadata.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(memory.to_dict(), f, ensure_ascii=False, indent=2)

        # 更新索引
        self._update_discrete_index(memory)

        # 更新内存缓存
        self.discrete_memories[memory.id] = memory
        memory.source_file = str(md_file)

        return str(memory_folder)

    def _save_knowledge_cluster(self, cluster: KnowledgeCluster) -> str:
        """保存知识聚类到文件夹"""
        # 创建聚类文件夹
        folder_name = f"cluster_{cluster.id[:8]}"
        cluster_folder = self.evolution_path / folder_name
        cluster_folder.mkdir(exist_ok=True)

        # 保存 Markdown 文件
        md_content = f"""# 知识聚类: {cluster.name}

## 📊 聚类信息

- **聚类ID**: {cluster.id}
- **创建时间**: {cluster.created_time.strftime('%Y-%m-%d %H:%M:%S')}
- **最后更新**: {cluster.last_updated.strftime('%Y-%m-%d %H:%M:%S')}
- **置信度**: {cluster.confidence:.2f}

## 🎯 聚类摘要

{cluster.summary}

## 🏗️ 包含实体

{self._format_list_as_markdown(cluster.entities)}

## 🔗 关系网络

{self._format_relationships_as_markdown(cluster.relationships)}

## 📚 源记忆

{self._format_memory_references(cluster.source_memories)}

---

*此聚类由 MemoryBrain 系统自动发现和组织*
"""

        md_file = cluster_folder / "cluster.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

        # 保存 YAML 配置文件
        yaml_file = cluster_folder / "config.yaml"
        with open(yaml_file, 'w', encoding='utf-8') as f:
            yaml.dump(cluster.to_dict(), f, allow_unicode=True, indent=2)

        # 更新索引
        self._update_cluster_index(cluster)

        # 更新内存缓存
        self.knowledge_clusters[cluster.id] = cluster

        return str(cluster_folder)

    def _save_contextual_memory(self, context: ContextualMemory) -> str:
        """保存情境记忆到文件夹"""
        # 创建情境文件夹
        folder_name = f"context_{context.id[:8]}"
        context_folder = self.context_path / folder_name
        context_folder.mkdir(exist_ok=True)

        # 保存 Markdown 文件
        md_content = f"""# 情境记忆: {context.title}

## 📖 事件概述

**{context.what}**

## 🕐 时空信息

- **发生时间**: {context.context_time.strftime('%Y-%m-%d %H:%M:%S')}
- **发生地点**: {context.where}
- **参与人员**: {', '.join(context.who)}
- **重要性**: {context.importance}
- **状态**: {context.status}

## 🤔 深度分析

### 为什么发生
{context.why}

### 如何发生
{context.how}

## 🔗 相关记忆

{self._format_memory_references(context.related_memories)}

## 🏷️ 源知识聚类

- 源聚类: {context.source_cluster}

---

*此情境记忆由 MemoryBrain 系统自动构建*
"""

        md_file = context_folder / "context.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

        # 保存 JSON 元数据文件
        json_file = context_folder / "metadata.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(context.to_dict(), f, ensure_ascii=False, indent=2)

        # 更新索引
        self._update_context_index(context)

        # 更新内存缓存
        self.contextual_memories[context.id] = context

        return str(context_folder)

    def _format_list_as_markdown(self, items: List[str]) -> str:
        """格式化列表为 Markdown"""
        if not items:
            return "*暂无数据*"
        return '\n'.join(f"- {item}" for item in items)

    def _format_relationships_as_markdown(self, relationships: List[Dict[str, str]]) -> str:
        """格式化关系为 Markdown"""
        if not relationships:
            return "*暂无关系*"
        return '\n'.join(
            f"- **{rel.get('subject', '未知')}** → {rel.get('relation', '相关')} → **{rel.get('object', '未知')}**"
            for rel in relationships
        )

    def _format_memory_references(self, memory_ids: List[str]) -> str:
        """格式化记忆引用"""
        if not memory_ids:
            return "*暂无相关记忆*"
        return '\n'.join(f"- `{mem_id}`" for mem_id in memory_ids)

    def _update_discrete_index(self, memory: DiscreteMemory):
        """更新离散记忆索引"""
        index_file = self.metadata_path / "discrete_index.json"
        with open(index_file, 'r') as f:
            index_data = json.load(f)

        # 添加或更新记忆条目
        memory_entry = {
            'id': memory.id,
            'title': memory.title,
            'event_time': memory.event_time.isoformat(),
            'folder': memory.source_file,
            'tags': memory.tags
        }

        # 移除旧的条目（如果存在）
        index_data['memories'] = [
            m for m in index_data['memories'] if m['id'] != memory.id
        ]
        index_data['memories'].append(memory_entry)
        index_data['last_updated'] = datetime.now().isoformat()

        with open(index_file, 'w') as f:
            json.dump(index_data, f, ensure_ascii=False, indent=2)

    def _update_cluster_index(self, cluster: KnowledgeCluster):
        """更新聚类索引"""
        index_file = self.metadata_path / "cluster_index.json"
        with open(index_file, 'r') as f:
            index_data = json.load(f)

        cluster_entry = {
            'id': cluster.id,
            'name': cluster.name,
            'created_time': cluster.created_time.isoformat(),
            'confidence': cluster.confidence
        }

        index_data['clusters'] = [
            c for c in index_data['clusters'] if c['id'] != cluster.id
        ]
        index_data['clusters'].append(cluster_entry)
        index_data['last_updated'] = datetime.now().isoformat()

        with open(index_file, 'w') as f:
            json.dump(index_data, f, ensure_ascii=False, indent=2)

    def _update_context_index(self, context: ContextualMemory):
        """更新情境索引"""
        index_file = self.metadata_path / "context_index.json"
        with open(index_file, 'r') as f:
            index_data = json.load(f)

        context_entry = {
            'id': context.id,
            'title': context.title,
            'context_time': context.context_time.isoformat(),
            'importance': context.importance
        }

        index_data['contexts'] = [
            c for c in index_data['contexts'] if c['id'] != context.id
        ]
        index_data['contexts'].append(context_entry)
        index_data['last_updated'] = datetime.now().isoformat()

        with open(index_file, 'w') as f:
            json.dump(index_data, f, ensure_ascii=False, indent=2)

    def _load_all_memories(self):
        """加载所有记忆数据"""
        self._load_discrete_memories()
        self._load_knowledge_clusters()
        self._load_contextual_memories()

    def _load_discrete_memories(self):
        """加载离散记忆"""
        for folder in self.discrete_path.iterdir():
            if folder.is_dir():
                json_file = folder / "metadata.json"
                if json_file.exists():
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    memory = DiscreteMemory.from_dict(data)
                    self.discrete_memories[memory.id] = memory

    def _load_knowledge_clusters(self):
        """加载知识聚类"""
        for folder in self.evolution_path.iterdir():
            if folder.is_dir():
                yaml_file = folder / "config.yaml"
                if yaml_file.exists():
                    with open(yaml_file, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                    cluster = KnowledgeCluster.from_dict(data)
                    self.knowledge_clusters[cluster.id] = cluster

    def _load_contextual_memories(self):
        """加载情境记忆"""
        for folder in self.context_path.iterdir():
            if folder.is_dir():
                json_file = folder / "metadata.json"
                if json_file.exists():
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    context = ContextualMemory.from_dict(data)
                    self.contextual_memories[context.id] = context

    def ingest_conversation(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """摄入新的对话记忆"""
        if metadata is None:
            metadata = {}

        # 生成记忆ID
        memory_id = str(uuid.uuid4())

        # 提取标题（取第一行或前50个字符）
        lines = content.strip().split('\n')
        title = lines[0][:50] if lines else "未命名记忆"
        if len(title) == 50:
            title += "..."

        # 提取标签
        tags = self._extract_tags(content, metadata)

        # 创建离散记忆
        current_time = datetime.now()
        memory = DiscreteMemory(
            id=memory_id,
            title=title,
            content=content,
            event_time=current_time,
            ingestion_time=current_time,
            metadata=metadata,
            tags=tags
        )

        # 保存到文件夹
        folder_path = self._save_discrete_memory(memory)
        print(f"✅ 离散记忆已保存: {folder_path}")

        # 触发知识进化
        self._evolve_knowledge()

        return memory_id

    def _extract_tags(self, content: str, metadata: Dict[str, Any]) -> List[str]:
        """提取标签"""
        tags = []

        # 从元数据中提取
        if 'platform' in metadata:
            tags.append(f"平台:{metadata['platform']}")
        if 'topic' in metadata:
            tags.append(f"主题:{metadata['topic']}")
        if 'importance' in metadata:
            tags.append(f"重要性:{metadata['importance']}")

        # 从内容中提取关键词
        content_lower = content.lower()
        if any(word in content_lower for word in ['人工智能', 'AI', '机器学习']):
            tags.append("AI技术")
        if any(word in content_lower for word in ['学习', '教育', '课程']):
            tags.append("学习")
        if any(word in content_lower for word in ['工作', '项目', '任务']):
            tags.append("工作")

        return list(set(tags))  # 去重

    def _evolve_knowledge(self):
        """知识进化处理"""
        if len(self.discrete_memories) < 2:
            return

        # 简单的知识聚类逻辑
        clusters = self._perform_clustering()
        for cluster in clusters:
            self._save_knowledge_cluster(cluster)
            print(f"🧠 知识聚类已创建: {cluster.name}")

        # 构建情境记忆
        if clusters:
            contexts = self._build_contextual_memories(clusters)
            for context in contexts:
                self._save_contextual_memory(context)
                print(f"📖 情境记忆已创建: {context.title}")

    def _perform_clustering(self) -> List[KnowledgeCluster]:
        """执行聚类分析"""
        # 简化的聚类逻辑：基于标签和关键词
        tag_groups = {}

        for memory in self.discrete_memories.values():
            for tag in memory.tags:
                if tag not in tag_groups:
                    tag_groups[tag] = []
                tag_groups[tag].append(memory)

        clusters = []
        for tag, memories in tag_groups.items():
            if len(memories) >= 2:  # 至少2个记忆才形成聚类
                cluster_id = str(uuid.uuid4())
                current_time = datetime.now()

                # 提取实体
                entities = list(set().union(*[m.tags for m in memories]))

                # 创建简单关系
                relationships = []
                for i, m1 in enumerate(memories):
                    for m2 in memories[i+1:]:
                        relationships.append({
                            'subject': m1.title[:20],
                            'relation': '相关对话',
                            'object': m2.title[:20]
                        })

                cluster = KnowledgeCluster(
                    id=cluster_id,
                    name=f"{tag}相关聚类",
                    entities=entities,
                    relationships=relationships,
                    summary=f"包含 {len(memories)} 个相关的{tag}记忆",
                    confidence=0.8,
                    source_memories=[m.id for m in memories],
                    created_time=current_time,
                    last_updated=current_time
                )

                clusters.append(cluster)

        return clusters

    def _build_contextual_memories(self, clusters: List[KnowledgeCluster]) -> List[ContextualMemory]:
        """构建情境记忆"""
        contexts = []

        for cluster in clusters:
            # 为每个聚类创建一个情境记忆
            context_id = str(uuid.uuid4())

            # 分析聚类内容
            source_memories = [
                self.discrete_memories[mem_id]
                for mem_id in cluster.source_memories
                if mem_id in self.discrete_memories
            ]

            if not source_memories:
                continue

            # 提取情境要素
            what = f"讨论了{cluster.name}相关话题"
            where = "在线对话环境"
            who = list(set().union(*[
                m.metadata.get('participants', ['用户', 'AI助手'])
                for m in source_memories
                if 'participants' in m.metadata
            ]))
            if not who:
                who = ['用户', 'AI助手']

            why = f"深入探讨{cluster.entities[0] if cluster.entities else '相关主题'}"
            how = "通过多轮对话交流，逐步深入理解"

            context = ContextualMemory(
                id=context_id,
                title=cluster.name,
                what=what,
                where=where,
                who=who,
                why=why,
                how=how,
                context_time=max(m.event_time for m in source_memories),
                source_cluster=cluster.id,
                related_memories=cluster.source_memories
            )

            contexts.append(context)

        return contexts

    def search_memories(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """搜索记忆"""
        results = []
        query_lower = query.lower()

        # 在离散记忆中搜索
        for memory in self.discrete_memories.values():
            score = 0
            # 标题匹配
            if query_lower in memory.title.lower():
                score += 3
            # 内容匹配
            if query_lower in memory.content.lower():
                score += 2
            # 标签匹配
            for tag in memory.tags:
                if query_lower in tag.lower():
                    score += 1

            if score > 0:
                results.append({
                    'type': 'discrete',
                    'id': memory.id,
                    'title': memory.title,
                    'content_preview': memory.content[:200] + "..." if len(memory.content) > 200 else memory.content,
                    'event_time': memory.event_time.isoformat(),
                    'score': score,
                    'tags': memory.tags,
                    'source_file': memory.source_file
                })

        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:limit]

    def export_folder_structure(self) -> Dict[str, Any]:
        """导出文件夹结构信息"""
        return {
            'root_path': str(self.root_path),
            'structure': {
                'discrete_memories': {
                    'count': len(list(self.discrete_path.iterdir())),
                    'path': str(self.discrete_path)
                },
                'knowledge_clusters': {
                    'count': len(list(self.evolution_path.iterdir())),
                    'path': str(self.evolution_path)
                },
                'contextual_memories': {
                    'count': len(list(self.context_path.iterdir())),
                    'path': str(self.context_path)
                }
            },
            'statistics': {
                'total_discrete': len(self.discrete_memories),
                'total_clusters': len(self.knowledge_clusters),
                'total_contexts': len(self.contextual_memories),
                'total_size_mb': self._calculate_total_size()
            },
            'last_updated': datetime.now().isoformat()
        }

    def _calculate_total_size(self) -> float:
        """计算总存储大小"""
        total_size = 0
        for folder in [self.discrete_path, self.evolution_path, self.context_path]:
            for file_path in folder.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        return round(total_size / (1024 * 1024), 2)  # MB

    def create_backup(self, backup_path: str):
        """创建备份"""
        backup_dir = Path(backup_path)
        backup_dir.mkdir(exist_ok=True)

        backup_name = f"memorybrain_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_folder = backup_dir / backup_name

        # 复制整个记忆文件夹
        shutil.copytree(self.root_path, backup_folder)

        # 创建备份信息文件
        backup_info = {
            'backup_time': datetime.now().isoformat(),
            'source_path': str(self.root_path),
            'backup_path': str(backup_folder),
            'statistics': self.export_folder_structure()['statistics']
        }

        info_file = backup_folder / "backup_info.json"
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, ensure_ascii=False, indent=2)

        print(f"💾 备份已创建: {backup_folder}")
        return str(backup_folder)

    def get_statistics(self) -> Dict[str, Any]:
        """获取系统统计"""
        return {
            'discrete_memories': len(self.discrete_memories),
            'knowledge_clusters': len(self.knowledge_clusters),
            'contextual_memories': len(self.contextual_memories),
            'total_storage_mb': self._calculate_total_size(),
            'last_updated': datetime.now().isoformat()
        }

def create_memorybrain_drive(drive_path: str):
    """创建 MemoryBrain 移动硬盘"""
    root_path = Path(drive_path) / "MemoryBrain"

    print(f"🚀 正在创建 MemoryBrain 移动硬盘: {root_path}")

    # 初始化系统
    system = FolderMemorySystem(str(root_path))

    # 创建启动脚本
    create_startup_scripts(root_path)

    print(f"✅ MemoryBrain 移动硬盘创建完成！")
    print(f"📁 位置: {root_path}")
    print(f"💡 使用方法:")
    print(f"   1. 将此硬盘插入任意电脑")
    print(f"   2. 运行 start_memorybrain.py")
    print(f"   3. 开始保存您的对话记忆")

    return system

def create_startup_scripts(root_path: Path):
    """创建启动脚本"""
    # Windows 启动脚本
    windows_script = '''@echo off
echo 🧠 MemoryBrain 移动记忆大脑
echo ==============================
echo.
python start_memorybrain.py %*
pause
'''

    with open(root_path / "start.bat", 'w', encoding='utf-8') as f:
        f.write(windows_script)

    # macOS/Linux 启动脚本
    unix_script = '''#!/bin/bash
echo "🧠 MemoryBrain 移动记忆大脑"
echo "=============================="
echo ""
python3 start_memorybrain.py "$@"
'''

    with open(root_path / "start.sh", 'w', encoding='utf-8') as f:
        f.write(unix_script)

    # 设置执行权限
    try:
        (root_path / "start.sh").chmod(0o755)
    except:
        pass

def main():
    """命令行接口"""
    import argparse

    parser = argparse.ArgumentParser(description='MemoryBrain 文件夹记忆系统')
    parser.add_argument('--drive', required=True, help='移动硬盘路径')
    parser.add_argument('--ingest', help='摄入对话内容')
    parser.add_argument('--search', help='搜索记忆')
    parser.add_argument('--stats', action='store_true', help='显示统计')
    parser.add_argument('--backup', help='创建备份到指定路径')
    parser.add_argument('--create-drive', action='store_true', help='创建新的记忆硬盘')

    args = parser.parse_args()

    if args.create_drive:
        create_memorybrain_drive(args.drive)
        return

    # 初始化系统
    system = FolderMemorySystem(args.drive)

    if args.ingest:
        metadata = {
            'source': 'command_line',
            'platform': 'user_input'
        }
        memory_id = system.ingest_conversation(args.ingest, metadata)
        print(f"✅ 记忆已摄入，ID: {memory_id}")

    elif args.search:
        results = system.search_memories(args.search)
        print(f"🔍 找到 {len(results)} 个相关记忆:")
        for i, result in enumerate(results, 1):
            print(f"\n{i}. [{result['score']}] {result['title']}")
            print(f"   {result['content_preview']}")
            print(f"   文件: {result['source_file']}")

    elif args.stats:
        stats = system.get_statistics()
        print("📊 系统统计:")
        for key, value in stats.items():
            print(f"  {key}: {value}")

        # 显示文件夹结构
        structure = system.export_folder_structure()
        print(f"\n📁 文件夹结构:")
        print(f"  离散记忆: {structure['structure']['discrete_memories']['count']} 个文件夹")
        print(f"  知识聚类: {structure['structure']['knowledge_clusters']['count']} 个文件夹")
        print(f"  情境记忆: {structure['structure']['contextual_memories']['count']} 个文件夹")

    elif args.backup:
        backup_path = system.create_backup(args.backup)
        print(f"✅ 备份完成: {backup_path}")

    else:
        # 交互式模式
        print("🧠 MemoryBrain 文件夹记忆系统")
        print(f"📁 记忆硬盘: {args.drive}")
        print("输入 'help' 查看命令列表")

        while True:
            try:
                command = input("\nmemorybrain> ").strip()

                if not command:
                    continue

                if command.lower() in ['exit', 'quit']:
                    break

                elif command.lower() == 'help':
                    print("""
命令列表:
  ingest <内容>     - 摄入新的记忆
  search <关键词>   - 搜索相关记忆
  stats             - 显示系统统计
  structure         - 显示文件夹结构
  backup <路径>     - 创建备份
  help              - 显示此帮助
  exit/quit         - 退出系统
                    """)

                elif command.lower().startswith('ingest '):
                    content = command[7:]
                    metadata = {'source': 'interactive', 'platform': 'cli'}
                    memory_id = system.ingest_conversation(content, metadata)
                    print(f"✅ 记忆已摄入，ID: {memory_id}")

                elif command.lower().startswith('search '):
                    query = command[7:]
                    results = system.search_memories(query)
                    print(f"🔍 找到 {len(results)} 个相关记忆:")
                    for i, result in enumerate(results[:5], 1):
                        print(f"  {i}. [{result['score']}] {result['title']}")
                        print(f"     文件: {Path(result['source_file']).parent.name}")

                elif command.lower() == 'stats':
                    stats = system.get_statistics()
                    print("📊 系统统计:")
                    for key, value in stats.items():
                        print(f"  {key}: {value}")

                elif command.lower() == 'structure':
                    structure = system.export_folder_structure()
                    print("📁 文件夹结构:")
                    for layer, info in structure['structure'].items():
                        print(f"  {layer}: {info['count']} 个文件夹")

                elif command.lower().startswith('backup '):
                    backup_path = command[7:]
                    system.create_backup(backup_path)

                else:
                    print("❌ 未知命令，输入 'help' 查看帮助")

            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except Exception as e:
                print(f"❌ 错误: {e}")

if __name__ == "__main__":
    main()