# MemoryBrain 文件夹存储系统指南

## 🎯 设计理念

MemoryBrain 文件夹存储系统将您的移动硬盘转变为一个真正的"物理层记忆大脑"。每个记忆都以文件和文件夹的形式物理存在于硬盘上，实现了完全的数据主权和极致的便携性。

## 📁 文件夹结构设计

### 🏗️ 三层架构文件夹

```
/MemoryBrain/
│
├── discrete_memories/          # 离散数据层 - 原始记忆存储
│   ├── 20240409_103025_abc123de/    # 单个记忆文件夹
│   │   ├── memory.md                 # Markdown 格式的记忆内容
│   │   └── metadata.json             # JSON 格式的元数据
│   │
│   ├── 20240409_114530_fgh567ij/
│   │   ├── memory.md
│   │   └── metadata.json
│   │
│   └── ... (更多记忆文件夹)
│
├── knowledge_clusters/         # 进化层 - 知识聚类整合
│   ├── cluster_abc123de/             # 单个聚类文件夹
│   │   ├── cluster.md                # Markdown 格式的聚类描述
│   │   └── config.yaml               # YAML 格式的聚类配置
│   │
│   ├── cluster_fgh567ij/
│   │   ├── cluster.md
│   │   └── config.yaml
│   │
│   └── ... (更多聚类文件夹)
│
├── contextual_memories/        # 情境层 - 事件记忆记录
│   ├── context_abc123de/             # 单个情境文件夹
│   │   ├── context.md                # Markdown 格式的情境描述
│   │   └── metadata.json             # JSON 格式的情境元数据
│   │
│   ├── context_fgh567ij/
│   │   ├── context.md
│   │   └── metadata.json
│   │
│   └── ... (更多情境文件夹)
│
└── system_metadata/            # 系统元数据
    ├── discrete_index.json        # 离散记忆索引
    ├── cluster_index.json         # 知识聚类索引
    ├── context_index.json         # 情境记忆索引
    ├── backup_info.json           # 备份信息（如果存在）
    └── system_config.yaml         # 系统配置
```

## 📄 文件格式规范

### 1. 离散记忆文件 (discrete_memories/.../memory.md)

```markdown
# 对话标题

## 📅 基本信息

- **记忆ID**: abc123de-1234-5678-90ab-abcdef123456
- **事件时间**: 2024-04-09 10:30:25
- **摄入时间**: 2024-04-09 10:30:25
- **标签**: 平台:gpt-4, 主题:人工智能, 重要性:高

## 📝 对话内容

User: 什么是人工智能？

Assistant: 人工智能是模拟人类智能行为的技术...

## 🏷️ 元数据

```json
{
  "platform": "gpt-4",
  "importance": "high",
  "topic": "人工智能",
  "participants": ["用户", "GPT-4"],
  "source": "command_line",
  "original_format": "raw_text"
}
```

---

*此记忆由 MemoryBrain 系统自动生成和管理*
```

### 2. 知识聚类文件 (knowledge_clusters/.../cluster.md)

```markdown
# 知识聚类: AI技术相关聚类

## 📊 聚类信息

- **聚类ID**: cluster_abc123de-...
- **创建时间**: 2024-04-09 11:00:00
- **最后更新**: 2024-04-09 11:00:00
- **置信度**: 0.85

## 🎯 聚类摘要

包含 5 个相关的人工智能技术记忆，主要讨论机器学习、深度学习和神经网络等概念。

## 🏗️ 包含实体

- AI技术
- 机器学习
- 深度学习
- 神经网络
- 算法

## 🔗 关系网络

- **人工智能** → 包含 → **机器学习**
- **机器学习** → 分支 → **深度学习**
- **深度学习** → 使用 → **神经网络**

## 📚 源记忆

- `abc123de-...`
- `fgh567ij-...`
- `klm890no-...`

---

*此聚类由 MemoryBrain 系统自动发现和组织*
```

