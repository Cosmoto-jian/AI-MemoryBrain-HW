# MemoryBrain 系统运行逻辑详解

## 🎯 系统概述

MemoryBrain 是一个基于三层时序记忆架构的移动外置记忆大脑系统，专注于用户数据主权和知识可移植性。系统实现了从原始对话摄入到智能记忆检索的完整流程。

## 🏗️ 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    MemoryBrain 系统架构                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────┐    ┌─────────────────┐                 │
│  │   用户接口层     │    │   存储管理层     │                 │
│  │                 │    │                 │                 │
│  │ • CLI 接口      │    │ • SQLite 数据库 │                 │
│  │ • GUI 界面      │    │ • 数据持久化   │                 │
│  │ • API 调用      │    │ • 数据迁移     │                 │
│  └─────────────────┘    └─────────────────┘                 │
│           │                         │                       │
│           └───────────┬─────────────┘                       │
│                       │                                     │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                核心处理引擎层                        │    │
│  │                                                     │    │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐     │    │
│  │  │ 记忆压缩器   │ │ 记忆检索器   │ │ 知识进化器   │     │    │
│  │  │             │ │             │ │             │     │    │
│  │  │ • 数据压缩  │ │ • 语义搜索  │ │ • 实体提取  │     │    │
│  │  │ • 向量化    │ │ • 相似性匹配│ │ • 关系发现  │     │    │
│  │  └─────────────┘ └─────────────┘ └─────────────┘     │    │
│  └─────────────────────────────────────────────────────┘    │
│                       │                                     │
│                       ▼                                     │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                  三层记忆架构                        │    │
│  ├─────────────────────────────────────────────────────┤    │
│  │                                                     │    │
│  │  ┌─────────────────────────────────────────────┐    │    │
│  │  │              离散数据层                      │    │    │
│  │  │  • 原始对话数据存储                         │    │    │
│  │  │  • 元数据和时序信息                         │    │    │
│  │  │  • 向量嵌入表示                             │    │    │
│  │  └─────────────────────────────────────────────┘    │    │
│  │                                                     │    │
│  │  ┌─────────────────────────────────────────────┐    │    │
│  │  │                进化层                        │    │    │
│  │  │  • 知识聚类整合                             │    │    │
│  │  │  • 实体关系建模                             │    │    │
│  │  │  • 自组织知识图谱                           │    │    │
│  │  └─────────────────────────────────────────────┘    │    │
│  │                                                     │    │
│  │  ┌─────────────────────────────────────────────┐    │    │
│  │  │                情境层                        │    │    │
│  │  │  • 事件记忆记录                             │    │    │
│  │  │  • 五要素情境建模                           │    │    │
│  │  │  • 决策支持和历史重构                       │    │    │
│  │  └─────────────────────────────────────────────┘    │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 核心运行流程

### 1. 系统初始化流程

```
启动系统
    │
    ▼
初始化 MemoryBrain
    │
    ├── 创建存储目录和数据库
    │   ├── 创建 memorybrain_data/ 目录
    │   ├── 初始化 SQLite 数据库
    │   └── 创建三张核心表
    │
    ├── 初始化核心组件
    │   ├── MemoryCompressor (记忆压缩器)
    │   ├── MemoryRetriever (记忆检索器)
    │   ├── KnowledgeEvolver (知识进化器)
    │   └── ContextBuilder (情境构建器)
    │
    └── 加载已有数据
        ├── 从数据库加载离散记忆
        ├── 从数据库加载知识聚类
        ├── 从数据库加载情境记忆
        └── 重建 FAISS 检索索引
```

### 2. 记忆摄入流程

```
用户输入对话内容
    │
    ▼
ingest_conversation() 方法
    │
    ├── 1. 创建离散记忆单元
    │   ├── 生成唯一 ID (UUID)
    │   ├── 记录当前时间戳
    │   ├── 生成语义向量嵌入
    │   └── 构建 DiscreteMemory 对象
    │
    ├── 2. 压缩和存储
    │   ├── 调用 MemoryCompressor.compress()
    │   ├── 保存到 SQLite 数据库
    │   └── 更新内存索引
    │
    ├── 3. 重建检索索引
    │   └── 调用 MemoryRetriever.build_index()
    │
    └── 4. 触发知识进化
        └── 调用 _evolve_knowledge() 方法
```

