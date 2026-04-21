#!/usr/bin/env python3
"""
MemoryBrain GUI Interface
图形用户界面
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from pathlib import Path
from datetime import datetime

from core import MemoryBrain


class IngestionInterface:
    """极简记忆摄入界面（增强版）"""

    def __init__(self, storage_path: str = "./memorybrain_data"):
        self.brain = MemoryBrain(storage_path)
        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        self.root = tk.Tk()
        self.root.title("MemoryBrain - 一键记忆摄入")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # 设置主题
        self.root.configure(bg='#f5f5f7')

        # 主标题
        title_frame = tk.Frame(self.root, bg='#f5f5f7')
        title_frame.pack(pady=20, fill='x', padx=40)

        title_label = tk.Label(
            title_frame,
            text="🧠 MemoryBrain",
            font=('Helvetica', 28, 'bold'),
            bg='#f5f5f7',
            fg='#1d1d1f'
        )
        title_label.pack()

        subtitle_label = tk.Label(
            title_frame,
            text="移动外置记忆大脑 - 智能知识管理",
            font=('Helvetica', 14),
            bg='#f5f5f7',
            fg='#86868b'
        )
        subtitle_label.pack(pady=5)

        # 主容器
        main_frame = tk.Frame(self.root, bg='#f5f5f7')
        main_frame.pack(pady=10, padx=40, fill='both', expand=True)

        # 输入区域
        input_frame = tk.LabelFrame(main_frame, text="📝 对话内容",
                                   font=('Helvetica', 12, 'bold'),
                                   bg='#f5f5f7', fg='#1d1d1f',
                                   relief='flat', borderwidth=0)
        input_frame.pack(fill='both', expand=True, pady=(0, 15))

        # 输入文本框
        self.text_input = scrolledtext.ScrolledText(
            input_frame,
            height=15,
            font=('Monaco', 12),
            bg='white',
            fg='#1d1d1f',
            relief='flat',
            borderwidth=1,
            highlightthickness=1,
            highlightbackground='#d1d1d6',
            highlightcolor='#007aff'
        )
        self.text_input.pack(fill='both', expand=True, padx=5, pady=5)

        # 提示文本
        self.text_input.insert('1.0', "在这里粘贴您与大模型的对话内容...\n\n例如：\nUser: 什么是人工智能？\nAssistant: 人工智能是模拟人类智能行为的技术...\n")
        self.text_input.bind('<FocusIn>', self.clear_placeholder)

        # 元数据区域
        metadata_frame = tk.LabelFrame(main_frame, text="⚙️ 元数据",
                                      font=('Helvetica', 12, 'bold'),
                                      bg='#f5f5f7', fg='#1d1d1f',
                                      relief='flat', borderwidth=0)
        metadata_frame.pack(fill='x', pady=(0, 15))

        # 第一行：模型和重要性
        row1_frame = tk.Frame(metadata_frame, bg='#f5f5f7')
        row1_frame.pack(fill='x', padx=5, pady=5)

        # 模型选择
        model_label = tk.Label(
            row1_frame,
            text="模型:",
            font=('Helvetica', 11),
            bg='#f5f5f7'
        )
        model_label.pack(side='left')

        self.model_var = tk.StringVar(value='gpt-4')
        model_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.model_var,
            values=['gpt-4', 'gpt-3.5-turbo', 'claude-3', 'gemini', '其他'],
            width=15,
            state='readonly'
        )
        model_combo.pack(side='left', padx=10)

        # 重要性选择
        importance_label = tk.Label(
            row1_frame,
            text="重要性:",
            font=('Helvetica', 11),
            bg='#f5f5f7'
        )
        importance_label.pack(side='left', padx=(20, 0))

        self.importance_var = tk.StringVar(value='中')
        importance_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.importance_var,
            values=['高', '中', '低'],
            width=8,
            state='readonly'
        )
        importance_combo.pack(side='left', padx=10)

        # 第二行：标签和位置
        row2_frame = tk.Frame(metadata_frame, bg='#f5f5f7')
        row2_frame.pack(fill='x', padx=5, pady=5)

        # 标签输入
        tag_label = tk.Label(
            row2_frame,
            text="标签:",
            font=('Helvetica', 11),
            bg='#f5f5f7'
        )
        tag_label.pack(side='left')

        self.tag_var = tk.StringVar()
        tag_entry = ttk.Entry(
            row2_frame,
            textvariable=self.tag_var,
            width=20
        )
        tag_entry.pack(side='left', padx=10)
        tag_entry.insert(0, "工作,学习")

        # 位置输入
        location_label = tk.Label(
            row2_frame,
            text="位置:",
            font=('Helvetica', 11),
            bg='#f5f5f7'
        )
        location_label.pack(side='left', padx=(20, 0))

        self.location_var = tk.StringVar()
        location_entry = ttk.Entry(
            row2_frame,
            textvariable=self.location_var,
            width=15
        )
        location_entry.pack(side='left', padx=10)
        location_entry.insert(0, "在线对话")

        # 按钮区域
        button_frame = tk.Frame(main_frame, bg='#f5f5f7')
        button_frame.pack(fill='x', pady=(0, 15))

        # 转换按钮
        self.convert_btn = tk.Button(
            button_frame,
            text="🔄 转换为标准格式",
            font=('Helvetica', 11),
            bg='#007aff',
            fg='white',
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.convert_format
        )
        self.convert_btn.pack(side='left', padx=(0, 10))

        # 保存按钮
        self.save_btn = tk.Button(
            button_frame,
            text="💾 保存记忆",
            font=('Helvetica', 11, 'bold'),
            bg='#34c759',
            fg='white',
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.save_memory
        )
        self.save_btn.pack(side='left')

        # 快速操作按钮
        quick_frame = tk.Frame(button_frame, bg='#f5f5f7')
        quick_frame.pack(side='right')

        tk.Button(
            quick_frame,
            text="📊 统计",
            font=('Helvetica', 10),
            bg='#8e8e93',
            fg='white',
            relief='flat',
            padx=10,
            pady=6,
            cursor='hand2',
            command=self.show_stats
        ).pack(side='left', padx=(0, 5))

        tk.Button(
            quick_frame,
            text="🔍 搜索",
            font=('Helvetica', 10),
            bg='#8e8e93',
            fg='white',
            relief='flat',
            padx=10,
            pady=6,
            cursor='hand2',
            command=self.show_search
        ).pack(side='left')

        # 状态栏
        status_frame = tk.Frame(self.root, bg='#f5f5f7')
        status_frame.pack(side='bottom', fill='x', padx=40, pady=10)

        self.status_var = tk.StringVar(value="就绪 - 粘贴对话内容开始")
        status_bar = tk.Label(
            status_frame,
            textvariable=self.status_var,
            font=('Helvetica', 10),
            bg='#f5f5f7',
            fg='#86868b',
            anchor='w'
        )
        status_bar.pack(side='left')

        # 统计信息
        self.stats_var = tk.StringVar()
        stats_label = tk.Label(
            status_frame,
            textvariable=self.stats_var,
            font=('Helvetica', 10),
            bg='#f5f5f7',
            fg='#86868b',
            anchor='e'
        )
        stats_label.pack(side='right')

        self.update_statistics()

    def clear_placeholder(self, event):
        """清除占位符文本"""
        if self.text_input.get('1.0', 'end-1c').startswith("在这里粘贴"):
            self.text_input.delete('1.0', 'end')

    def convert_format(self):
        """转换为标准格式（增强版）"""
        content = self.text_input.get('1.0', 'end-1c').strip()
        if not content or content.startswith("在这里粘贴"):
            messagebox.showwarning("提示", "请先粘贴对话内容")
            return

        try:
            # 智能格式转换
            lines = content.split('\n')
            formatted_lines = []

            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # 识别多种对话格式
                if line.lower().startswith(('user:', '用户:', '👤', 'human:', 'human：')):
                    formatted_lines.append(f"👤 **用户**: {line.split(':', 1)[1].strip()}")
                elif line.lower().startswith(('assistant:', '助手:', 'ai:', 'ai：', '🤖', 'bot:', 'bot：')):
                    formatted_lines.append(f"🤖 **助手**: {line.split(':', 1)[1].strip()}")
                elif line.startswith('> '):  # 引用格式
                    formatted_lines.append(f"💬 *"{line[2:]}\"*")
                else:
                    formatted_lines.append(line)

            # 更新文本框
            self.text_input.delete('1.0', 'end')
            self.text_input.insert('1.0', '\n'.join(formatted_lines))

            self.status_var.set("✅ 已转换为标准 Markdown 格式")

        except Exception as e:
            messagebox.showerror("错误", f"格式转换失败: {e}")

    def save_memory(self):
        """保存记忆（增强版）"""
        content = self.text_input.get('1.0', 'end-1c').strip()
        if not content or content.startswith("在这里粘贴"):
            messagebox.showwarning("提示", "请先粘贴对话内容")
            return

        try:
            # 准备元数据
            tags = [tag.strip() for tag in self.tag_var.get().split(',') if tag.strip()]

            metadata = {
                'source': 'gui_interface',
                'platform': self.model_var.get(),
                'importance': self.importance_var.get(),
                'tags': tags,
                'location': self.location_var.get(),
                'timestamp': datetime.now().isoformat()
            }

            # 摄入记忆
            memory_id = self.brain.ingest_conversation(content, metadata)

            # 显示成功消息
            messagebox.showinfo(
                "成功",
                f"记忆已成功保存！\n\n记忆ID: {memory_id}\n模型: {metadata['platform']}\n重要性: {metadata['importance']}\n标签: {', '.join(tags)}"
            )

            # 清空输入框
            self.text_input.delete('1.0', 'end')
            self.text_input.insert('1.0', "在这里粘贴您与大模型的对话内容...\n\n例如：\nUser: 什么是人工智能？\nAssistant: 人工智能是模拟人类智能行为的技术...\n")

            # 更新统计
            self.update_statistics()
            self.status_var.set(f"✅ 记忆已保存 (ID: {memory_id[:8]}...)")

        except Exception as e:
            messagebox.showerror("错误", f"保存记忆失败: {e}")

    def show_stats(self):
        """显示统计信息"""
        try:
            stats = self.brain.get_statistics()
            stats_text = (
                f"📊 统计信息:\n\n"
                f"离散记忆: {stats['discrete_memories']} 条\n"
                f"知识聚类: {stats['knowledge_clusters']} 个\n"
                f"情境记忆: {stats['contextual_memories']} 个\n"
                f"存储大小: {stats['total_storage_size']:,} 字节\n"
                f"最后更新: {stats['last_updated']}"
            )
            messagebox.showinfo("系统统计", stats_text)
        except Exception as e:
            messagebox.showerror("错误", f"获取统计信息失败: {e}")

    def show_search(self):
        """显示搜索对话框"""
        search_dialog = tk.Toplevel(self.root)
        search_dialog.title("🔍 搜索记忆")
        search_dialog.geometry("600x400")
        search_dialog.transient(self.root)
        search_dialog.grab_set()

        # 搜索框
        search_frame = tk.Frame(search_dialog)
        search_frame.pack(pady=20, padx=20, fill='x')

        tk.Label(search_frame, text="搜索关键词:", font=('Helvetica', 12)).pack(side='left')

        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=search_var, width=40)
        search_entry.pack(side='left', padx=10, fill='x', expand=True)

        def perform_search():
            query = search_var.get().strip()
            if not query:
                return

            try:
                results = self.brain.search_memories(query, 10)

                # 清空结果区域
                for widget in result_frame.winfo_children():
                    widget.destroy()

                if not results:
                    tk.Label(result_frame, text="未找到相关记忆",
                            font=('Helvetica', 12), fg='gray').pack(pady=20)
                    return

                # 显示结果
                for i, result in enumerate(results, 1):
                    result_text = f"{i}. [{result.relevance_score:.3f}] {result.content[:100]}..."
                    tk.Label(result_frame, text=result_text,
                            font=('Helvetica', 11), wraplength=550,
                            justify='left').pack(anchor='w', pady=5, padx=10)

            except Exception as e:
                messagebox.showerror("错误", f"搜索失败: {e}")

        ttk.Button(search_frame, text="搜索", command=perform_search).pack(side='left')

        # 结果区域
        result_frame = tk.Frame(search_dialog)
        result_frame.pack(pady=10, padx=20, fill='both', expand=True)

        # 初始提示
        tk.Label(result_frame, text="输入关键词开始搜索...",
                font=('Helvetica', 12), fg='gray').pack(pady=50)

        # 绑定回车键
        search_entry.bind('<Return>', lambda e: perform_search())

    def update_statistics(self):
        """更新统计信息"""
        try:
            stats = self.brain.get_statistics()
            stats_text = f"📊 {stats['discrete_memories']} 条记忆 | {stats['knowledge_clusters']} 个聚类 | {stats['contextual_memories']} 个情境"
            self.stats_var.set(stats_text)
        except Exception as e:
            print(f"更新统计失败: {e}")

    def run(self):
        """运行界面"""
        # 设置窗口居中
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

        # 启动主循环
        self.root.mainloop()


def main():
    """主函数"""
    try:
        app = IngestionInterface()
        app.run()
    except Exception as e:
        print(f"启动失败: {e}")
        # 回退到命令行模式
        from interfaces.cli import main as cli_main
        cli_main()


if __name__ == "__main__":
    main()