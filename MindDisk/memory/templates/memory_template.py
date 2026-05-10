#!/usr/bin/env python3
"""
MindDisk Memory Templates
记忆模板系统 - 用于生成格式化的记忆输出
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from core.data_models import DiscreteMemory, KnowledgeCluster, ContextualMemory


@dataclass
class TemplateConfig:
    """模板配置"""
    template_name: str
    template_type: str  # discrete, cluster, contextual
    format_type: str  # markdown, html, json, plain
    include_metadata: bool = True
    include_relationships: bool = True
    max_content_length: int = 1000
    date_format: str = "%Y-%m-%d %H:%M:%S"


class MemoryTemplate(ABC):
    """记忆模板基类"""

    def __init__(self, config: TemplateConfig):
        self.config = config

    @abstractmethod
    def format_memory(self, memory: Any, **kwargs) -> str:
        """格式化记忆内容"""
        pass

    @abstractmethod
    def format_memories(self, memories: List[Any], **kwargs) -> str:
        """格式化多个记忆"""
        pass

    def _format_timestamp(self, timestamp: datetime) -> str:
        """格式化时间戳"""
        return timestamp.strftime(self.config.date_format)

    def _truncate_content(self, content: str) -> str:
        """截断内容"""
        if len(content) <= self.config.max_content_length:
            return content
        return content[:self.config.max_content_length] + "..."

    def _format_metadata(self, metadata: Dict[str, Any]) -> str:
        """格式化元数据"""
        if not self.config.include_metadata or not metadata:
            return ""

        formatted = "\n## 元数据\n\n"
        for key, value in metadata.items():
            formatted += f"- **{key}**: {value}\n"
        return formatted + "\n"


class DiscreteMemoryTemplate(MemoryTemplate):
    """离散记忆模板"""

    def __init__(self, config: TemplateConfig):
        super().__init__(config)
        if config.template_type != "discrete":
            raise ValueError("DiscreteMemoryTemplate 只能用于离散记忆")

    def format_memory(self, memory: DiscreteMemory, **kwargs) -> str:
        """格式化单个离散记忆"""
        if self.config.format_type == "markdown":
            return self._format_markdown_discrete(memory, **kwargs)
        elif self.config.format_type == "json":
            return self._format_json_discrete(memory, **kwargs)
        elif self.config.format_type == "html":
            return self._format_html_discrete(memory, **kwargs)
        else:
            return self._format_plain_discrete(memory, **kwargs)

    def format_memories(self, memories: List[DiscreteMemory], **kwargs) -> str:
        """格式化多个离散记忆"""
        if self.config.format_type == "markdown":
            return self._format_markdown_discrete_batch(memories, **kwargs)
        elif self.config.format_type == "json":
            return self._format_json_discrete_batch(memories, **kwargs)
        elif self.config.format_type == "html":
            return self._format_html_discrete_batch(memories, **kwargs)
        else:
            return self._format_plain_discrete_batch(memories, **kwargs)

    def _format_markdown_discrete(self, memory: DiscreteMemory, **kwargs) -> str:
        """Markdown格式 - 单个离散记忆"""
        title = kwargs.get('title', f"记忆 {memory.id[:8]}")

        formatted = f"""# {title}

**记忆ID**: `{memory.id}`
**事件时间**: {self._format_timestamp(memory.event_time)}
**摄入时间**: {self._format_timestamp(memory.ingestion_time)}

## 内容

{self._truncate_content(memory.content)}

{self._format_metadata(memory.metadata)}

