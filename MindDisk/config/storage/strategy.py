#!/usr/bin/env python3
"""
MindDisk Storage Strategy Configuration
存储策略配置文件
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class CompressionConfig:
    """压缩配置"""
    enabled: bool = True
    level: int = 6  # 1-9, 9为最高压缩率
    algorithm: str = "zlib"  # zlib, gzip, bz2
    min_size_threshold: int = 1024  # 最小压缩大小阈值（字节）


@dataclass
class BackupConfig:
    """备份配置"""
    enabled: bool = True
    frequency: str = "daily"  # daily, weekly, monthly
    retention_days: int = 30
    auto_cleanup: bool = True
    compression: bool = True
    backup_metadata: bool = True


@dataclass
class ArchiveConfig:
    """归档配置"""
    enabled: bool = True
    threshold_days: int = 90
    archive_clusters: bool = True
    archive_contexts: bool = True
    preserve_relationships: bool = True


@dataclass
class IndexConfig:
    """索引配置"""
    rebuild_strategy: str = "incremental"  # incremental, full
    auto_rebuild_threshold: float = 0.5  # 50%新数据时自动重建
    cache_embeddings: bool = True
    index_compression: bool = False
    faiss_index_type: str = "FlatIP"  # FlatIP, IVFFlat, HNSW


@dataclass
class PerformanceConfig:
    """性能配置"""
    max_memory_usage: int = 1024  # MB
    query_timeout: int = 30  # 秒
    batch_size: int = 1000  # 批量操作大小
    async_processing: bool = True
    cache_size: int = 100  # 缓存大小


class StorageStrategy:
    """存储策略管理器"""

    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path("config/storage/strategy.json")
        self.config_path.parent.mkdir(exist_ok=True, parents=True)

        # 默认配置
        self.compression = CompressionConfig()
        self.backup = BackupConfig()
        self.archive = ArchiveConfig()
        self.index = IndexConfig()
        self.performance = PerformanceConfig()

        # 加载现有配置
        self.load_config()

    def load_config(self) -> bool:
        """加载配置文件"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)

                # 更新配置
                if 'compression' in config_data:
                    self.compression = CompressionConfig(**config_data['compression'])
                if 'backup' in config_data:
                    self.backup = BackupConfig(**config_data['backup'])
                if 'archive' in config_data:
                    self.archive = ArchiveConfig(**config_data['archive'])
                if 'index' in config_data:
                    self.index = IndexConfig(**config_data['index'])
                if 'performance' in config_data:
                    self.performance = PerformanceConfig(**config_data['performance'])

                print(f"存储策略配置已从 {self.config_path} 加载")
                return True
            else:
                print(f"配置文件不存在，使用默认配置")
                return False

        except Exception as e:
            print(f"加载存储策略配置失败: {e}")
            return False

    def save_config(self) -> bool:
        """保存配置文件"""
        try:
            config_data = {
                'compression': asdict(self.compression),
                'backup': asdict(self.backup),
                'archive': asdict(self.archive),
                'index': asdict(self.index),
                'performance': asdict(self.performance),
                'last_updated': datetime.now().isoformat()
            }

            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            print(f"存储策略配置已保存到 {self.config_path}")
            return True

        except Exception as e:
            print(f"保存存储策略配置失败: {e}")
            return False

    def update_compression_config(self, **kwargs):
        """更新压缩配置"""
        for key, value in kwargs.items():
            if hasattr(self.compression, key):
                setattr(self.compression, key, value)
        self.save_config()

    def update_backup_config(self, **kwargs):
        """更新备份配置"""
        for key, value in kwargs.items():
            if hasattr(self.backup, key):
                setattr(self.backup, key, value)
        self.save_config()

    def update_archive_config(self, **kwargs):
        """更新归档配置"""
        for key, value in kwargs.items():
            if hasattr(self.archive, key):
                setattr(self.archive, key, value)
        self.save_config()

    def update_index_config(self, **kwargs):
        """更新索引配置"""
        for key, value in kwargs.items():
            if hasattr(self.index, key):
                setattr(self.index, key, value)
        self.save_config()

    def update_performance_config(self, **kwargs):
        """更新性能配置"""
        for key, value in kwargs.items():
            if hasattr(self.performance, key):
                setattr(self.performance, key, value)
        self.save_config()

    def get_storage_efficiency(self) -> Dict[str, Any]:
        """获取存储效率信息"""
        return {
            'compression_enabled': self.compression.enabled,
            'compression_level': self.compression.level,
            'compression_algorithm': self.compression.algorithm,
            'backup_enabled': self.backup.enabled,
            'backup_frequency': self.backup.frequency,
            'archive_enabled': self.archive.enabled,
            'archive_threshold_days': self.archive.threshold_days,
            'index_rebuild_strategy': self.index.rebuild_strategy,
            'auto_rebuild_threshold': self.index.auto_rebuild_threshold,
            'max_memory_usage_mb': self.performance.max_memory_usage,
            'async_processing': self.performance.async_processing
        }

    def validate_config(self) -> bool:
        """验证配置的有效性"""
        try:
            # 验证压缩配置
            if not 1 <= self.compression.level <= 9:
                raise ValueError("压缩级别必须在1-9之间")

            if self.compression.algorithm not in ["zlib", "gzip", "bz2"]:
                raise ValueError("不支持的压缩算法")

            # 验证备份配置
            if self.backup.frequency not in ["daily", "weekly", "monthly"]:
                raise ValueError("不支持的备份频率")

            if self.backup.retention_days < 1:
                raise ValueError("备份保留天数必须大于0")

            # 验证归档配置
            if self.archive.threshold_days < 1:
                raise ValueError("归档阈值天数必须大于0")

            # 验证索引配置
            if self.index.rebuild_strategy not in ["incremental", "full"]:
                raise ValueError("不支持的索引重建策略")

            if not 0 < self.index.auto_rebuild_threshold <= 1:
                raise ValueError("自动重建阈值必须在0-1之间")

            if self.index.faiss_index_type not in ["FlatIP", "IVFFlat", "HNSW"]:
                raise ValueError("不支持的FAISS索引类型")

            # 验证性能配置
            if self.performance.max_memory_usage < 64:
                raise ValueError("最大内存使用量不能小于64MB")

            if self.performance.query_timeout < 1:
                raise ValueError("查询超时时间必须大于0秒")

            if self.performance.batch_size < 1:
                raise ValueError("批量操作大小必须大于0")

            return True

        except Exception as e:
            print(f"配置验证失败: {e}")
            return False

    def get_optimal_settings(self, available_memory_mb: int = 1024, data_size_gb: float = 1.0) -> Dict[str, Any]:
        """根据系统资源获取最优配置"""
        optimal_config = {}

        # 根据可用内存调整性能配置
        if available_memory_mb < 512:
            optimal_config['performance'] = {
                'max_memory_usage': min(256, available_memory_mb // 2),
                'batch_size': 100,
                'cache_size': 50,
                'async_processing': False
            }
        elif available_memory_mb < 2048:
            optimal_config['performance'] = {
                'max_memory_usage': available_memory_mb // 2,
                'batch_size': 500,
                'cache_size': 100,
                'async_processing': True
            }
        else:
            optimal_config['performance'] = {
                'max_memory_usage': available_memory_mb // 2,
                'batch_size': 1000,
                'cache_size': 200,
                'async_processing': True
            }

        # 根据数据大小调整索引配置
        if data_size_gb < 0.1:  # 小于100MB
            optimal_config['index'] = {
                'rebuild_strategy': 'full',
                'auto_rebuild_threshold': 0.8,
                'faiss_index_type': 'FlatIP'
            }
        elif data_size_gb < 1.0:  # 小于1GB
            optimal_config['index'] = {
                'rebuild_strategy': 'incremental',
                'auto_rebuild_threshold': 0.5,
                'faiss_index_type': 'IVFFlat'
            }
        else:  # 大于1GB
            optimal_config['index'] = {
                'rebuild_strategy': 'incremental',
                'auto_rebuild_threshold': 0.3,
                'faiss_index_type': 'HNSW'
            }

        # 根据数据大小调整压缩配置
        if data_size_gb > 0.5:  # 大于500MB
            optimal_config['compression'] = {
                'enabled': True,
                'level': 9,
                'algorithm': 'zlib'
            }
        else:
            optimal_config['compression'] = {
                'enabled': True,
                'level': 6,
                'algorithm': 'zlib'
            }

        return optimal_config

    def apply_optimal_settings(self, available_memory_mb: int = 1024, data_size_gb: float = 1.0):
        """应用最优配置"""
        optimal_settings = self.get_optimal_settings(available_memory_mb, data_size_gb)

        if 'performance' in optimal_settings:
            for key, value in optimal_settings['performance'].items():
                if hasattr(self.performance, key):
                    setattr(self.performance, key, value)

        if 'index' in optimal_settings:
            for key, value in optimal_settings['index'].items():
                if hasattr(self.index, key):
                    setattr(self.index, key, value)

        if 'compression' in optimal_settings:
            for key, value in optimal_settings['compression'].items():
                if hasattr(self.compression, key):
                    setattr(self.compression, key, value)

        self.save_config()
        print(f"已应用最优配置 (内存: {available_memory_mb}MB, 数据大小: {data_size_gb}GB)")

    def get_config_summary(self) -> str:
        """获取配置摘要"""
        summary = f"""
# MindDisk 存储策略配置摘要

## 压缩设置
- 启用压缩: {self.compression.enabled}
- 压缩级别: {self.compression.level}
- 压缩算法: {self.compression.algorithm}

## 备份设置
- 启用备份: {self.backup.enabled}
- 备份频率: {self.backup.frequency}
- 保留天数: {self.backup.retention_days}
- 自动清理: {self.backup.auto_cleanup}

## 归档设置
- 启用归档: {self.archive.enabled}
- 归档阈值: {self.archive.threshold_days} 天

## 索引设置
- 重建策略: {self.index.rebuild_strategy}
- 自动重建阈值: {self.index.auto_rebuild_threshold*100}%
- FAISS索引类型: {self.index.faiss_index_type}

## 性能设置
- 最大内存使用: {self.performance.max_memory_usage} MB
- 查询超时: {self.performance.query_timeout} 秒
- 批量大小: {self.performance.batch_size}
- 异步处理: {self.performance.async_processing}

最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        return summary.strip()