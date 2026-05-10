#!/usr/bin/env python3
"""
MindDisk Configuration Manager
统一配置管理器
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime
import importlib.util

from MindDisk.config.storage.strategy import StorageStrategy


@dataclass
class ProcessingConfig:
    """处理配置"""
    embedding_model: str = "all-MiniLM-L6-v2"
    nlp_model: str = "en_core_web_sm"
    clustering_algorithm: str = "DBSCAN"
    min_cluster_size: int = 2
    similarity_threshold: float = 0.3
    max_entities_per_cluster: int = 20


@dataclass
class InterfaceConfig:
    """界面配置"""
    default_interface: str = "gui"  # gui, cli, api
    gui_theme: str = "default"
    cli_prompt: str = "MindDisk> "
    api_port: int = 8080
    api_host: str = "localhost"
    max_history_items: int = 100


@dataclass
class EvolutionConfig:
    """进化配置"""
    auto_evolution: bool = True
    evolution_interval_minutes: int = 5
    min_memories_for_evolution: int = 2
    confidence_threshold: float = 0.6
    max_clusters_per_evolution: int = 10


class ConfigManager:
    """统一配置管理器"""

    def __init__(self, config_dir: Union[str, Path] = None):
        self.config_dir = Path(config_dir) if config_dir else Path("MindDisk/config")
        self.config_dir.mkdir(exist_ok=True, parents=True)

        # 配置实例
        self.storage_strategy = StorageStrategy()
        self.processing = ProcessingConfig()
        self.interface = InterfaceConfig()
        self.evolution = EvolutionConfig()

        # 配置文件路径
        self.main_config_file = self.config_dir / "config.json"
        self.storage_config_file = self.config_dir / "storage" / "strategy.json"
        self.processing_config_file = self.config_dir / "processing" / "config.json"
        self.interface_config_file = self.config_dir / "interface" / "config.json"
        self.evolution_config_file = self.config_dir / "evolution" / "config.json"

        # 加载配置
        self.load_all_configs()

    def load_all_configs(self):
        """加载所有配置"""
        print("🔧 正在加载MindDisk配置...")

        # 加载主配置
        if self.main_config_file.exists():
            self.load_main_config()

        # 加载存储配置
        if self.storage_config_file.exists():
            self.storage_strategy.load_config()

        # 加载处理配置
        if self.processing_config_file.exists():
            self.load_processing_config()

        # 加载界面配置
        if self.interface_config_file.exists():
            self.load_interface_config()

        # 加载进化配置
        if self.evolution_config_file.exists():
            self.load_evolution_config()

        print("✅ 配置加载完成")

    def save_all_configs(self):
        """保存所有配置"""
        print("💾 正在保存MindDisk配置...")

        # 保存主配置
        self.save_main_config()

        # 保存存储配置
        self.storage_strategy.save_config()

        # 保存处理配置
        self.save_processing_config()

        # 保存界面配置
        self.save_interface_config()

        # 保存进化配置
        self.save_evolution_config()

        print("✅ 配置保存完成")

    def load_main_config(self):
        """加载主配置"""
        try:
            with open(self.main_config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            # 这里可以加载一些全局配置
            print(f"📋 主配置已从 {self.main_config_file} 加载")

        except Exception as e:
            print(f"❌ 加载主配置失败: {e}")

    def save_main_config(self):
        """保存主配置"""
        try:
            config_data = {
                'version': '2.0.0',
                'created_at': datetime.now().isoformat(),
                'last_updated': datetime.now().isoformat(),
                'config_files': {
                    'storage': str(self.storage_config_file),
                    'processing': str(self.processing_config_file),
                    'interface': str(self.interface_config_file),
                    'evolution': str(self.evolution_config_file)
                }
            }

            with open(self.main_config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)

            print(f"📋 主配置已保存到 {self.main_config_file}")

        except Exception as e:
            print(f"❌ 保存主配置失败: {e}")

    def load_processing_config(self):
        """加载处理配置"""
        try:
            with open(self.processing_config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            self.processing = ProcessingConfig(**config_data)
            print(f"⚙️  处理配置已从 {self.processing_config_file} 加载")

        except Exception as e:
            print(f"❌ 加载处理配置失败: {e}")

    def save_processing_config(self):
        """保存处理配置"""
        try:
            self.processing_config_file.parent.mkdir(exist_ok=True)

            with open(self.processing_config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.processing), f, ensure_ascii=False, indent=2)

            print(f"⚙️  处理配置已保存到 {self.processing_config_file}")

        except Exception as e:
            print(f"❌ 保存处理配置失败: {e}")

    def load_interface_config(self):
        """加载界面配置"""
        try:
            with open(self.interface_config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            self.interface = InterfaceConfig(**config_data)
            print(f"🎨 界面配置已从 {self.interface_config_file} 加载")

        except Exception as e:
            print(f"❌ 加载界面配置失败: {e}")

    def save_interface_config(self):
        """保存界面配置"""
        try:
            self.interface_config_file.parent.mkdir(exist_ok=True)

            with open(self.interface_config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.interface), f, ensure_ascii=False, indent=2)

            print(f"🎨 界面配置已保存到 {self.interface_config_file}")

        except Exception as e:
            print(f"❌ 保存界面配置失败: {e}")

    def load_evolution_config(self):
        """加载进化配置"""
        try:
            with open(self.evolution_config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            self.evolution = EvolutionConfig(**config_data)
            print(f"🧬 进化配置已从 {self.evolution_config_file} 加载")

        except Exception as e:
            print(f"❌ 加载进化配置失败: {e}")

    def save_evolution_config(self):
        """保存进化配置"""
        try:
            self.evolution_config_file.parent.mkdir(exist_ok=True)

            with open(self.evolution_config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.evolution), f, ensure_ascii=False, indent=2)

            print(f"🧬 进化配置已保存到 {self.evolution_config_file}")

        except Exception as e:
            print(f"❌ 保存进化配置失败: {e}")

    def update_processing_config(self, **kwargs):
        """更新处理配置"""
        for key, value in kwargs.items():
            if hasattr(self.processing, key):
                setattr(self.processing, key, value)
        self.save_processing_config()

    def update_interface_config(self, **kwargs):
        """更新界面配置"""
        for key, value in kwargs.items():
            if hasattr(self.interface, key):
                setattr(self.interface, key, value)
        self.save_interface_config()

    def update_evolution_config(self, **kwargs):
        """更新进化配置"""
        for key, value in kwargs.items():
            if hasattr(self.evolution, key):
                setattr(self.evolution, key, value)
        self.save_evolution_config()

    def get_config_summary(self) -> Dict[str, Any]:
        """获取配置摘要"""
        return {
            'storage': self.storage_strategy.get_storage_efficiency(),
            'processing': asdict(self.processing),
            'interface': asdict(self.interface),
            'evolution': asdict(self.evolution),
            'last_updated': datetime.now().isoformat()
        }

    def export_config(self, format_type: str = "json") -> str:
        """导出配置"""
        config_data = {
            'main': {
                'version': '2.0.0',
                'exported_at': datetime.now().isoformat()
            },
            'storage': asdict(self.storage_strategy.compression),
            'processing': asdict(self.processing),
            'interface': asdict(self.interface),
            'evolution': asdict(self.evolution)
        }

        if format_type == "json":
            import json
            return json.dumps(config_data, ensure_ascii=False, indent=2)
        elif format_type == "yaml":
            import yaml
            return yaml.dump(config_data, allow_unicode=True, default_flow_style=False)
        else:
            raise ValueError(f"不支持的配置格式: {format_type}")

    def import_config(self, config_data: Union[str, Dict[str, Any]], format_type: str = "json"):
        """导入配置"""
        try:
            if isinstance(config_data, str):
                if format_type == "json":
                    import json
                    data = json.loads(config_data)
                elif format_type == "yaml":
                    import yaml
                    data = yaml.safe_load(config_data)
                else:
                    raise ValueError(f"不支持的配置格式: {format_type}")
            else:
                data = config_data

            # 更新配置
            if 'storage' in data:
                for key, value in data['storage'].items():
                    if hasattr(self.storage_strategy.compression, key):
                        setattr(self.storage_strategy.compression, key, value)

            if 'processing' in data:
                for key, value in data['processing'].items():
                    if hasattr(self.processing, key):
                        setattr(self.processing, key, value)

            if 'interface' in data:
                for key, value in data['interface'].items():
                    if hasattr(self.interface, key):
                        setattr(self.interface, key, value)

            if 'evolution' in data:
                for key, value in data['evolution'].items():
                    if hasattr(self.evolution, key):
                        setattr(self.evolution, key, value)

            # 保存更新后的配置
            self.save_all_configs()
            print("✅ 配置导入成功")

        except Exception as e:
            print(f"❌ 配置导入失败: {e}")
            raise

    def reset_to_defaults(self):
        """重置为默认配置"""
        print("🔄 正在重置为默认配置...")

        # 重置存储配置
        self.storage_strategy = StorageStrategy()

        # 重置处理配置
        self.processing = ProcessingConfig()

        # 重置界面配置
        self.interface = InterfaceConfig()

        # 重置进化配置
        self.evolution = EvolutionConfig()

        # 保存默认配置
        self.save_all_configs()

        print("✅ 已重置为默认配置")

    def validate_all_configs(self) -> bool:
        """验证所有配置"""
        try:
            # 验证存储配置
            if not self.storage_strategy.validate_config():
                return False

            # 验证处理配置
            if self.processing.min_cluster_size < 1:
                raise ValueError("最小聚类大小必须大于0")

            if not 0 <= self.processing.similarity_threshold <= 1:
                raise ValueError("相似度阈值必须在0-1之间")

            # 验证界面配置
            if self.interface.default_interface not in ["gui", "cli", "api"]:
                raise ValueError("默认界面必须是gui、cli或api")

            if not 1024 <= self.interface.api_port <= 65535:
                raise ValueError("API端口必须在1024-65535之间")

            # 验证进化配置
            if self.evolution.evolution_interval_minutes < 1:
                raise ValueError("进化间隔必须大于0分钟")

            if not 0 <= self.evolution.confidence_threshold <= 1:
                raise ValueError("置信度阈值必须在0-1之间")

            print("✅ 所有配置验证通过")
            return True

        except Exception as e:
            print(f"❌ 配置验证失败: {e}")
            return False

    def create_backup(self) -> Path:
        """创建配置备份"""
        try:
            backup_dir = self.config_dir / "backups"
            backup_dir.mkdir(exist_ok=True)

            backup_file = backup_dir / f"config_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            backup_data = {
                'backup_info': {
                    'created_at': datetime.now().isoformat(),
                    'version': '2.0.0'
                },
                'configs': {
                    'storage': asdict(self.storage_strategy.compression),
                    'processing': asdict(self.processing),
                    'interface': asdict(self.interface),
                    'evolution': asdict(self.evolution)
                }
            }

            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, ensure_ascii=False, indent=2)

            print(f"💾 配置备份已创建: {backup_file}")
            return backup_file

        except Exception as e:
            print(f"❌ 创建配置备份失败: {e}")
            raise

    def restore_from_backup(self, backup_file: Union[str, Path]):
        """从备份恢复配置"""
        try:
            backup_file = Path(backup_file)
            if not backup_file.exists():
                raise FileNotFoundError(f"备份文件不存在: {backup_file}")

            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)

            configs = backup_data.get('configs', {})

            # 恢复配置
            if 'storage' in configs:
                for key, value in configs['storage'].items():
                    if hasattr(self.storage_strategy.compression, key):
                        setattr(self.storage_strategy.compression, key, value)

            if 'processing' in configs:
                self.processing = ProcessingConfig(**configs['processing'])

            if 'interface' in configs:
                self.interface = InterfaceConfig(**configs['interface'])

            if 'evolution' in configs:
                self.evolution = EvolutionConfig(**configs['evolution'])

            # 保存恢复的配置
            self.save_all_configs()

            print(f"🔄 配置已从 {backup_file} 恢复")

        except Exception as e:
            print(f"❌ 从备份恢复配置失败: {e}")
            raise

    def get_config_file_paths(self) -> Dict[str, str]:
        """获取所有配置文件路径"""
        return {
            'main_config': str(self.main_config_file),
            'storage_config': str(self.storage_config_file),
            'processing_config': str(self.processing_config_file),
            'interface_config': str(self.interface_config_file),
            'evolution_config': str(self.evolution_config_file)
        }

    def print_config_summary(self):
        """打印配置摘要"""
        print("\n" + "="*50)
        print("📋 MindDisk 配置摘要")
        print("="*50)

        # 存储配置
        print("\n💾 存储配置:")
        storage_info = self.storage_strategy.get_storage_efficiency()
        for key, value in storage_info.items():
            print(f"  {key}: {value}")

        # 处理配置
        print("\n⚙️  处理配置:")
        for key, value in asdict(self.processing).items():
            print(f"  {key}: {value}")

        # 界面配置
        print("\n🎨 界面配置:")
        for key, value in asdict(self.interface).items():
            print(f"  {key}: {value}")

        # 进化配置
        print("\n🧬 进化配置:")
        for key, value in asdict(self.evolution).items():
            print(f"  {key}: {value}")

        print("\n" + "="*50)