---
"""
        return formatted

    def _format_markdown_discrete_batch(self, memories: List[DiscreteMemory], **kwargs) -> str:
        """Markdown格式 - 批量离散记忆"""
        title = kwargs.get('title', "离散记忆集合")

        formatted = f"# {title}\n\n"
        formatted += f"**总计**: {len(memories)} 条记忆\n"
        formatted += f"**生成时间**: {self._format_timestamp(datetime.now())}\n\n"

        for i, memory in enumerate(memories, 1):
            formatted += f"## 记忆 {i}\n\n"
            formatted += f"**ID**: `{memory.id}`\n"
            formatted += f"**时间**: {self._format_timestamp(memory.event_time)}\n"
            formatted += f"**内容**: {self._truncate_content(memory.content)}\n\n"

            if self.config.include_metadata and memory.metadata:
                formatted += "**元数据**:\n"
                for key, value in memory.metadata.items():
                    formatted += f"- {key}: {value}\n"
                formatted += "\n"

            formatted += "---\n\n"

        return formatted

    def _format_json_discrete(self, memory: DiscreteMemory, **kwargs) -> str:
        """JSON格式 - 单个离散记忆"""
        import json

        data = {
            'id': memory.id,
            'content': memory.content,
            'event_time': memory.event_time.isoformat(),
            'ingestion_time': memory.ingestion_time.isoformat(),
            'metadata': memory.metadata,
            'formatted_at': datetime.now().isoformat()
        }

        return json.dumps(data, ensure_ascii=False, indent=2)

    def _format_json_discrete_batch(self, memories: List[DiscreteMemory], **kwargs) -> str:
        """JSON格式 - 批量离散记忆"""
        import json

        data = {
            'total_count': len(memories),
            'memories': [
                {
                    'id': memory.id,
                    'content': memory.content,
                    'event_time': memory.event_time.isoformat(),
                    'ingestion_time': memory.ingestion_time.isoformat(),
                    'metadata': memory.metadata
                }
                for memory in memories
            ],
            'formatted_at': datetime.now().isoformat()
        }

        return json.dumps(data, ensure_ascii=False, indent=2)

    def _format_html_discrete(self, memory: DiscreteMemory, **kwargs) -> str:
        """HTML格式 - 单个离散记忆"""
        title = kwargs.get('title', f"记忆 {memory.id[:8]}")

        formatted = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .memory {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }}
        .header {{ background-color: #f5f5f5; padding: 10px; margin-bottom: 10px; }}
        .content {{ margin: 15px 0; }}
        .metadata {{ background-color: #f9f9f9; padding: 10px; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="memory">
        <div class="header">
            <h2>{title}</h2>
            <p><strong>ID:</strong> <code>{memory.id}</code></p>
            <p><strong>事件时间:</strong> {self._format_timestamp(memory.event_time)}</p>
            <p><strong>摄入时间:</strong> {self._format_timestamp(memory.ingestion_time)}</p>
        </div>
        <div class="content">
            <h3>内容</h3>
            <p>{self._truncate_content(memory.content)}</p>
        </div>
        {self._format_html_metadata(memory.metadata)}
    </div>
</body>
</html>"""
        return formatted

    def _format_html_discrete_batch(self, memories: List[DiscreteMemory], **kwargs) -> str:
        """HTML格式 - 批量离散记忆"""
        title = kwargs.get('title', "离散记忆集合")

        formatted = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .memory {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }}
        .header {{ background-color: #f5f5f5; padding: 10px; margin-bottom: 10px; }}
        .content {{ margin: 15px 0; }}
        .metadata {{ background-color: #f9f9f9; padding: 10px; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <p><strong>总计:</strong> {len(memories)} 条记忆</p>
    <p><strong>生成时间:</strong> {self._format_timestamp(datetime.now())}</p>
"""

        for memory in memories:
            formatted += f"""
    <div class="memory">
        <div class="header">
            <h3>记忆 {memory.id[:8]}</h3>
            <p><strong>ID:</strong> <code>{memory.id}</code></p>
            <p><strong>时间:</strong> {self._format_timestamp(memory.event_time)}</p>
        </div>
        <div class="content">
            <p>{self._truncate_content(memory.content)}</p>
        </div>
    </div>"""

        formatted += "\n</body>\n</html>"
        return formatted

    def _format_plain_discrete(self, memory: DiscreteMemory, **kwargs) -> str:
        """纯文本格式 - 单个离散记忆"""
        formatted = f"""记忆 ID: {memory.id}
事件时间: {self._format_timestamp(memory.event_time)}
摄入时间: {self._format_timestamp(memory.ingestion_time)}

内容:
{self._truncate_content(memory.content)}

元数据:
"""
        if self.config.include_metadata and memory.metadata:
            for key, value in memory.metadata.items():
                formatted += f"{key}: {value}\n"

        return formatted

    def _format_plain_discrete_batch(self, memories: List[DiscreteMemory], **kwargs) -> str:
        """纯文本格式 - 批量离散记忆"""
        formatted = f"离散记忆集合 ({len(memories)} 条)\n"
        formatted += f"生成时间: {self._format_timestamp(datetime.now())}\n\n"

        for i, memory in enumerate(memories, 1):
            formatted += f"=== 记忆 {i} ===\n"
            formatted += f"ID: {memory.id}\n"
            formatted += f"时间: {self._format_timestamp(memory.event_time)}\n"
            formatted += f"内容: {self._truncate_content(memory.content)}\n\n"

        return formatted

    def _format_html_metadata(self, metadata: Dict[str, Any]) -> str:
        """HTML格式的元数据"""
        if not self.config.include_metadata or not metadata:
            return ""

        html = "        <div class=\"metadata\">\n"
        html += "            <h4>元数据</h4>\n"
        for key, value in metadata.items():
            html += f"            <p><strong>{key}:</strong> {value}</p>\n"
        html += "        </div>"
        return html


class KnowledgeClusterTemplate(MemoryTemplate):
    """知识聚类模板"""

    def __init__(self, config: TemplateConfig):
        super().__init__(config)
        if config.template_type != "cluster":
            raise ValueError("KnowledgeClusterTemplate 只能用于知识聚类")

    def format_memory(self, cluster: KnowledgeCluster, **kwargs) -> str:
        """格式化单个知识聚类"""
        if self.config.format_type == "markdown":
            return self._format_markdown_cluster(cluster, **kwargs)
        elif self.config.format_type == "json":
            return self._format_json_cluster(cluster, **kwargs)
        else:
            return self._format_plain_cluster(cluster, **kwargs)

    def format_memories(self, clusters: List[KnowledgeCluster], **kwargs) -> str:
        """格式化多个知识聚类"""
        if self.config.format_type == "markdown":
            return self._format_markdown_cluster_batch(clusters, **kwargs)
        elif self.config.format_type == "json":
            return self._format_json_cluster_batch(clusters, **kwargs)
        else:
            return self._format_plain_cluster_batch(clusters, **kwargs)

    def _format_markdown_cluster(self, cluster: KnowledgeCluster, **kwargs) -> str:
        """Markdown格式 - 单个知识聚类"""
        title = kwargs.get('title', f"知识聚类 {cluster.id[:8]}")

        formatted = f"""# {title}

**聚类ID**: `{cluster.id}`
**置信度**: {cluster.confidence:.2f}
**源记忆数**: {len(cluster.source_memories)}

## 摘要

{cluster.summary}

## 实体

{', '.join(cluster.entities)}

## 关系

"""

        if self.config.include_relationships and cluster.relationships:
            for subject, relation, obj in cluster.relationships:
                formatted += f"- {subject} --[{relation}]--> {obj}\n"
        else:
            formatted += "*无关系数据*\n"

        formatted += "\n---\n"
        return formatted

    def _format_markdown_cluster_batch(self, clusters: List[KnowledgeCluster], **kwargs) -> str:
        """Markdown格式 - 批量知识聚类"""
        title = kwargs.get('title', "知识聚类集合")

        formatted = f"# {title}\n\n"
        formatted += f"**总计**: {len(clusters)} 个聚类\n"
        formatted += f"**生成时间**: {self._format_timestamp(datetime.now())}\n\n"

        for i, cluster in enumerate(clusters, 1):
            formatted += f"## 聚类 {i}\n\n"
            formatted += f"**ID**: `{cluster.id}`\n"
            formatted += f"**置信度**: {cluster.confidence:.2f}\n"
            formatted += f"**摘要**: {cluster.summary}\n"
            formatted += f"**实体**: {', '.join(cluster.entities[:5])}{'...' if len(cluster.entities) > 5 else ''}\n\n"
            formatted += "---\n\n"

        return formatted

    def _format_json_cluster(self, cluster: KnowledgeCluster, **kwargs) -> str:
        """JSON格式 - 单个知识聚类"""
        import json

        data = {
            'id': cluster.id,
            'entities': cluster.entities,
            'relationships': [[s, r, o] for s, r, o in cluster.relationships],
            'summary': cluster.summary,
            'confidence': cluster.confidence,
            'source_memories': cluster.source_memories,
            'formatted_at': datetime.now().isoformat()
        }

        return json.dumps(data, ensure_ascii=False, indent=2)

    def _format_json_cluster_batch(self, clusters: List[KnowledgeCluster], **kwargs) -> str:
        """JSON格式 - 批量知识聚类"""
        import json

        data = {
            'total_count': len(clusters),
            'clusters': [
                {
                    'id': cluster.id,
                    'entities': cluster.entities,
                    'relationships': [[s, r, o] for s, r, o in cluster.relationships],
                    'summary': cluster.summary,
                    'confidence': cluster.confidence,
                    'source_memories': cluster.source_memories
                }
                for cluster in clusters
            ],
            'formatted_at': datetime.now().isoformat()
        }

        return json.dumps(data, ensure_ascii=False, indent=2)

    def _format_plain_cluster(self, cluster: KnowledgeCluster, **kwargs) -> str:
        """纯文本格式 - 单个知识聚类"""
        formatted = f"""聚类 ID: {cluster.id}
置信度: {cluster.confidence:.2f}
源记忆数: {len(cluster.source_memories)}

摘要:
{cluster.summary}

实体:
{', '.join(cluster.entities)}

关系:
"""
        if self.config.include_relationships and cluster.relationships:
            for subject, relation, obj in cluster.relationships:
                formatted += f"{subject} --[{relation}]--> {obj}\n"
        else:
            formatted += "无关系数据\n"

        return formatted

    def _format_plain_cluster_batch(self, clusters: List[KnowledgeCluster], **kwargs) -> str:
        """纯文本格式 - 批量知识聚类"""
        formatted = f"知识聚类集合 ({len(clusters)} 个)\n"
        formatted += f"生成时间: {self._format_timestamp(datetime.now())}\n\n"

        for i, cluster in enumerate(clusters, 1):
            formatted += f"=== 聚类 {i} ===\n"
            formatted += f"ID: {cluster.id}\n"
            formatted += f"置信度: {cluster.confidence:.2f}\n"
            formatted += f"摘要: {cluster.summary}\n"
            formatted += f"实体: {', '.join(cluster.entities[:3])}{'...' if len(cluster.entities) > 3 else ''}\n\n"

        return formatted


class ContextualMemoryTemplate(MemoryTemplate):
    """情境记忆模板"""

    def __init__(self, config: TemplateConfig):
        super().__init__(config)
        if config.template_type != "contextual":
            raise ValueError("ContextualMemoryTemplate 只能用于情境记忆")

    def format_memory(self, context: ContextualMemory, **kwargs) -> str:
        """格式化单个情境记忆"""
        if self.config.format_type == "markdown":
            return self._format_markdown_context(context, **kwargs)
        elif self.config.format_type == "json":
            return self._format_json_context(context, **kwargs)
        else:
            return self._format_plain_context(context, **kwargs)

    def format_memories(self, contexts: List[ContextualMemory], **kwargs) -> str:
        """格式化多个情境记忆"""
        if self.config.format_type == "markdown":
            return self._format_markdown_context_batch(contexts, **kwargs)
        elif self.config.format_type == "json":
            return self._format_json_context_batch(contexts, **kwargs)
        else:
            return self._format_plain_context_batch(contexts, **kwargs)

    def _format_markdown_context(self, context: ContextualMemory, **kwargs) -> str:
        """Markdown格式 - 单个情境记忆"""
        title = kwargs.get('title', f"情境记忆 {context.id[:8]}")

        formatted = f"""# {title}

**情境ID**: `{context.id}`
**情境时间**: {self._format_timestamp(context.context_time)}
**源聚类**: `{context.source_cluster}`
**相关记忆数**: {len(context.related_memories)}

## 发生了什么 (What)

{context.what}

## 在哪里发生 (Where)

{context.where}

## 谁参与 (Who)

{', '.join(context.who)}

## 为何发生 (Why)

{context.why}

---
"""
        return formatted

    def _format_markdown_context_batch(self, contexts: List[ContextualMemory], **kwargs) -> str:
        """Markdown格式 - 批量情境记忆"""
        title = kwargs.get('title', "情境记忆集合")

        formatted = f"# {title}\n\n"
        formatted += f"**总计**: {len(contexts)} 个情境\n"
        formatted += f"**生成时间**: {self._format_timestamp(datetime.now())}\n\n"

        for i, context in enumerate(contexts, 1):
            formatted += f"## 情境 {i}\n\n"
            formatted += f"**ID**: `{context.id}`\n"
            formatted += f"**时间**: {self._format_timestamp(context.context_time)}\n"
            formatted += f"**发生了什么**: {context.what}\n"
            formatted += f"**参与者**: {', '.join(context.who)}\n\n"
            formatted += "---\n\n"

        return formatted

    def _format_json_context(self, context: ContextualMemory, **kwargs) -> str:
        """JSON格式 - 单个情境记忆"""
        import json

        data = {
            'id': context.id,
            'what': context.what,
            'where': context.where,
            'who': context.who,
            'why': context.why,
            'context_time': context.context_time.isoformat(),
            'source_cluster': context.source_cluster,
            'related_memories': context.related_memories,
            'formatted_at': datetime.now().isoformat()
        }

        return json.dumps(data, ensure_ascii=False, indent=2)

    def _format_json_context_batch(self, contexts: List[ContextualMemory], **kwargs) -> str:
        """JSON格式 - 批量情境记忆"""
        import json

        data = {
            'total_count': len(contexts),
            'contexts': [
                {
                    'id': context.id,
                    'what': context.what,
                    'where': context.where,
                    'who': context.who,
                    'why': context.why,
                    'context_time': context.context_time.isoformat(),
                    'source_cluster': context.source_cluster,
                    'related_memories': context.related_memories
                }
                for context in contexts
            ],
            'formatted_at': datetime.now().isoformat()
        }

        return json.dumps(data, ensure_ascii=False, indent=2)

    def _format_plain_context(self, context: ContextualMemory, **kwargs) -> str:
        """纯文本格式 - 单个情境记忆"""
        formatted = f"""情境 ID: {context.id}
情境时间: {self._format_timestamp(context.context_time)}
源聚类: {context.source_cluster}
相关记忆数: {len(context.related_memories)}

发生了什么:
{context.what}

在哪里发生:
{context.where}

谁参与:
{', '.join(context.who)}

为何发生:
{context.why}
"""
        return formatted

    def _format_plain_context_batch(self, contexts: List[ContextualMemory], **kwargs) -> str:
        """纯文本格式 - 批量情境记忆"""
        formatted = f"情境记忆集合 ({len(contexts)} 个)\n"
        formatted += f"生成时间: {self._format_timestamp(datetime.now())}\n\n"

        for i, context in enumerate(contexts, 1):
            formatted += f"=== 情境 {i} ===\n"
            formatted += f"ID: {context.id}\n"
            formatted += f"时间: {self._format_timestamp(context.context_time)}\n"
            formatted += f"发生了什么: {context.what}\n"
            formatted += f"参与者: {', '.join(context.who)}\n\n"

        return formatted


class TemplateFactory:
    """模板工厂"""

    @staticmethod
    def create_template(template_type: str, format_type: str = "markdown", **kwargs) -> MemoryTemplate:
        """创建记忆模板"""
        config = TemplateConfig(
            template_name=kwargs.get('template_name', f"{template_type}_{format_type}"),
            template_type=template_type,
            format_type=format_type,
            include_metadata=kwargs.get('include_metadata', True),
            include_relationships=kwargs.get('include_relationships', True),
            max_content_length=kwargs.get('max_content_length', 1000),
            date_format=kwargs.get('date_format', "%Y-%m-%d %H:%M:%S")
        )

        if template_type == "discrete":
            return DiscreteMemoryTemplate(config)
        elif template_type == "cluster":
            return KnowledgeClusterTemplate(config)
        elif template_type == "contextual":
            return ContextualMemoryTemplate(config)
        else:
            raise ValueError(f"不支持的模板类型: {template_type}")

    @staticmethod
    def get_available_templates() -> Dict[str, List[str]]:
        """获取可用的模板类型"""
        return {
            "template_types": ["discrete", "cluster", "contextual"],
            "format_types": ["markdown", "json", "html", "plain"]
        }

    @staticmethod
    def get_default_template(template_type: str) -> MemoryTemplate:
        """获取默认模板"""
        return TemplateFactory.create_template(template_type, "markdown")