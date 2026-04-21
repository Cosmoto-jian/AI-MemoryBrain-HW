#!/usr/bin/env python3
"""
MemoryBrain CLI Interface
命令行接口
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

from core import MemoryBrain


class CLIInterface:
    """命令行接口"""

    def __init__(self, storage_path: str = "./memorybrain_data"):
        self.brain = MemoryBrain(storage_path)
        self.commands = {
            'ingest': self._cmd_ingest,
            'search': self._cmd_search,
            'stats': self._cmd_stats,
            'contexts': self._cmd_contexts,
            'export': self._cmd_export,
            'interactive': self._cmd_interactive,
            'help': self._cmd_help
        }

    def run(self, args=None):
        """运行CLI"""
        if args is None:
            args = sys.argv[1:]

        if not args:
            self._cmd_interactive([])
            return

        command = args[0]
        if command in self.commands:
            try:
                self.commands[command](args[1:])
            except Exception as e:
                print(f"❌ 命令执行失败: {e}")
        else:
            print(f"❌ 未知命令: {command}")
            self._cmd_help([])

    def _cmd_ingest(self, args):
        """摄入记忆命令"""
        if not args:
            print("❌ 请提供要摄入的内容")
            return

        content = " ".join(args)
        metadata = {
            'source': 'cli',
            'platform': 'command_line',
            'importance': 'medium'
        }

        memory_id = self.brain.ingest_conversation(content, metadata)
        print(f"✅ 记忆已摄入，ID: {memory_id}")

    def _cmd_search(self, args):
        """搜索记忆命令"""
        if not args:
            print("❌ 请提供搜索关键词")
            return

        query = " ".join(args)
        try:
            top_k = 10
            if args and args[-1].startswith('--top-k='):
                top_k = int(args[-1].split('=')[1])
                query = " ".join(args[:-1])

            results = self.brain.search_memories(query, top_k)
            print(f"🔍 找到 {len(results)} 个相关记忆:")

            for i, result in enumerate(results, 1):
                print(f"\n{i}. [{result.relevance_score:.3f}] {result.timestamp.strftime('%Y-%m-%d %H:%M')}")
                print(f"   {result.content}")
                if result.metadata:
                    print(f"   元数据: {result.metadata}")

        except Exception as e:
            print(f"❌ 搜索失败: {e}")

    def _cmd_stats(self, args):
        """显示统计信息"""
        try:
            stats = self.brain.get_statistics()
            print("📊 系统统计:")
            print(f"  离散记忆: {stats['discrete_memories']} 条")
            print(f"  知识聚类: {stats['knowledge_clusters']} 个")
            print(f"  情境记忆: {stats['contextual_memories']} 个")
            print(f"  存储大小: {stats['total_storage_size']:,} 字节")
            print(f"  最后更新: {stats['last_updated']}")
        except Exception as e:
            print(f"❌ 获取统计信息失败: {e}")

    def _cmd_contexts(self, args):
        """显示情境记忆"""
        try:
            limit = 5
            if args and args[0].startswith('--limit='):
                limit = int(args[0].split('=')[1])

            contexts = self.brain.get_contextual_memories(limit)
            print("📖 情境记忆:")

            for i, ctx in enumerate(contexts, 1):
                print(f"\n{i}. {ctx['what']}")
                print(f"   时间: {ctx['context_time']}")
                print(f"   地点: {ctx['where']}")
                print(f"   参与者: {', '.join(ctx['who'])}")
                print(f"   原因: {ctx['why']}")
                print(f"   相关记忆: {ctx['related_memories']} 条")

        except Exception as e:
            print(f"❌ 获取情境记忆失败: {e}")

    def _cmd_export(self, args):
        """导出记忆命令"""
        if not args:
            print("❌ 请指定导出格式 (json/markdown)")
            return

        format_type = args[0]
        if format_type not in ['json', 'markdown']:
            print("❌ 不支持的格式，使用 'json' 或 'markdown'")
            return

        try:
            export_content = self.brain.export_memories(format_type)
            output_file = f"memorybrain_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format_type}"

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(export_content)

            print(f"✅ 记忆已导出到: {output_file}")

        except Exception as e:
            print(f"❌ 导出失败: {e}")

    def _cmd_interactive(self, args):
        """交互式模式"""
        print("🧠 MemoryBrain 移动记忆大脑系统")
        print("输入 'help' 查看命令列表，'exit' 退出")

        while True:
            try:
                command_input = input("\nmemorybrain> ").strip()

                if not command_input:
                    continue

                if command_input.lower() in ['exit', 'quit']:
                    print("👋 再见！")
                    break

                parts = command_input.split()
                command = parts[0].lower()
                args = parts[1:]

                if command in self.commands:
                    try:
                        self.commands[command](args)
                    except Exception as e:
                        print(f"❌ 执行失败: {e}")
                else:
                    print("❌ 未知命令，输入 'help' 查看帮助")

            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except EOFError:
                break

    def _cmd_help(self, args):
        """显示帮助"""
        print("""
MemoryBrain 命令行工具

命令列表:
  ingest <内容>              - 摄入新的记忆
  search <关键词> [选项]     - 搜索相关记忆
    选项: --top-k=N (默认: 10)
  stats                      - 显示系统统计
  contexts [选项]            - 查看情境记忆
    选项: --limit=N (默认: 5)
  export <格式>              - 导出记忆数据
    格式: json, markdown
  interactive                - 进入交互式模式
  help                       - 显示此帮助

示例:
  memorybrain ingest "今天学习了人工智能的基本原理"
  memorybrain search "人工智能" --top-k=5
  memorybrain export json
        """)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='MemoryBrain - 移动外置记忆大脑系统')
    parser.add_argument('--storage', default='./memorybrain_data', help='存储路径')
    parser.add_argument('command', nargs='?', help='命令')
    parser.add_argument('args', nargs=argparse.REMAINDER, help='命令参数')

    # 如果直接运行此文件，使用CLI接口
    if len(sys.argv) > 1:
        args = parser.parse_args()
        cli = CLIInterface(args.storage)

        if args.command:
            cli.run([args.command] + args.args)
        else:
            cli._cmd_interactive([])
    else:
        # 如果没有参数，进入交互式模式
        cli = CLIInterface()
        cli._cmd_interactive([])


if __name__ == "__main__":
    main()