### 3. 知识进化流程

```
_evolve_knowledge() 方法
    │
    ▼
检查记忆数量 (至少需要 2 个)
    │
    ▼
KnowledgeEvolver.evolve() 方法
    │
    ├── 1. 实体提取阶段
    │   └── 调用 _extract_entities()
    │       ├── 遍历所有记忆内容
    │       ├── 分词和停用词过滤
    │       └── 返回实体列表
    │
    ├── 2. 关系发现阶段
    │   └── 调用 _discover_relationships()
    │       ├── 分析实体共现模式
    │       ├── 构建关系三元组
    │       └── 返回关系列表
    │
    └── 3. 知识聚类阶段
        └── 调用 _cluster_knowledge()
            ├── 构建实体-记忆映射
            ├── 基于共现关系聚类
            ├── 创建 KnowledgeCluster 对象
            └── 保存到数据库
    │
    ▼
ContextBuilder.build_context() 方法
    │
    ├── 1. 遍历每个知识聚类
    │   ├── 提取相关记忆
    │   └── 分析聚类内容
    │
    ├── 2. 情境要素提取
    │   ├── _extract_what() - 发生了什么
    │   ├── _extract_where() - 在哪里发生
    │   ├── _extract_who() - 谁参与
    │   └── _extract_why() - 为何发生
    │
    └── 3. 构建情境记忆
        ├── 创建 ContextualMemory 对象
        ├── 设置时间线信息
        └── 保存到数据库
```

### 4. 记忆检索流程

```
用户发起搜索查询
    │
    ▼
search_memories() 方法
    │
    ▼
MemoryRetriever.search() 方法
    │
    ├── 1. 查询编码阶段
    │   └── 使用 SentenceTransformer 编码查询
    │
    ├── 2. 向量搜索阶段
    │   └── FAISS 相似性搜索
    │       ├── 计算余弦相似度
    │       ├── 返回 Top-K 最相似向量
    │       └── 获取对应的记忆对象
    │
    └── 3. 结果处理阶段
        ├── 构建搜索结果对象
        ├── 添加相关性分数
        ├── 格式化内容预览
        └── 返回结果列表
```

### 5. 数据存储流程

```
数据持久化过程
    │
    ├── 离散记忆存储
    │   └── discrete_memories 表
    │       ├── id (主键)
    │       ├── content (原始内容)
    │       ├── event_time (事件时间)
    │       ├── ingestion_time (摄入时间)
    │       ├── metadata (JSON 元数据)
    │       └── vector (向量二进制数据)
    │
    ├── 知识聚类存储
    │   └── knowledge_clusters 表
    │       ├── id (主键)
    │       ├── entities (JSON 实体列表)
    │       ├── relationships (JSON 关系列表)
    │       ├── summary (聚类摘要)
    │       ├── confidence (置信度)
    │       └── source_memories (JSON 源记忆ID列表)
    │
    └── 情境记忆存储
        └── contextual_memories 表
            ├── id (主键)
            ├── what (发生了什么)
            ├── where_info (在哪里发生)
            ├── who_info (JSON 参与者列表)
            ├── why_info (为何发生)
            ├── context_time (情境时间)
            ├── source_cluster (源聚类ID)
            └── related_memories (JSON 相关记忆ID列表)
```

## 🎯 核心算法详解

### 1. 记忆压缩算法

**目的**：减少存储空间，提高检索效率

```python
def compress(self, memory: DiscreteMemory) -> bytes:
    # 1. 内容压缩：移除多余空格，标准化格式
    content_compressed = ' '.join(memory.content.split())

    # 2. 元数据压缩：移除空值，标准化时间格式
    metadata_compressed = {k: v for k, v in memory.metadata.items() if v}

    # 3. 向量量化：转换为列表格式便于存储
    vector_compressed = memory.vector.tolist()

    # 4. 组合压缩数据
    return json.dumps({
        'content': content_compressed,
        'metadata': metadata_compressed,
        'vector': vector_compressed,
        'original_size': len(memory.content)
    }).encode('utf-8')
```

### 2. 知识进化算法

**目的**：自动发现和组织知识结构

