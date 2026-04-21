#!/usr/bin/env python3
"""
MemoryBrain Utilities
通用工具函数
"""

import json
import time
import asyncio
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from pathlib import Path
import threading
from functools import wraps


class AsyncProcessor:
    """异步处理器"""

    def __init__(self):
        self.loop = None
        self.thread = None

    def start_background_loop(self):
        """启动后台事件循环"""
        def run_loop():
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            self.loop.run_forever()

        self.thread = threading.Thread(target=run_loop, daemon=True)
        self.thread.start()

    async def process_async(self, func: Callable, *args, **kwargs):
        """异步处理函数"""
        if self.loop is None:
            self.start_background_loop()

        # 在线程池中执行同步函数
        return await asyncio.get_event_loop().run_in_executor(
            None, func, *args, **kwargs
        )

    def schedule_task(self, coro):
        """调度异步任务"""
        if self.loop is None:
            self.start_background_loop()

        asyncio.run_coroutine_threadsafe(coro, self.loop)


class PerformanceMonitor:
    """性能监控器"""

    def __init__(self):
        self.metrics = {}

    def time_function(self, func_name: str):
        """函数执行时间装饰器"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                result = func(*args, **kwargs)
                end_time = time.time()

                execution_time = end_time - start_time
                if func_name not in self.metrics:
                    self.metrics[func_name] = []
                self.metrics[func_name].append(execution_time)

                return result
            return wrapper
        return decorator

    def get_average_time(self, func_name: str) -> float:
        """获取函数平均执行时间"""
        if func_name not in self.metrics or not self.metrics[func_name]:
            return 0.0
        return sum(self.metrics[func_name]) / len(self.metrics[func_name])

    def get_statistics(self) -> Dict[str, Any]:
        """获取性能统计"""
        stats = {}
        for func_name, times in self.metrics.items():
            if times:
                stats[func_name] = {
                    'average': sum(times) / len(times),
                    'min': min(times),
                    'max': max(times),
                    'count': len(times)
                }
        return stats


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载配置文件失败: {e}")

        # 默认配置
        return {
            'storage': {
                'path': './memorybrain_data',
                'compression_level': 6,
                'cleanup_threshold_days': 30
            },
            'processing': {
                'embedding_model': 'all-MiniLM-L6-v2',
                'nlp_model': 'en_core_web_sm',
                'clustering_eps': 0.3,
                'min_cluster_size': 2
            },
            'interface': {
                'default_format': 'markdown',
                'max_search_results': 10,
                'auto_save_interval': 300  # 5分钟
            }
        }

    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置文件失败: {e}")

    def get(self, key: str, default=None):
        """获取配置值"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value):
        """设置配置值"""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value


class DataValidator:
    """数据验证器"""

    @staticmethod
    def validate_memory_content(content: str) -> bool:
        """验证记忆内容"""
        if not content or not content.strip():
            return False
        if len(content.strip()) < 5:  # 最少5个字符
            return False
        return True

    @staticmethod
    def validate_metadata(metadata: Dict[str, Any]) -> bool:
        """验证元数据"""
        if not isinstance(metadata, dict):
            return False
        # 检查是否有不允许的键
        forbidden_keys = ['id', 'content', 'vector']
        for key in forbidden_keys:
            if key in metadata:
                return False
        return True

    @staticmethod
    def sanitize_text(text: str) -> str:
        """清理和标准化文本"""
        if not text:
            return ""

        # 移除多余空白字符
        text = ' '.join(text.split())

        # 限制长度
        max_length = 10000
        if len(text) > max_length:
            text = text[:max_length] + "..."

        return text

    @staticmethod
    def validate_vector(vector) -> bool:
        """验证向量数据"""
        if not hasattr(vector, '__len__'):
            return False
        if len(vector) == 0:
            return False
        # 检查是否所有元素都是数字
        try:
            return all(isinstance(x, (int, float)) for x in vector)
        except:
            return False


class BackupManager:
    """备份管理器"""

    def __init__(self, storage_path: str):
        self.storage_path = Path(storage_path)
        self.backup_dir = self.storage_path / "backups"
        self.backup_dir.mkdir(exist_ok=True)

    def create_backup(self, backup_name: Optional[str] = None) -> str:
        """创建备份"""
        if backup_name is None:
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        backup_path = self.backup_dir / backup_name
        backup_path.mkdir(exist_ok=True)

        try:
            # 备份数据库
            db_path = self.storage_path / "memorybrain.db"
            if db_path.exists():
                import shutil
                shutil.copy2(db_path, backup_path / "memorybrain.db")

            # 备份配置文件
            config_files = list(self.storage_path.glob("*.json"))
            for config_file in config_files:
                shutil.copy2(config_file, backup_path / config_file.name)

            print(f"✅ 备份已创建: {backup_path}")
            return str(backup_path)

        except Exception as e:
            print(f"❌ 创建备份失败: {e}")
            return ""

    def restore_backup(self, backup_name: str) -> bool:
        """恢复备份"""
        backup_path = self.backup_dir / backup_name
        if not backup_path.exists():
            print(f"❌ 备份不存在: {backup_name}")
            return False

        try:
            # 恢复数据库
            backup_db = backup_path / "memorybrain.db"
            if backup_db.exists():
                import shutil
                shutil.copy2(backup_db, self.storage_path / "memorybrain.db")

            # 恢复配置文件
            for config_file in backup_path.glob("*.json"):
                shutil.copy2(config_file, self.storage_path / config_file.name)

            print(f"✅ 备份已恢复: {backup_name}")
            return True

        except Exception as e:
            print(f"❌ 恢复备份失败: {e}")
            return False

    def list_backups(self) -> List[str]:
        """列出所有备份"""
        if not self.backup_dir.exists():
            return []

        backups = []
        for item in self.backup_dir.iterdir():
            if item.is_dir() and item.name.startswith("backup_"):
                backups.append(item.name)

        return sorted(backups, reverse=True)

    def cleanup_old_backups(self, keep_days: int = 30):
        """清理旧备份"""
        cutoff_date = datetime.now() - timedelta(days=keep_days)

        for backup_dir in self.backup_dir.iterdir():
            if backup_dir.is_dir() and backup_dir.name.startswith("backup_"):
                try:
                    backup_time = datetime.strptime(backup_dir.name, "backup_%Y%m%d_%H%M%S")
                    if backup_time < cutoff_date:
                        import shutil
                        shutil.rmtree(backup_dir)
                        print(f"🗑️ 删除旧备份: {backup_dir.name}")
                except ValueError:
                    continue


class Logger:
    """日志记录器"""

    def __init__(self, log_file: str = "memorybrain.log"):
        self.log_file = Path(log_file)

    def log(self, level: str, message: str, extra_data: Optional[Dict] = None):
        """记录日志"""
        timestamp = datetime.now().isoformat()
        log_entry = f"[{timestamp}] {level}: {message}"

        if extra_data:
            log_entry += f" | Data: {json.dumps(extra_data, ensure_ascii=False)}"

        log_entry += "\n"

        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"写入日志失败: {e}")

    def info(self, message: str, extra_data: Optional[Dict] = None):
        """记录信息日志"""
        self.log("INFO", message, extra_data)

    def warning(self, message: str, extra_data: Optional[Dict] = None):
        """记录警告日志"""
        self.log("WARNING", message, extra_data)

    def error(self, message: str, extra_data: Optional[Dict] = None):
        """记录错误日志"""
        self.log("ERROR", message, extra_data)

    def debug(self, message: str, extra_data: Optional[Dict] = None):
        """记录调试日志"""
        self.log("DEBUG", message, extra_data)