### 3. 情境记忆文件 (contextual_memories/.../context.md)

```markdown
# 情境记忆: AI技术学习之旅

## 📖 事件概述

**系统学习了人工智能的基础知识，包括机器学习、深度学习等核心概念**

## 🕐 时空信息

- **发生时间**: 2024-04-09 10:30:25
- **发生地点**: 在线对话环境
- **参与人员**: 用户, GPT-4
- **重要性**: 高
- **状态**: 活跃

## 🤔 深度分析

### 为什么发生
为了深入理解人工智能技术的基本原理和发展趋势，为后续的学习和工作提供理论基础。

### 如何发生
通过多轮对话交流，从基础概念开始，逐步深入到具体技术实现，形成了完整的知识体系。

## 🔗 相关记忆

- `abc123de-...`
- `fgh567ij-...`
- `klm890no-...`

## 🏷️ 源知识聚类

- 源聚类: cluster_abc123de-...

---

*此情境记忆由 MemoryBrain 系统自动构建*
```

## 🔧 元数据文件格式

### 离散记忆元数据 (metadata.json)

```json
{
  "id": "abc123de-1234-5678-90ab-abcdef123456",
  "title": "人工智能基础概念讨论",
  "content": "完整的对话内容...",
  "event_time": "2024-04-09T10:30:25.123456",
  "ingestion_time": "2024-04-09T10:30:25.123456",
  "metadata": {
    "platform": "gpt-4",
    "importance": "high",
    "topic": "人工智能",
    "participants": ["用户", "GPT-4"]
  },
  "tags": ["平台:gpt-4", "主题:人工智能", "重要性:高"],
  "source_file": "/path/to/memory.md"
}
```

### 知识聚类配置 (config.yaml)

```yaml
id: cluster_abc123de-...
name: AI技术相关聚类
entities:
  - AI技术
  - 机器学习
  - 深度学习
  - 神经网络
relationships:
  - subject: 人工智能
    relation: 包含
    object: 机器学习
  - subject: 机器学习
    relation: 分支
    object: 深度学习
summary: 包含 5 个相关的人工智能技术记忆
confidence: 0.85
source_memories:
  - abc123de-...
  - fgh567ij-...
created_time: 2024-04-09T11:00:00.123456
last_updated: 2024-04-09T11:00:00.123456
```

## 🚀 使用场景

### 场景 1: 创建新的 MemoryBrain 硬盘

```bash
# 在移动硬盘上创建 MemoryBrain
python start_memorybrain.py
# 选择 "创建新的 MemoryBrain"
# 输入: /Volumes/MyPassport
```

结果：
- 在 MyPassport 上创建完整的 MemoryBrain 文件夹结构
- 生成启动脚本 (start.bat, start.sh)
- 创建系统说明文档

### 场景 2: 日常使用

```bash
# 插入移动硬盘，运行启动脚本
cd /Volumes/MyPassport/MemoryBrain
python start_memorybrain.py

# 摄入新的对话记忆
> ingest 这是一段关于机器学习的对话...

# 系统自动：
# 1. 创建 discrete_memories/20240409_.../ 文件夹
# 2. 生成 memory.md 和 metadata.json
# 3. 触发知识进化，可能创建新的聚类
# 4. 构建情境记忆
```

### 场景 3: 记忆迁移

```bash
# 直接复制整个文件夹
cp -r /Volumes/MyPassport/MemoryBrain /Volumes/NewDrive/

# 在新设备上直接使用
cd /Volumes/NewDrive/MemoryBrain
python start_memorybrain.py
# 系统自动识别并加载所有记忆
```

### 场景 4: 备份和同步

```bash
# 创建完整备份
> backup /Users/name/Backups/

# 结果：
# - 创建 memorybrain_backup_20240409_.../ 文件夹
# - 包含完整的 MemoryBrain 结构
# - 包含备份信息文件
```

## 🔄 数据处理流程