```python
def evolve(self, memories: List[DiscreteMemory]) -> List[KnowledgeCluster]:
    # 1. 实体提取
    entities = self._extract_entities(memories)
    # 结果：['人工智能', '机器学习', '深度学习', ...]

    # 2. 关系发现
    relationships = self._discover_relationships(memories, entities)
    # 结果：[('AI', 'related_to', '机器学习'), ...]

    # 3. 聚类分析
    clusters = self._cluster_knowledge(entities, relationships, memories)
    # 结果：KnowledgeCluster 对象列表

    return clusters
```

### 3. 语义检索算法

**目的**：基于语义相似性快速找到相关记忆

```python
def search(self, query: str, top_k: int = 10) -> List[Tuple[DiscreteMemory, float]]:
    # 1. 查询编码
    query_vector = self.embedding_model.encode([query])[0]

    # 2. FAISS 向量搜索
    scores, indices = self.faiss_index.search(
        query_vector.reshape(1, -1),
        min(top_k, len(self.memory_index))
    )

    # 3. 重建结果
    results = []
    for i, score in zip(indices[0], scores[0]):
        if i < len(memories_list):
            results.append((memories_list[i], float(score)))

    return results
```

## 🔧 组件交互关系

### 组件依赖图

```
MemoryBrain (主控制器)
    │
    ├── MemoryCompressor (数据压缩)
    │   └── 提供 compress() / decompress() 方法
    │
    ├── MemoryRetriever (语义检索)
    │   ├── 依赖 SentenceTransformer (向量编码)
    │   └── 依赖 FAISS (相似性搜索)
    │
    ├── KnowledgeEvolver (知识进化)
    │   └── 提供 evolve() 方法进行知识自组织
    │
    └── ContextBuilder (情境构建)
        └── 提供 build_context() 方法构建情境记忆
```

### 数据流图

```
用户输入
    │
    ▼
DiscreteMemory 创建
    │
    ├───→ MemoryCompressor → 数据库存储
    │
    ├───→ MemoryRetriever → 检索索引更新
    │
    └───→ KnowledgeEvolver → KnowledgeCluster 创建
                    │
                    ▼
            ContextBuilder → ContextualMemory 创建
                    │
                    ▼
                数据库存储
```

## 📊 性能优化策略

### 1. 存储优化
- **SQLite 数据库**：轻量级，零配置，便于迁移
- **数据压缩**：减少存储空间占用
- **向量化存储**：高效的相似性搜索

### 2. 检索优化
- **FAISS 索引**：亚线性时间复杂度的向量搜索
- **内存缓存**：热数据内存缓存
- **增量更新**：避免全量重建索引

### 3. 进化优化
- **批量处理**：积累一定数量记忆后再进行进化
- **异步处理**：后台进行知识进化，不影响用户体验
- **增量进化**：基于新增数据进行局部更新

## 🎛️ 配置参数

### 系统配置
- **storage_path**：数据存储路径 (默认: ./memorybrain_data)
- **embedding_model**：向量编码模型 (默认: all-MiniLM-L6-v2)
- **top_k**：默认检索结果数量 (默认: 10)

### 性能配置
- **min_memories_for_evolution**：触发知识进化的最小记忆数 (默认: 2)
- **vector_dimension**：向量维度 (默认: 384)
- **compression_ratio**：目标压缩率 (默认: 0.65)

## 🔍 调试与监控

### 日志输出
```python
# 系统初始化
print(f"📊 加载了 {len(memories)} 条离散记忆")
print(f"🧠 加载了 {len(clusters)} 个知识聚类")
print(f"📖 加载了 {len(contexts)} 个情境记忆")

# 性能监控
print(f"🔍 搜索耗时: {search_time:.3f}秒")
print(f"📦 压缩率: {compression_ratio:.2f}")
```

### 统计信息
```python
stats = brain.get_statistics()
# 返回:
# {
#   'discrete_memories': 150,
#   'knowledge_clusters': 25,
#   'contextual_memories': 12,
#   'total_storage_size': 1024000,
#   'last_updated': '2024-04-09T10:30:00'
# }
```

MemoryBrain 通过这种清晰的分层架构和流程化的处理逻辑，实现了从原始对话到智能记忆管理的完整闭环，为用户提供了真正可控、可迁移、可扩展的个人记忆大脑系统。