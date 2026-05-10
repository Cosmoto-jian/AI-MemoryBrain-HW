#!/usr/bin/env python3
"""
MemoryBrain Web Application
基于Flask的现代化Web前端
"""

import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from pathlib import Path
import sys

# 添加当前目录到Python路径
current_dir = Path(__file__).parent.parent
sys.path.insert(0, str(current_dir))

# 延迟导入以避免循环依赖
def get_memory_brain():
    try:
        from core import MemoryBrain
        return MemoryBrain()
    except Exception as e:
        print(f"MemoryBrain 初始化失败: {e}")
        return None

def get_file_parser():
    try:
        from processing.file_parser import FileParser
        return FileParser()
    except Exception as e:
        print(f"FileParser 初始化失败: {e}")
        return None

# 创建Flask应用
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__,
    template_folder=os.path.join(current_dir, 'templates'),
    static_folder=os.path.join(current_dir, 'static')
)

# 启用CORS
CORS(app)

# 延迟初始化
_memory_brain = None
_file_parser = None

def get_memory_brain_instance():
    global _memory_brain
    if _memory_brain is None:
        _memory_brain = get_memory_brain()
    return _memory_brain

def get_file_parser_instance():
    global _file_parser
    if _file_parser is None:
        _file_parser = get_file_parser()
    return _file_parser

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/api/memories', methods=['GET'])
def get_memories():
    """获取记忆列表"""
    try:
        memory_brain = get_memory_brain_instance()

        # 获取查询参数
        limit = request.args.get('limit', 50, type=int)
        search_query = request.args.get('search', '')

        if search_query:
            results = memory_brain.search_memories(search_query, top_k=limit)
            memories = [
                {
                    'id': result.id,
                    'content': result.content[:200] + '...' if len(result.content) > 200 else result.content,
                    'relevance_score': result.relevance_score,
                    'metadata': result.metadata
                }
                for result in results
            ]
        else:
            # 获取最近的记忆
            memories = []
            for memory_id, memory in list(memory_brain.discrete_memories.items())[-limit:]:
                memories.append({
                    'id': memory_id,
                    'content': memory.content[:200] + '...' if len(memory.content) > 200 else memory.content,
                    'metadata': memory.metadata,
                    'event_time': memory.event_time.isoformat() if memory.event_time else None
                })

        return jsonify({
            'success': True,
            'memories': memories,
            'total': len(memories)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/memories', methods=['POST'])
def create_memory():
    """创建新记忆"""
    try:
        memory_brain = get_memory_brain_instance()

        data = request.get_json()
        content = data.get('content', '')
        metadata = data.get('metadata', {})

        if not content:
            return jsonify({
                'success': False,
                'error': '内容不能为空'
            }), 400

        # 添加默认元数据
        if 'timestamp' not in metadata:
            from datetime import datetime
            metadata['timestamp'] = datetime.now().isoformat()

        memory_id = memory_brain.ingest_conversation(content, metadata)

        return jsonify({
            'success': True,
            'memory_id': memory_id,
            'message': '记忆保存成功'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """文件上传处理"""
    try:
        file_parser = get_file_parser_instance()

        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': '没有选择文件'
            }), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '文件名为空'
            }), 400

        # 保存上传的文件
        filename = file.filename
        content = file.read()

        # 解析文件内容
        parsed_content = file_parser.parse_content(content, filename)

        return jsonify({
            'success': True,
            'content': parsed_content,
            'filename': filename,
            'message': f'文件解析成功: {filename}'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取系统统计信息"""
    try:
        memory_brain = get_memory_brain_instance()
        stats = memory_brain.get_statistics()
        return jsonify({
            'success': True,
            'stats': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/tags', methods=['GET'])
def get_tags():
    """获取所有标签"""
    try:
        memory_brain = get_memory_brain_instance()
        tags = set()
        for memory in memory_brain.discrete_memories.values():
            if 'tags' in memory.metadata:
                if isinstance(memory.metadata['tags'], list):
                    tags.update(memory.metadata['tags'])
                elif isinstance(memory.metadata['tags'], str):
                    tags.add(memory.metadata['tags'])

        return jsonify({
            'success': True,
            'tags': list(tags)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("🧠 MemoryBrain Web 应用启动中...")
    print("访问 http://localhost:8080 使用Web界面")
    app.run(debug=True, host='0.0.0.0', port=8080)