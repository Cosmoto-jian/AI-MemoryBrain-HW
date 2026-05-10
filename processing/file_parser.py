#!/usr/bin/env python3
"""
文件解析器模块
支持PDF、Markdown等多种文件格式的解析
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import mimetypes

# 延迟导入，避免循环依赖问题
def import_pypdf2():
    try:
        import PyPDF2
        return PyPDF2
    except ImportError:
        return None

class FileParser:
    """文件解析器 - 支持多种格式的文件内容提取"""

    def __init__(self):
        self.supported_formats = {
            'application/pdf': self._parse_pdf,
            'text/markdown': self._parse_markdown,
            'text/plain': self._parse_text,
            'text/x-markdown': self._parse_markdown,
        }

    def parse_content(self, file_content: bytes, filename: str) -> str:
        """解析文件内容，返回纯文本格式"""
        try:
            # 检测文件类型
            mime_type, _ = mimetypes.guess_type(filename)

            # 如果没有检测到MIME类型，根据扩展名判断
            if not mime_type:
                mime_type = self._guess_mime_type(filename)

            # 选择解析器
            parser = self.supported_formats.get(mime_type, self._parse_text)

            # 解析内容
            content = parser(file_content, filename)

            return content

        except Exception as e:
            raise Exception(f"文件解析失败: {str(e)}")

    def _guess_mime_type(self, filename: str) -> str:
        """根据文件名猜测MIME类型"""
        extension = Path(filename).suffix.lower()

        mime_map = {
            '.pdf': 'application/pdf',
            '.md': 'text/markdown',
            '.markdown': 'text/markdown',
            '.txt': 'text/plain',
            '.text': 'text/plain',
        }

        return mime_map.get(extension, 'text/plain')

    def _parse_pdf(self, content: bytes, filename: str) -> str:
        """解析PDF文件"""
        try:
            PyPDF2 = import_pypdf2()
            if PyPDF2 is None:
                raise Exception("PDF解析需要PyPDF2库，请运行: pip install PyPDF2")

            from io import BytesIO

            # 创建PDF阅读器
            pdf_file = BytesIO(content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)

            # 提取所有页面的文本
            text_content = []
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_content.append(f"=== 第 {page_num + 1} 页 ===\n{page_text}")
                except Exception as e:
                    text_content.append(f"=== 第 {page_num + 1} 页 (提取失败) ===\n无法提取此页文本: {str(e)}")

            # 合并所有页面内容
            full_text = "\n\n".join(text_content)

            # 清理和格式化文本
            formatted_text = self._format_conversation_text(full_text)

            return formatted_text

        except ImportError:
            raise Exception("PDF解析需要PyPDF2库，请运行: pip install PyPDF2")
        except Exception as e:
            raise Exception(f"PDF解析失败: {str(e)}")

    def _parse_markdown(self, content: bytes, filename: str) -> str:
        """解析Markdown文件"""
        try:
            # 将字节内容转换为字符串
            text_content = content.decode('utf-8', errors='ignore')

            # 清理和格式化Markdown内容
            formatted_text = self._format_markdown_content(text_content)

            return formatted_text

        except Exception as e:
            raise Exception(f"Markdown解析失败: {str(e)}")

    def _parse_text(self, content: bytes, filename: str) -> str:
        """解析纯文本文件"""
        try:
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']

            for encoding in encodings:
                try:
                    text_content = content.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                # 如果所有编码都失败，使用错误忽略模式
                text_content = content.decode('utf-8', errors='ignore')

            # 格式化文本
            formatted_text = self._format_conversation_text(text_content)

            return formatted_text

        except Exception as e:
            raise Exception(f"文本解析失败: {str(e)}")

    def _format_conversation_text(self, text: str) -> str:
        """格式化对话文本"""
        lines = text.split('\n')
        formatted_lines = []

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检测对话格式并标准化
            if self._is_conversation_line(line):
                formatted_line = self._normalize_conversation_line(line)
                formatted_lines.append(formatted_line)
            else:
                # 普通文本行，检查是否可能是对话的一部分
                if self._looks_like_conversation_content(line):
                    formatted_lines.append(line)
                else:
                    # 非对话内容，作为上下文信息处理
                    formatted_lines.append(f"# {line}")

        return "\n".join(formatted_lines)

    def _is_conversation_line(self, line: str) -> bool:
        """检测是否为对话行"""
        conversation_patterns = [
            'user:', '用户:', 'User:', 'USER:',
            'assistant:', '助手:', 'Assistant:', 'ASSISTANT:',
            'ai:', 'AI:', '🤖', '机器人:',
            'human:', 'Human:', 'HUMAN:'
        ]

        line_lower = line.lower().strip()
        return any(pattern.lower() in line_lower for pattern in conversation_patterns)

    def _normalize_conversation_line(self, line: str) -> str:
        """标准化对话行格式"""
        line_lower = line.lower().strip()

        # 用户发言
        if any(pattern in line_lower for pattern in ['user:', '用户:', 'human:']):
            return line.replace(':', ':', 1)  # 确保只有一个冒号

        # AI/助手发言
        elif any(pattern in line_lower for pattern in ['assistant:', '助手:', 'ai:', '🤖', '机器人:']):
            return line.replace(':', ':', 1)  # 确保只有一个冒号

        return line

    def _looks_like_conversation_content(self, line: str) -> bool:
        """判断是否看起来像对话内容"""
        # 检查是否包含对话特征
        conversation_indicators = [
            '说', '问', '回答', '解释', '告诉', '请问',
            'think', 'think', 'ask', 'answer', 'explain'
        ]

        line_lower = line.lower()
        return any(indicator in line_lower for indicator in conversation_indicators)

    def _format_markdown_content(self, content: str) -> str:
        """格式化Markdown内容"""
        lines = content.split('\n')
        formatted_lines = []

        in_code_block = False
        code_block_content = []

        for line in lines:
            stripped_line = line.strip()

            # 处理代码块
            if stripped_line.startswith('```'):
                if in_code_block:
                    # 结束代码块
                    if code_block_content:
                        formatted_lines.append("\n".join(code_block_content))
                    formatted_lines.append("```")
                    code_block_content = []
                    in_code_block = False
                else:
                    # 开始代码块
                    if code_block_content:
                        formatted_lines.append("\n".join(code_block_content))
                        code_block_content = []
                    formatted_lines.append("```")
                    in_code_block = True
                continue

            if in_code_block:
                code_block_content.append(line)
            else:
                # 处理普通文本
                if stripped_line.startswith('#'):
                    # 标题行，作为上下文信息
                    formatted_lines.append(f"# {stripped_line}")
                elif self._is_conversation_line(stripped_line):
                    # 对话行
                    formatted_lines.append(self._normalize_conversation_line(stripped_line))
                elif stripped_line and not stripped_line.startswith('*') and not stripped_line.startswith('-'):
                    # 普通段落
                    formatted_lines.append(stripped_line)

        # 处理最后的代码块
        if code_block_content:
            formatted_lines.append("\n".join(code_block_content))

        return "\n".join(formatted_lines)

    def get_supported_formats(self) -> Dict[str, str]:
        """获取支持的文件格式信息"""
        return {
            'application/pdf': 'PDF文档',
            'text/markdown': 'Markdown文件',
            'text/plain': '纯文本文件',
            'text/x-markdown': 'Markdown文件'
        }

    def get_file_info(self, filename: str) -> Dict[str, Any]:
        """获取文件信息"""
        try:
            file_path = Path(filename)
            mime_type = self._guess_mime_type(filename)

            return {
                'filename': filename,
                'extension': file_path.suffix.lower(),
                'mime_type': mime_type,
                'supported': mime_type in self.supported_formats,
                'format_name': self.get_supported_formats().get(mime_type, '未知格式')
            }

        except Exception as e:
            return {
                'filename': filename,
                'error': str(e),
                'supported': False
            }