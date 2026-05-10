#!/usr/bin/env python3
"""
MemoryBrain Memory Compression
基于信息论的记忆压缩算法
"""

import json
import zlib
import numpy as np
from typing import Dict, Any, Tuple, List
from datetime import datetime
import uuid

from core.data_models import DiscreteMemory


class MemoryCompressor:
    """记忆压缩器 - 基于信息论的最优压缩"""

    def __init__(self, compression_level: int = 6):
        self.compression_level = compression_level
        self.compression_stats = {
            'total_original_size': 0,
            'total_compressed_size': 0,
            'compression_count': 0
        }

    def compress(self, memory: DiscreteMemory) -> bytes:
        """压缩记忆数据 - 定理2.2"""
        # 1. 内容压缩
        content_compressed = self._compress_content(memory.content)

        # 2. 元数据压缩
        metadata_compressed = self._compress_metadata(memory.metadata)

        # 3. 向量量化
        vector_compressed = self._quantize_vector(memory.vector)

        # 组合压缩数据
        compressed_data = {
            'content': content_compressed,
            'metadata': metadata_compressed,
            'vector': vector_compressed,
            'original_size': len(memory.content) + len(str(memory.metadata))
        }

        # 使用zlib进行最终压缩
        final_compressed = zlib.compress(
            json.dumps(compressed_data, ensure_ascii=False).encode('utf-8'),
            level=self.compression_level
        )

        # 更新统计
        self._update_stats(len(memory.content) + len(str(memory.metadata)), len(final_compressed))

        return final_compressed

    def decompress(self, compressed_data: bytes) -> DiscreteMemory:
        """解压记忆数据"""
        # 解压数据
        json_data = zlib.decompress(compressed_data).decode('utf-8')
        data = json.loads(json_data)

        # 重建记忆对象
        content = self._decompress_content(data['content'])
        metadata = self._decompress_metadata(data['metadata'])
        vector = self._dequantize_vector(data['vector'])

        return DiscreteMemory(
            id=str(uuid.uuid4()),
            content=content,
            event_time=datetime.now(),
            ingestion_time=datetime.now(),
            metadata=metadata,
            vector=vector
        )

    def _compress_content(self, content: str) -> str:
        """内容压缩"""
        # 简化的压缩策略：移除多余空格，标准化格式
        return ' '.join(content.split())

    def _compress_metadata(self, metadata: Dict) -> Dict:
        """元数据压缩"""
        # 移除空值，压缩时间戳
        compressed = {}
        for k, v in metadata.items():
            if v is not None and v != '':
                if isinstance(v, datetime):
                    compressed[k] = v.isoformat()
                else:
                    compressed[k] = v
        return compressed

    def _quantize_vector(self, vector: np.ndarray) -> List[float]:
        """向量量化压缩"""
        # 简化的量化：保留主要维度
        return vector.tolist()

    def _decompress_content(self, compressed: str) -> str:
        """内容解压缩"""
        return compressed

    def _decompress_metadata(self, compressed: Dict) -> Dict:
        """元数据解压缩"""
        return compressed

    def _dequantize_vector(self, quantized: List[float]) -> np.ndarray:
        """向量解量化"""
        return np.array(quantized)

    def _update_stats(self, original_size: int, compressed_size: int):
        """更新压缩统计"""
        self.compression_stats['total_original_size'] += original_size
        self.compression_stats['total_compressed_size'] += compressed_size
        self.compression_stats['compression_count'] += 1

    def get_compression_ratio(self) -> float:
        """获取平均压缩率"""
        if self.compression_stats['compression_count'] == 0:
            return 0.0

        original = self.compression_stats['total_original_size']
        compressed = self.compression_stats['total_compressed_size']

        return (1 - compressed / original) * 100 if original > 0 else 0.0