### 记忆摄入流程

```
用户输入对话内容
    │
    ▼
生成唯一ID和时间戳
    │
    ▼
创建离散记忆文件夹
    │
    ├──→ 生成 memory.md (人类可读格式)
    │
    ├──→ 生成 metadata.json (机器可读格式)
    │
    └──→ 更新索引文件
            │
            ▼
触发知识进化分析
    │
    ├──→ 实体提取和关系发现
    │
    ├──→ 创建知识聚类文件夹
    │
    └──→ 构建情境记忆文件夹
```

### 文件夹命名规则

- **离散记忆**: `YYYYMMDD_HHMMSS_<8位ID>`
  - 示例: `20240409_103025_abc123de`

- **知识聚类**: `cluster_<8位ID>`
  - 示例: `cluster_abc123de`

- **情境记忆**: `context_<8位ID>`
  - 示例: `context_abc123de`

## 💡 优势特点

### 📱 极致便携性
- **即插即用**：插入任何电脑即可使用
- **零配置**：无需安装数据库或复杂环境
- **跨平台**：支持 Windows、macOS、Linux

### 🔒 数据主权
- **完全本地**：所有数据物理存储在您的硬盘上
- **透明结构**：人类可读的 Markdown 文件
- **完全控制**：您可以直接编辑、备份、迁移

### 🔄 易于维护
- **直观结构**：三层架构清晰可见
- **独立文件**：每个记忆独立存储，互不依赖
- **版本友好**：适合 Git 等版本控制系统

### 📊 便于分析
- **标准格式**：Markdown + JSON/YAML
- **工具兼容**：可用任何文本编辑器打开
- **批量处理**：支持脚本批量操作

## 🛠️ 高级用法

### 手动编辑记忆

您可以直接用文本编辑器打开任何 `.md` 文件进行编辑：

```bash
# 使用 VS Code 编辑记忆
code /Volumes/MyPassport/MemoryBrain/discrete_memories/20240409_.../memory.md

# 使用 Typora 阅读聚类
typora /Volumes/MyPassport/MemoryBrain/knowledge_clusters/cluster_.../cluster.md
```

### 批量操作

```python
import os
from pathlib import Path

# 遍历所有离散记忆
memorybrain_path = Path("/Volumes/MyPassport/MemoryBrain")
discrete_path = memorybrain_path / "discrete_memories"

for folder in discrete_path.iterdir():
    if folder.is_dir():
        md_file = folder / "memory.md"
        if md_file.exists():
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
            # 进行批量处理...
```

### 与其他工具集成

```bash
# 使用 Pandoc 转换格式
pandoc memory.md -f markdown -t html -o memory.html

# 使用 Git 进行版本控制
cd /Volumes/MyPassport/MemoryBrain
git init
git add .
git commit -m "添加新的记忆"
```

## 🔍 故障排除

### 问题 1: 文件夹结构损坏

**症状**: 系统无法识别记忆文件夹

**解决方案**:
1. 检查 `system_metadata/` 下的索引文件
2. 重新运行系统，选择"重新索引"
3. 手动修复损坏的 JSON/YAML 文件

### 问题 2: 文件编码问题

**症状**: 中文显示乱码

**解决方案**:
1. 确保使用 UTF-8 编码
2. 检查文件开头的 BOM 标记
3. 使用支持 UTF-8 的编辑器

### 问题 3: 性能问题

**症状**: 大量记忆时操作缓慢

**解决方案**:
1. 定期清理过期记忆
2. 使用 SSD 移动硬盘
3. 分批处理大量数据

## 📈 性能特征

- **存储容量**: 每个记忆约 10-50KB
- **读取速度**: SSD 上约 1000 记忆/秒
- **搜索速度**: 基于文件名的快速搜索
- **备份速度**: 与普通文件复制相同

MemoryBrain 文件夹存储系统将您的记忆变成了真正的物理资产，让数据主权变得触手可及！ 🧠💾