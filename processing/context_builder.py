#!/usr/bin/env python3
"""
MemoryBrain Context Builder
情境记忆构建和事件检测
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import defaultdict
import re

from core.data_models import KnowledgeCluster, DiscreteMemory, ContextualMemory
from processing.knowledge_evolution import NLPEngine


class EventDetector:
    """事件检测器"""

    def __init__(self):
        self.nlp_engine = NLPEngine()
        # 事件关键词模式
        self.event_patterns = {
            'learning': ['学习', '了解', '研究', '探索', '发现', '认识'],
            'problem_solving': ['解决', '问题', '困难', '挑战', '调试', '修复'],
            'discussion': ['讨论', '交流', '对话', '聊天', '分享', '探讨'],
            'planning': ['计划', '安排', '制定', '目标', '策略', '方案'],
            'decision': ['决定', '选择', '判断', '评估', '考虑', '权衡'],
            'creation': ['创建', '设计', '开发', '编写', '制作', '构建']
        }

    def detect_event_type(self, content: str) -> str:
        """检测事件类型"""
        content_lower = content.lower()

        for event_type, keywords in self.event_patterns.items():
            if any(keyword in content_lower for keyword in keywords):
                return event_type

        return 'general'  # 默认类型

    def extract_temporal_info(self, content: str) -> Dict[str, Any]:
        """提取时间信息"""
        temporal_info = {
            'has_time_reference': False,
            'time_expressions': [],
            'relative_time': None
        }

        # 时间表达式模式
        time_patterns = [
            r'\d{4}年\d{1,2}月\d{1,2}日',
            r'\d{1,2}月\d{1,2}日',
            r'昨天|今天|明天|前天|后天',
            r'上周|这周|下周|上个月|这个月|下个月',
            r'早上|上午|中午|下午|晚上|夜里|凌晨'
        ]

        for pattern in time_patterns:
            matches = re.findall(pattern, content)
            if matches:
                temporal_info['has_time_reference'] = True
                temporal_info['time_expressions'].extend(matches)

        return temporal_info


class ContextBuilder:
    """情境构建器 - 增强版"""

    def __init__(self):
        self.contextual_memories = {}
        self.nlp_engine = NLPEngine()
        self.event_detector = EventDetector()

    def build_context(self, clusters: List[KnowledgeCluster],
                     memories: List[DiscreteMemory]) -> List[ContextualMemory]:
        """构建情境记忆（增强版）"""
        contextual_memories = []

        # 1. 基于聚类构建情境
        for cluster in clusters:
            cluster_contexts = self._build_cluster_context(cluster, memories)
            contextual_memories.extend(cluster_contexts)

        # 2. 基于时间线构建情境
        timeline_contexts = self._build_timeline_contexts(memories)
        contextual_memories.extend(timeline_contexts)

        # 3. 基于事件构建情境
        event_contexts = self._build_event_contexts(memories)
        contextual_memories.extend(event_contexts)

        # 4. 去重和优化
        optimized_contexts = self._optimize_contextual_memories(contextual_memories)

        return optimized_contexts

    def _build_cluster_context(self, cluster: KnowledgeCluster,
                             memories: List[DiscreteMemory]) -> List[ContextualMemory]:
        """基于聚类构建情境"""
        cluster_memories = [
            m for m in memories
            if m.id in cluster.source_memories
        ]

        if not cluster_memories:
            return []

        contextual_memories = []

        # 分析聚类内容
        what = self._extract_what(cluster, cluster_memories)
        where = self._extract_where(cluster_memories)
        who = self._extract_who(cluster_memories)
        why = self._extract_why(cluster, cluster_memories)
        when = self._extract_when(cluster_memories)

        # 创建时间线
        context_time = max(m.event_time for m in cluster_memories)

        contextual_memory = ContextualMemory(
            id=f"context_cluster_{cluster.id}",
            what=what,
            where=where,
            who=who,
            why=why,
            context_time=context_time,
            source_cluster=cluster.id,
            related_memories=cluster.source_memories
        )

        contextual_memories.append(contextual_memory)

        return contextual_memories

    def _build_timeline_contexts(self, memories: List[DiscreteMemory]) -> List[ContextualMemory]:
        """基于时间线构建情境"""
        if len(memories) < 3:  # 至少需要3个记忆才能形成时间线
            return []

        # 按时间排序
        sorted_memories = sorted(memories, key=lambda x: x.event_time)

        timeline_contexts = []

        # 检测时间序列模式
        time_windows = self._detect_time_windows(sorted_memories)

        for window_memories in time_windows:
            if len(window_memories) >= 2:
                context = self._create_timeline_context(window_memories)
                timeline_contexts.append(context)

        return timeline_contexts

    def _build_event_contexts(self, memories: List[DiscreteMemory]) -> List[ContextualMemory]:
        """基于事件构建情境"""
        event_contexts = []
        event_groups = defaultdict(list)

        # 按事件类型分组
        for memory in memories:
            event_type = self.event_detector.detect_event_type(memory.content)
            event_groups[event_type].append(memory)

        # 为每个事件类型创建情境
        for event_type, event_memories in event_groups.items():
            if len(event_memories) >= 2:
                context = self._create_event_context(event_type, event_memories)
                event_contexts.append(context)

        return event_contexts

    def _detect_time_windows(self, memories: List[DiscreteMemory]) -> List[List[DiscreteMemory]]:
        """检测时间窗口"""
        windows = []
        current_window = [memories[0]]

        for i in range(1, len(memories)):
            time_diff = memories[i].event_time - memories[i-1].event_time

            # 如果时间间隔小于1小时，认为是同一时间窗口
            if time_diff <= timedelta(hours=1):
                current_window.append(memories[i])
            else:
                if len(current_window) >= 2:
                    windows.append(current_window)
                current_window = [memories[i]]

        # 添加最后一个窗口
        if len(current_window) >= 2:
            windows.append(current_window)

        return windows

    def _extract_what(self, cluster: KnowledgeCluster,
                     memories: List[DiscreteMemory]) -> str:
        """提取发生了什么（增强版）"""
        if len(memories) == 1:
            return memories[0].content[:100] + "..."

        # 基于聚类实体生成描述
        main_entities = cluster.entities[:3]

        # 检测事件类型
        event_types = []
        for memory in memories:
            event_type = self.event_detector.detect_event_type(memory.content)
            if event_type != 'general':
                event_types.append(event_type)

        if event_types:
            main_event = max(set(event_types), key=event_types.count)
            event_descriptions = {
                'learning': '学习探索',
                'problem_solving': '解决问题',
                'discussion': '讨论交流',
                'planning': '计划制定',
                'decision': '决策判断',
                'creation': '创作开发'
            }
            event_desc = event_descriptions.get(main_event, '交流')
            return f"{event_desc}了关于 {', '.join(main_entities)} 的内容"

        return f"讨论了 {len(cluster.entities)} 个相关主题: {', '.join(main_entities)}"

    def _extract_where(self, memories: List[DiscreteMemory]) -> str:
        """提取在哪里发生（增强版）"""
        locations = []
        platforms = []

        for memory in memories:
            if 'location' in memory.metadata:
                locations.append(memory.metadata['location'])
            if 'platform' in memory.metadata:
                platforms.append(memory.metadata['platform'])

        if locations:
            return locations[0]
        elif platforms:
            return f"在线平台({platforms[0]})"
        else:
            # 从内容中提取位置信息
            for memory in memories:
                content = memory.content.lower()
                if '在家' in content or '家里' in content:
                    return "家中"
                elif '在办公室' in content or '公司' in content:
                    return "办公室"
                elif '在学校' in content or '教室' in content:
                    return "学校"

            return "在线对话"

    def _extract_who(self, memories: List[DiscreteMemory]) -> List[str]:
        """提取谁参与（增强版）"""
        participants = set()

        for memory in memories:
            if 'participants' in memory.metadata:
                participants.update(memory.metadata['participants'])
            else:
                # 从内容中提取参与者
                content = memory.content.lower()
                if any(prompt in content for prompt in ['user:', '用户:', '我']):
                    participants.add('用户')
                if any(prompt in content for prompt in ['assistant:', '助手:', 'ai:', 'ai：']):
                    participants.add('AI助手')

                # 提取提到的其他人
                mentioned_people = self.nlp_engine.extract_entities(memory.content)
                for entity in mentioned_people:
                    if self._is_person_name(entity):
                        participants.add(entity)

        return list(participants) if participants else ['用户', 'AI助手']

    def _extract_why(self, cluster: KnowledgeCluster,
                    memories: List[DiscreteMemory]) -> str:
        """提取为何发生（增强版）"""
        # 基于内容分析动机
        content_text = " ".join([m.content for m in memories])

        # 检测意图
        if any(word in content_text for word in ['为什么', '原因', '原理', '机制']):
            return "求知探索"
        elif any(word in content_text for word in ['怎么办', '解决', '方法', '步骤']):
            return "解决问题"
        elif any(word in content_text for word in ['比较', '对比', '区别', '差异']):
            return "对比分析"
        elif any(word in content_text for word in ['计划', '安排', '准备', '打算']):
            return "规划安排"
        elif any(word in content_text for word in ['建议', '推荐', '意见', '看法']):
            return "寻求建议"
        else:
            return "信息交流"

    def _extract_when(self, memories: List[DiscreteMemory]) -> str:
        """提取时间信息"""
        if not memories:
            return ""

        # 获取时间范围
        start_time = min(m.event_time for m in memories)
        end_time = max(m.event_time for m in memories)

        if start_time == end_time:
            return start_time.strftime("%Y-%m-%d %H:%M")
        else:
            duration = end_time - start_time
            if duration <= timedelta(minutes=30):
                return f"{start_time.strftime('%Y-%m-%d %H:%M')} (约{duration.seconds//60}分钟)"
            else:
                return f"{start_time.strftime('%Y-%m-%d %H:%M')} - {end_time.strftime('%H:%M')}"

    def _create_timeline_context(self, window_memories: List[DiscreteMemory]) -> ContextualMemory:
        """创建时间线情境"""
        start_time = min(m.event_time for m in window_memories)
        end_time = max(m.event_time for m in window_memories)

        # 生成描述
        duration = end_time - start_time
        what = f"持续 {duration.seconds//60} 分钟的连续对话"

        # 提取主题
        all_content = " ".join([m.content for m in window_memories])
        keywords = self.nlp_engine.extract_keywords(all_content, 3)
        if keywords:
            what += f"，主要讨论 {', '.join(keywords)}"

        return ContextualMemory(
            id=f"context_timeline_{start_time.timestamp()}",
            what=what,
            where=self._extract_where(window_memories),
            who=self._extract_who(window_memories),
            why="连续交流",
            context_time=end_time,
            source_cluster="timeline",
            related_memories=[m.id for m in window_memories]
        )

    def _create_event_context(self, event_type: str,
                            event_memories: List[DiscreteMemory]) -> ContextualMemory:
        """创建事件情境"""
        event_descriptions = {
            'learning': '学习活动',
            'problem_solving': '问题解决过程',
            'discussion': '讨论交流',
            'planning': '计划制定',
            'decision': '决策过程',
            'creation': '创作活动'
        }

        what = event_descriptions.get(event_type, '特定活动')

        # 添加细节
        all_content = " ".join([m.content for m in event_memories])
        keywords = self.nlp_engine.extract_keywords(all_content, 3)
        if keywords:
            what += f"，涉及 {', '.join(keywords)}"

        context_time = max(m.event_time for m in event_memories)

        return ContextualMemory(
            id=f"context_event_{event_type}_{context_time.timestamp()}",
            what=what,
            where=self._extract_where(event_memories),
            who=self._extract_who(event_memories),
            why=f"进行{event_descriptions.get(event_type, '相关')}活动",
            context_time=context_time,
            source_cluster=f"event_{event_type}",
            related_memories=[m.id for m in event_memories]
        )

    def _is_person_name(self, entity: str) -> bool:
        """判断是否为人物姓名"""
        # 简化的判断逻辑
        if len(entity) < 2 or len(entity) > 10:
            return False

        # 排除常见非人名词汇
        non_person_words = ['系统', '软件', '程序', '技术', '方法', '问题', '解决方案']
        if any(word in entity for word in non_person_words):
            return False

        return True

    def _optimize_contextual_memories(self, contexts: List[ContextualMemory]) -> List[ContextualMemory]:
        """优化情境记忆"""
        # 1. 去重
        unique_contexts = []
        seen_what = set()

        for context in contexts:
            what_key = context.what[:50]  # 使用前50个字符作为去重键
            if what_key not in seen_what:
                unique_contexts.append(context)
                seen_what.add(what_key)

        # 2. 按时间排序
        unique_contexts.sort(key=lambda x: x.context_time, reverse=True)

        # 3. 限制数量
        return unique_contexts[:50]  # 最多保留50个情境记忆