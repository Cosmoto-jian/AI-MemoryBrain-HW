# MemoryBrain - 移动外置记忆大脑系统 🧠💾

**MemoryBrain** 是一个基于三层时序记忆架构的移动外置记忆大脑系统，专注于用户数据主权和知识可移植性。系统实现了即插即用的记忆管理体验，支持跨设备的记忆连续性和知识自进化。

## 📢 重要更新 - v2.0 模块化重构版本

### 🚀 全新特性

**1. 模块化架构重构**
- ✅ **core/** - 数据模型和核心系统
- ✅ **storage/** - 数据库管理和压缩存储
- ✅ **processing/** - 智能数据处理和NLP分析
- ✅ **interfaces/** - 用户界面（CLI/GUI）
- ✅ **utils/** - 工具函数和辅助模块

**2. 增强的智能知识进化**
- 🔍 真正的NLP处理引擎（spaCy集成）
- 🧠 基于语义的聚类算法（DBSCAN + 层次聚类）
- 🔗 智能关系发现和知识图谱构建
- 📊 自动事件检测和情境建模

**3. 混合检索策略**
- 🔍 向量相似性搜索（FAISS）
- 📝 关键词搜索
- 🤖 语义理解查询
- ⚡ 混合结果融合和重排序

**4. 异步性能优化**
- 🔄 后台知识进化处理
- ⚡ 异步文件操作
- 📈 增量索引更新
- 🎯 性能监控和优化

## 🎯 核心使命

### 🔒 夺回数据主权
- **您的数据属于您**：所有与大模型的对话数据完全由您掌控
- **拒绝数据圈占**：不再让大模型供应商垄断您的知识资产
- **本地优先存储**：数据始终存储在您信任的设备中

### 📱 真正的移动记忆
- **即插即用**：插入设备即启动，瞬间获得完整记忆上下文
- **无缝迁移**：记忆大脑自由在不同终端间迁移
- **持续进化**：记忆库随使用时间不断丰富和智能优化

### 🧠 三层记忆架构
- **离散数据层**：原始对话的标准化存储
- **进化层**：智能知识聚类和结构优化
- **情境层**：完整的事件记忆和决策支持

## 🌟 为什么选择 MemoryBrain？

### 对比传统方案

| 特性 | 传统大模型 | MemoryBrain |
|------|-----------|-------------|
| 数据所有权 | 供应商所有 | **用户完全拥有** |
| 数据可移植性 | 锁定在平台 | **自由迁移** |
| 记忆持久性 | 会话结束即消失 | **永久保存** |
| 上下文连续性 | 每次重新开始 | **持续积累** |
| 隐私保护 | 数据可能被用于训练 | **本地处理，完全私密** |

### 实际应用场景

#### 🎓 学习助手
- 保存所有学习对话，构建个人知识库
- 跨会话的知识关联和深度理解
- 随时回顾重要概念和决策过程

#### 💼 工作伙伴
- 记录重要讨论和决策过程
- 快速检索历史信息和解决方案
- 保持项目连续性和团队协作

#### 🔬 研究工具
- 保存研究过程中的所有思考和发现
- 构建个人研究知识图谱
- 发现跨领域知识关联

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    MemoryBrain 移动记忆大脑                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                 移动硬件接口层                       │    │
│  │              (硬件即插即用设计)                      │    │
│  └─────────────────────────────────────────────────────┘    │
│           ↓                                    ↓            │
│  ┌───────────────┐                          ┌───────────────┐│
│  │ 一键摄入接口   │                          │   REST API    ││
│  │ Ingestion UI  │                          │   SDK 接口    ││
│  └───────────────┘                          └───────────────┘│
│           ↓                                    ↓            │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                  三层记忆架构                       │    │
│  ├─────────────────────────────────────────────────────┤    │
│  │  情境层 (Context Layer) - 完整事件记忆              │    │
│  │  进化层 (Evolution Layer) - 知识聚类整合            │    │
│  │  离散层 (Discrete Layer) - 原始数据标准化           │    │
│  └─────────────────────────────────────────────────────┘    │
│                         ↓                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                   本地存储引擎                       │    │
│  │            (用户完全控制的数据主权)                  │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 快速体验

### 即插即用演示

1. **插入设备**
```bash
# 连接移动硬盘到任意电脑
cd /Volumes/MemoryBrain
```

2. **一键启动**
```bash
# 启动记忆大脑
python start_memorybrain.py

# 或使用硬件接口
python hardware_interface/ingestion_window.py
```

3. **开始摄入记忆**
   - 打开简洁的摄入界面
   - 粘贴与大模型的对话内容
   - 点击"保存记忆"按钮
   - 完成！您的知识已安全存储

### 编程接口

```python
from memorybrain import MemoryBrain

# 初始化您的记忆大脑
brain = MemoryBrain(storage_path="/Volumes/MyMemoryDrive")

# 摄入新的对话记忆
memory_id = brain.ingest_conversation("""
User: 什么是人工智能？
Assistant: 人工智能是模拟人类智能行为的技术...
""", metadata={
    "model": "gpt-4",
    "timestamp": "2024-01-01T10:00:00"
})

# 搜索相关记忆
results = brain.search_memory("人工智能发展")
for result in results:
    print(f"记忆片段: {result.content}")
    print(f"相关度: {result.relevance}")

# 获取完整上下文
context = brain.get_context(memory_id)
print(f"记忆上下文: {context.summary}")

# 导出记忆库
brain.export_memories("my_memories.md")
```

## 📦 核心组件

### 1. 一键摄入接口 (`hardware_interface/`)

#### IngestionWindow
极简的对话摄入界面：
- **一键粘贴**：直接粘贴任意格式的对话内容
- **智能识别**：自动识别对话结构和参与者
- **格式转换**：自动转换为标准 Markdown 格式
- **元数据提取**：自动提取时间、模型类型等信息

#### APIServer
RESTful API 服务：
- 标准化的记忆操作接口
- 支持多客户端同时访问
- 完整的认证和权限控制

### 2. 三层记忆引擎 (`memory/`)

#### 离散数据层 (Discrete Layer)
- **原始数据保存**：完整保留对话原始内容
- **标准化处理**：统一格式便于后续处理
- **元数据丰富**：添加时间和来源信息
- **向量化存储**：支持语义搜索

#### 进化层 (Evolution Layer)
- **实体提取**：识别对话中的关键概念和实体
- **关系发现**：发现知识间的关联关系
- **知识聚类**：将相关概念组织成知识群
- **结构优化**：构建层次化的知识体系

#### 情境层 (Context Layer)
- **事件识别**：将对话转化为具体事件
- **情境构建**：记录事件的完整上下文
- **时间线管理**：维护事件的时间顺序
- **关联发现**：连接相关的事件和决策

### 3. 智能检索系统 (`context/`)

#### MemoryRetriever
多策略记忆检索：
- **语义搜索**：基于向量相似性的智能搜索
- **情境检索**：基于事件和上下文的搜索
- **时间线查询**：按时间顺序检索记忆
- **关联发现**：发现间接相关的记忆片段

#### ContextEngine
上下文感知服务：
- **智能摘要**：自动生成记忆摘要
- **关联推荐**：推荐相关记忆内容
- **决策支持**：基于历史记忆提供建议
- **连续对话**：维护跨会话的对话状态

### 4. 本地存储引擎 (`storage/`)

#### LocalStorage
本地文件系统管理：
- **分层存储**：按记忆层级组织文件结构
- **版本控制**：支持记忆的版本管理
- **完整性验证**：确保数据完整性和一致性
- **快速访问**：优化的文件访问性能

#### VectorDB
本地向量数据库：
- **语义索引**：高效的向量相似性搜索
- **增量更新**：支持动态添加和更新
- **内存优化**：平衡性能和资源使用
- **持久化存储**：可靠的向量数据保存

## 🛠️ 安装与配置

### 系统要求

- **操作系统**：Windows 10+, macOS 10.15+, Linux
- **Python**：3.8+
- **存储空间**：至少 1GB 可用空间
- **内存**：4GB+ RAM（推荐 8GB）

### 快速安装

1. **准备移动硬盘**
```bash
# 格式化硬盘为合适文件系统
# 创建 MemoryBrain 目录
mkdir /Volumes/MyDrive/MemoryBrain
cd /Volumes/MyDrive/MemoryBrain
```

2. **安装依赖**
```bash
# 克隆或复制 MemoryBrain 到移动硬盘
git clone <repository> .

# 安装核心依赖
pip install -r requirements.txt

# 安装 NLP 模型
python -m spacy download en_core_web_sm
```

3. **初始化配置**
```bash
# 创建配置文件
cp config.example.json config.json

# 编辑配置
nano config.json

# 初始化记忆库
python init_memorybrain.py
```

### 配置选项

```json
{
  "storage_path": "/Volumes/MyDrive/MemoryBrain/data",
  "encryption_enabled": true,
  "vector_dimension": 384,
  "max_memory_size": "10GB",
  "auto_backup": true,
  "backup_interval": "24h"
}
```

## 📖 详细使用指南

### 基础操作

#### 1. 摄入对话记忆
```python
# 简单摄入
brain.ingest_conversation(dialogue_text)

# 带元数据的摄入
brain.ingest_conversation(dialogue_text, metadata={
    "model": "claude-3",
    "topic": "人工智能",
    "importance": "high"
})

# 批量摄入
brain.ingest_batch(conversations_list)
```

#### 2. 搜索和检索
```python
# 语义搜索
results = brain.search("机器学习算法")

# 情境搜索
events = brain.search_events(when="last week", who="GPT-4")

# 时间线查询
timeline = brain.get_timeline(days=30)

# 关联发现
related = brain.find_related(memory_id)
```

#### 3. 记忆管理
```python
# 查看记忆统计
stats = brain.get_statistics()
print(f"总记忆数: {stats.total_memories}")
print(f"知识集群: {stats.knowledge_clusters}")

# 导出记忆
brain.export_memories("backup.md")

# 清理过期记忆
brain.cleanup_old_memories(days=365)
```

### 高级功能

#### 自定义知识提取
```python
from memorybrain.processors import KnowledgeProcessor

class CustomProcessor(KnowledgeProcessor):
    def extract_entities(self, text):
        # 自定义实体提取逻辑
        pass
    
    def build_relationships(self, entities):
        # 自定义关系构建
        pass

# 注册自定义处理器
brain.register_processor(CustomProcessor())
```

#### 情境记忆构建
```python
# 手动构建情境记忆
event = brain.create_event({
    "what": "讨论深度学习框架选择",
    "where": "工作项目讨论",
    "who": ["我", "技术团队"],
    "why": "选择合适的技术栈",
    "when": "2024-01-01T14:00:00",
    "outcome": "决定使用 PyTorch"
})

# 添加事件关联
brain.link_events(event_id_1, event_id_2, "follow_up")
```

#### API 服务部署
```python
from memorybrain.server import APIServer

# 启动 API 服务
server = APIServer(brain, host="0.0.0.0", port=8000)
server.start()

# 客户端访问
import requests
response = requests.post("http://localhost:8000/api/memory/ingest", json={
    "content": dialogue_text,
    "metadata": {...}
})
```

## 🔧 硬件集成

### 移动硬盘优化

#### 文件系统结构
```
/MemoryBrain/
├── bin/                 # 可执行文件
│   ├── start_memorybrain.py
│   ├── ingestion_window.py
│   └── cli_tool.py
├── data/               # 记忆数据存储
│   ├── discrete/       # 离散数据层
│   ├── evolution/      # 进化层
│   ├── context/        # 情境层
│   └── vectors/        # 向量索引
├── config/             # 配置文件
│   ├── config.json
│   └── encryption.key
├── logs/              # 日志文件
└── docs/              # 文档
```

#### 自动启动配置

**Windows (autorun.inf)**
```ini
[AutoRun]
open=start_memorybrain.exe
icon=memorybrain.ico
label=MemoryBrain
```

**macOS/Linux (.desktop 文件)**
```desktop
[Desktop Entry]
Name=MemoryBrain
Exec=/Volumes/MemoryBrain/bin/start_memorybrain.py
Icon=/Volumes/MemoryBrain/assets/icon.png
Type=Application
Terminal=false
```

### 性能优化

#### 存储优化
- **分层存储**：热数据在内存，温数据在 SSD，冷数据在 HDD
- **压缩存储**：自动压缩历史数据
- **增量备份**：只备份变更部分
- **智能清理**：自动清理低价值记忆

#### 检索优化
- **多级缓存**：内存缓存热数据，磁盘缓存温数据
- **预计算索引**：后台预计算搜索索引
- **并行处理**：多线程处理复杂查询
- **结果分页**：支持大数据集的分页查询

## 🔒 安全与隐私

### 数据保护

#### 加密选项
```python
# 启用端到端加密
brain.enable_encryption(key="your-secret-key")

# 加密特定记忆
brain.encrypt_memory(memory_id, password="password")

# 安全擦除
brain.secure_wipe(memory_id)
```

#### 隐私控制
- **本地处理**：所有数据处理在本地完成
- **选择性同步**：只同步用户允许的数据
- **匿名化选项**：敏感信息自动匿名化
- **权限管理**：细粒度的访问控制

### 数据迁移

#### 完整迁移
```bash
# 创建完整备份
python backup_memorybrain.py --full

# 恢复到新设备
python restore_memorybrain.py --backup backup.zip
```

#### 选择性迁移
```python
# 只迁移特定主题的记忆
brain.migrate_memories(topics=["工作", "学习"])

# 按时间范围迁移
brain.migrate_memories(date_range=("2024-01-01", "2024-12-31"))

# 按重要性迁移
brain.migrate_memories(importance_threshold=0.8)
```

## 📊 性能基准

### 测试环境
- CPU: Intel i7-10700K
- RAM: 32GB
- Storage: NVMe SSD
- OS: Ubuntu 22.04

### 性能指标

| 操作 | 数据量 | 响应时间 |
|------|--------|----------|
| 记忆摄入 | 1,000 字符 | < 50ms |
| 语义搜索 | 10,000 记忆 | < 100ms |
| 情境检索 | 1,000 事件 | < 200ms |
| 知识提取 | 100 实体 | < 500ms |

### 资源使用

| 组件 | 内存使用 | 磁盘空间 |
|------|----------|----------|
| 核心引擎 | 200MB | 50MB |
| 向量索引 | 100MB/万记忆 | 10MB/万记忆 |
| 完整系统 | 500MB | 100MB + 数据 |

## 🧪 测试与验证

### 单元测试
```bash
# 运行核心功能测试
python -m pytest tests/core/ -v

# 测试知识提取
python -m pytest tests/knowledge/ -v

# 测试检索性能
python -m pytest tests/retrieval/ -v
```

### 集成测试
```python
# 端到端测试
async def test_full_workflow():
    brain = MemoryBrain()
    
    # 摄入测试数据
    memory_id = brain.ingest_conversation(test_dialogue)
    
    # 验证知识提取
    entities = brain.get_entities(memory_id)
    assert len(entities) > 0
    
    # 测试检索
    results = brain.search("test topic")
    assert len(results) > 0
    
    # 验证情境构建
    events = brain.get_events()
    assert len(events) > 0
    
    print("✅ 端到端测试通过")
```

## 🤝 贡献指南

我们欢迎各种形式的贡献！

### 开发规范
- **代码风格**：遵循 PEP 8
- **类型注解**：所有函数添加类型提示
- **文档字符串**：详细的函数和类文档
- **测试覆盖**：新功能必须有测试

### 提交流程
1. Fork 项目并创建分支
2. 实现功能并添加测试
3. 更新相关文档
4. 提交 Pull Request

## 📄 许可证

MemoryBrain 采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 了解详情。

## 🌟 致谢

感谢所有为构建用户数据主权而奋斗的开发者和研究人员。

---

**MemoryBrain** - 您的数据，您的记忆，您的掌控。让知识真正属于您。 🧠💾