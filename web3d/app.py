#!/usr/bin/env python3
"""
MemoryBrain 3D Web 应用 - 创意艺术风格版本
具有3D立体效果、实时动态连接的记忆网络可视化
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import random
from datetime import datetime, timedelta
import math
import os
import uuid
from pathlib import Path

app = Flask(__name__,
    template_folder='templates3d',
    static_folder='static3d'
)
CORS(app)

# Configuration for file uploads
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'md', 'markdown', 'txt'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 导入MemoryBrain桥接器
try:
    from memorybrain_bridge import get_memorybrain_bridge
    memorybrain_bridge = get_memorybrain_bridge()
    print("✅ MemoryBrain桥接器初始化成功")
except ImportError as e:
    print(f"❌ MemoryBrain桥接器导入失败: {e}")
    memorybrain_bridge = None

# 生成更具艺术感的示例数据（备用数据）
def generate_artistic_memories():
    """生成具有艺术感的记忆数据（当MemoryBrain不可用时的备用数据）"""
    themes = [
        {'name': 'AI发展', 'color': '#FF6B6B', 'connections': ['机器学习', '深度学习', '神经网络']},
        {'name': '机器学习', 'color': '#4ECDC4', 'connections': ['算法优化', '数据处理', 'AI发展']},
        {'name': '深度学习', 'color': '#45B7D1', 'connections': ['神经网络', '计算机视觉', 'AI发展']},
        {'name': '神经网络', 'color': '#96CEB4', 'connections': ['深度学习', '算法优化', '机器学习']},
        {'name': '算法优化', 'color': '#FFEAA7', 'connections': ['机器学习', '性能调优', '神经网络']},
        {'name': '数据处理', 'color': '#DDA0DD', 'connections': ['机器学习', '数据分析', 'AI发展']},
        {'name': '计算机视觉', 'color': '#98D8C8', 'connections': ['深度学习', '图像处理', '神经网络']},
        {'name': '自然语言处理', 'color': '#F7DC6F', 'connections': ['AI发展', '文本分析', '深度学习']},
        {'name': '强化学习', 'color': '#BB8FCE', 'connections': ['机器学习', '决策系统', 'AI发展']},
        {'name': '数据分析', 'color': '#85C1E9', 'connections': ['数据处理', '机器学习', '可视化']},
    ]

    memories = []
    base_time = datetime.now() - timedelta(days=30)

    for i, theme in enumerate(themes):
        # 为每个主题生成多个记忆节点
        for j in range(random.randint(2, 5)):
            memory = {
                'id': f"mem_{i}_{j}",
                'title': f"{theme['name']} - 记忆{j+1}",
                'content': f"关于{theme['name']}的深入讨论和思考...",
                'theme': theme['name'],
                'color': theme['color'],
                'size': random.randint(20, 50),
                'connections': theme['connections'],
                'metadata': {
                    'platform': random.choice(['gpt-4', 'claude-3', 'gemini']),
                    'importance': random.choice(['高', '中', '低']),
                    'tags': [theme['name']] + random.sample(theme['connections'], 2),
                    'timestamp': (base_time + timedelta(days=i, hours=j)).isoformat()
                },
                'position': {
                    'x': random.uniform(-100, 100),
                    'y': random.uniform(-100, 100),
                    'z': random.uniform(-50, 50)
                },
                'created_at': (base_time + timedelta(days=i, hours=j)).isoformat()
            }
            memories.append(memory)

    return memories

# 全局记忆数据（备用）
artistic_memories = generate_artistic_memories() if memorybrain_bridge is None else []

@app.route('/')
def index():
    """主页面 - 3D记忆网络可视化"""
    return render_template('index3d.html')

@app.route('/api/memories3d', methods=['GET'])
def get_memories_3d():
    """获取3D记忆网络数据"""
    try:
        search_query = request.args.get('search', '')
        theme_filter = request.args.get('theme', '')

        # 如果有搜索查询，使用MemoryBrain的搜索功能
        if search_query and memorybrain_bridge:
            return jsonify(memorybrain_bridge.search_memories(search_query, 50))

        # 如果没有搜索查询，获取所有记忆
        if memorybrain_bridge:
            data = memorybrain_bridge.get_all_memories_for_web()
        else:
            # 备用数据
            data = {
                'success': True,
                'nodes': artistic_memories,
                'connections': [],
                'total_nodes': len(artistic_memories),
                'total_connections': 0
            }

        if not data['success']:
            return jsonify(data), 500

        # 主题过滤
        if theme_filter:
            filtered_nodes = [
                node for node in data['nodes']
                if node['theme'] == theme_filter or
                   (theme_filter == 'Document' and node.get('is_uploaded', False))
            ]

            # 过滤连接关系
            filtered_connections = [
                conn for conn in data['connections']
                if any(node['id'] == conn['source'] for node in filtered_nodes) and
                   any(node['id'] == conn['target'] for node in filtered_nodes)
            ]

            data['nodes'] = filtered_nodes
            data['connections'] = filtered_connections
            data['total_nodes'] = len(filtered_nodes)
            data['total_connections'] = len(filtered_connections)

        return jsonify(data)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/themes', methods=['GET'])
def get_themes():
    """获取所有主题"""
    try:
        if memorybrain_bridge and memorybrain_bridge.is_initialized:
            # 从真实数据获取主题
            data = memorybrain_bridge.get_all_memories_for_web()
            if data['success']:
                themes = {}
                for memory in data['nodes']:
                    theme = memory['theme']
                    if theme not in themes:
                        themes[theme] = {
                            'name': theme,
                            'color': memory['color'],
                            'count': 0,
                            'memories': []
                        }
                    themes[theme]['count'] += 1
                    themes[theme]['memories'].append(memory['id'])

                return jsonify({
                    'success': True,
                    'themes': list(themes.values())
                })

        # 备用主题数据
        themes = {}
        for memory in artistic_memories:
            theme = memory['theme']
            if theme not in themes:
                themes[theme] = {
                    'name': theme,
                    'color': memory['color'],
                    'count': 0,
                    'memories': []
                }
            themes[theme]['count'] += 1
            themes[theme]['memories'].append(memory['id'])

        return jsonify({
            'success': True,
            'themes': list(themes.values())
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/time-layers', methods=['GET'])
def get_time_layers():
    """获取时间层次数据"""
    try:
        if memorybrain_bridge and memorybrain_bridge.is_initialized:
            # 从真实数据获取时间线
            data = memorybrain_bridge.get_all_memories_for_web()
            if data['success']:
                # 按时间分组
                time_groups = {}
                for memory in data['nodes']:
                    date_key = memory['created_at'][:10]  # YYYY-MM-DD
                    if date_key not in time_groups:
                        time_groups[date_key] = []
                    time_groups[date_key].append(memory)

                # 转换为时间线数据
                timeline = []
                for date, memories in sorted(time_groups.items()):
                    timeline.append({
                        'date': date,
                        'count': len(memories),
                        'memories': memories
                    })

                return jsonify({
                    'success': True,
                    'timeline': timeline
                })

        # 备用时间线数据
        time_groups = {}
        for memory in artistic_memories:
            date_key = memory['created_at'][:10]  # YYYY-MM-DD
            if date_key not in time_groups:
                time_groups[date_key] = []
            time_groups[date_key].append(memory)

        # 转换为时间线数据
        timeline = []
        for date, memories in sorted(time_groups.items()):
            timeline.append({
                'date': date,
                'count': len(memories),
                'memories': memories
            })

        return jsonify({
            'success': True,
            'timeline': timeline
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats3d', methods=['GET'])
def get_stats_3d():
    """获取3D统计信息"""
    try:
        if memorybrain_bridge:
            stats = memorybrain_bridge.get_statistics()
            stats['last_update'] = datetime.now().isoformat()
        else:
            # 备用统计信息
            themes_count = len(set(mem['theme'] for mem in artistic_memories))
            total_connections = 0
            for mem in artistic_memories:
                for other_mem in artistic_memories:
                    if mem['id'] != other_mem['id']:
                        shared = set(mem['connections']) & set(other_mem['connections'])
                        if shared or mem['theme'] == other_mem['theme']:
                            total_connections += 1

            stats = {
                'total_memories': len(artistic_memories),
                'total_themes': themes_count,
                'total_connections': total_connections // 2,  # 避免重复计算
                'network_density': round((total_connections / 2) / (len(artistic_memories) * (len(artistic_memories) - 1) / 2), 3),
                'avg_connections_per_node': round(total_connections / len(artistic_memories), 2),
                'time_span_days': 30,
                'knowledge_clusters': 0,
                'contextual_memories': 0,
                'last_update': datetime.now().isoformat()
            }

        return jsonify({
            'success': True,
            'stats': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_file(filepath):
    """Extract text content from different file types"""
    try:
        file_ext = Path(filepath).suffix.lower()

        if file_ext in ['.txt', '.md', '.markdown']:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()

        elif file_ext == '.pdf':
            try:
                import PyPDF2
                with open(filepath, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
                    return text if text.strip() else "PDF content extracted but appears to be empty or image-based"
            except ImportError:
                return "PDF processing requires PyPDF2 library. Please install with: pip install PyPDF2"
            except Exception as e:
                return f"Error reading PDF file: {str(e)}"

        return "Unsupported file format"

    except Exception as e:
        return f"Error extracting text: {str(e)}"


def process_uploaded_document(content, filename):
    """Process uploaded document and convert to memory format"""
    try:
        # Generate metadata
        memory_id = str(uuid.uuid4())
        current_time = datetime.now()

        # Extract basic info from content
        lines = content.split('\n')
        title = lines[0][:100] if lines else filename

        # Simple keyword extraction (first few meaningful words)
        words = content.split()[:20]
        theme = ' '.join(words[:3]) if words else 'Document'

        # Create memory object
        memory = {
            'id': f"uploaded_{memory_id}",
            'title': f"Document: {filename}",
            'content': content[:500] + "..." if len(content) > 500 else content,
            'theme': theme,
            'color': '#FF6B6B',  # Red for uploaded documents
            'size': min(50, max(20, len(content) // 100)),  # Size based on content length
            'connections': ['Document', 'Uploaded', 'External'],
            'metadata': {
                'platform': 'file_upload',
                'importance': '中',
                'tags': ['document', 'uploaded', filename.split('.')[0]],
                'timestamp': current_time.isoformat(),
                'file_type': Path(filename).suffix.lower(),
                'file_size': len(content)
            },
            'position': {
                'x': random.uniform(-100, 100),
                'y': random.uniform(-100, 100),
                'z': random.uniform(-50, 50)
            },
            'created_at': current_time.isoformat(),
            'is_uploaded': True,
            'original_filename': filename
        }

        return memory

    except Exception as e:
        print(f"Error processing document: {e}")
        return None


@app.route('/api/upload', methods=['POST'])
def upload_documents():
    """Handle document uploads"""
    try:
        if 'files' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No files provided'
            }), 400

        files = request.files.getlist('files')
        uploaded_memories = []

        for file in files:
            if file.filename == '':
                continue

            if file and allowed_file(file.filename):
                # Save file
                filename = file.filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
                file.save(filepath)

                # Extract text content
                content = extract_text_from_file(filepath)

                if memorybrain_bridge and memorybrain_bridge.is_initialized:
                    # 使用MemoryBrain处理文档
                    memory = memorybrain_bridge.ingest_document(content, filename, Path(filename).suffix.lower())
                    if memory:
                        uploaded_memories.append(memory)
                else:
                    # 备用处理方式
                    memory = process_uploaded_document(content, filename)
                    if memory:
                        uploaded_memories.append(memory)
                        # Add to global memories for immediate display
                        artistic_memories.append(memory)

                # Clean up uploaded file (optional - keep for persistence)
                # os.remove(filepath)

        if uploaded_memories:
            return jsonify({
                'success': True,
                'message': f'Successfully processed {len(uploaded_memories)} document(s)',
                'memories': uploaded_memories
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No valid files processed'
            }), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Upload failed: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🧠 MemoryBrain 3D Web Application Starting...")
    print("🎨 Creative Artistic Style Interface")
    print("🌐 Access http://localhost:8090 for 3D Memory Network")
    app.run(debug=True, host='0.0.0.0', port=8090)