// MemoryBrain Web 应用JavaScript

$(document).ready(function() {
    // 全局变量
    let currentFileContent = '';
    let currentFileName = '';
    let statsModal = new bootstrap.Modal(document.getElementById('statsModal'));
    let editModal = new bootstrap.Modal(document.getElementById('editModal'));

    // 初始化事件监听器
    initEventListeners();

    // 加载初始数据
    loadMemories();
    loadTags();

    // 初始化文件上传区域
    initFileUpload();
});

// 初始化事件监听器
function initEventListeners() {
    // 文件选择按钮
    $('#selectFileBtn').click(function() {
        $('#fileInput').click();
    });

    // 文件输入变化
    $('#fileInput').change(function(e) {
        handleFileSelect(e);
    });

    // 保存记忆按钮
    $('#saveMemoryBtn').click(function() {
        saveFileAsMemory();
    });

    // 手动保存记忆
    $('#saveManualBtn').click(function() {
        saveManualMemory();
    });

    // 搜索记忆
    $('#searchBtn').click(function() {
        searchMemories();
    });

    $('#searchInput').keypress(function(e) {
        if (e.which === 13) {
            searchMemories();
        }
    });

    // 标签过滤
    $('#tagFilter').change(function() {
        filterByTag();
    });

    // 统计信息按钮
    $('#statsBtn').click(function() {
        showStats();
    });

    // 编辑内容按钮
    $('#editContentBtn').click(function() {
        openEditModal();
    });

    // 保存编辑内容
    $('#saveEditBtn').click(function() {
        saveEditedContent();
    });
}

// 初始化文件上传区域
function initFileUpload() {
    const $uploadArea = $('#uploadArea');

    // 拖拽事件
    $uploadArea.on('dragover', function(e) {
        e.preventDefault();
        e.stopPropagation();
        $(this).addClass('dragover');
    });

    $uploadArea.on('dragleave', function(e) {
        e.preventDefault();
        e.stopPropagation();
        $(this).removeClass('dragover');
    });

    $uploadArea.on('drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        $(this).removeClass('dragover');

        const files = e.originalEvent.dataTransfer.files;
        if (files.length > 0) {
            handleFileUpload(files[0]);
        }
    });

    // 点击上传区域
    $uploadArea.click(function() {
        $('#fileInput').click();
    });
}

// 处理文件选择
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        handleFileUpload(file);
    }
}

// 处理文件上传
function handleFileUpload(file) {
    const formData = new FormData();
    formData.append('file', file);

    showLoading($('#fileInfo'));

    $.ajax({
        url: '/api/upload',
        type: 'POST',
        data: formData,
        processData: false,
        contentType: false,
        success: function(response) {
            if (response.success) {
                currentFileContent = response.content;
                currentFileName = response.filename;

                displayFileInfo(response.filename, response.content);
                showContentPreview(response.content);
            } else {
                showError('文件解析失败: ' + response.error);
            }
        },
        error: function(xhr) {
            showError('文件上传失败: ' + (xhr.responseJSON?.error || '未知错误'));
        }
    });
}

// 显示文件信息
function displayFileInfo(filename, content) {
    const fileSize = content.length;
    const lines = content.split('\n').length;

    $('#fileName').text(filename);
    $('#fileDetails').text(`字符数: ${fileSize} | 行数: ${lines}`);
    $('#fileInfo').show();
}

// 显示内容预览
function showContentPreview(content) {
    $('#previewContent').text(content);
    $('#contentPreview').show();
}

// 保存文件为记忆
function saveFileAsMemory() {
    if (!currentFileContent) {
        showError('没有可保存的内容');
        return;
    }

    const metadata = {
        source: 'file_upload',
        filename: currentFileName,
        platform: 'file_import'
    };

    saveMemory(currentFileContent, metadata);
}

// 保存手动输入的记忆
function saveManualMemory() {
    const content = $('#manualContent').val().trim();
    if (!content) {
        showError('请输入记忆内容');
        return;
    }

    const metadata = {
        source: 'manual_input',
        platform: $('#platform').val(),
        importance: $('#importance').val(),
        tags: $('#tags').val().split(',').map(tag => tag.trim()).filter(tag => tag),
        location: $('#location').val()
    };

    saveMemory(content, metadata);

    // 清空表单
    $('#manualContent').val('');
    $('#tags').val('');
    $('#location').val('');
}

// 保存记忆到系统
function saveMemory(content, metadata) {
    showLoading($('#saveMemoryBtn, #saveManualBtn'));

    $.ajax({
        url: '/api/memories',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({
            content: content,
            metadata: metadata
        }),
        success: function(response) {
            if (response.success) {
                showSuccess('记忆保存成功！');

                // 清空文件相关内容
                if (metadata.source === 'file_upload') {
                    $('#fileInfo').hide();
                    $('#contentPreview').hide();
                    $('#fileInput').val('');
                    currentFileContent = '';
                    currentFileName = '';
                }

                // 重新加载记忆列表
                loadMemories();
                loadTags();
            } else {
                showError('保存失败: ' + response.error);
            }
        },
        error: function(xhr) {
            showError('保存失败: ' + (xhr.responseJSON?.error || '未知错误'));
        }
    });
}

// 加载记忆列表
function loadMemories(searchQuery = '') {
    let url = '/api/memories';
    if (searchQuery) {
        url += '?search=' + encodeURIComponent(searchQuery);
    }

    showLoading($('#memoryList'));

    $.get(url, function(response) {
        if (response.success) {
            displayMemories(response.memories);
            $('#memoryCount').text(response.total);
        } else {
            showError('加载记忆失败: ' + response.error);
        }
    }).fail(function(xhr) {
        showError('加载失败: ' + (xhr.responseJSON?.error || '未知错误'));
    });
}

// 显示记忆列表
function displayMemories(memories) {
    const $memoryList = $('#memoryList');

    if (memories.length === 0) {
        $memoryList.html(`
            <div class="text-center text-muted py-5">
                <i class="fas fa-inbox fa-2x mb-3"></i>
                <p>暂无记忆数据</p>
                <p class="small">上传文件或手动输入来开始记录记忆</p>
            </div>
        `);
        return;
    }

    const memoryItems = memories.map(memory => {
        const tags = memory.metadata?.tags || [];
        const platform = memory.metadata?.platform || 'unknown';
        const importance = memory.metadata?.importance || '中';
        const timestamp = memory.event_time || memory.metadata?.timestamp;

        const tagHtml = Array.isArray(tags) ? tags.map(tag =>
            `<span class="memory-tag">${tag}</span>`
        ).join('') : '';

        const platformClass = platform === 'gpt-4' ? 'platform' : '';
        const importanceClass = `importance-${importance.toLowerCase()}`;

        return `
            <div class="memory-item fade-in">
                <div class="memory-content">${escapeHtml(memory.content)}</div>
                <div class="memory-meta">
                    <small>
                        <i class="fas fa-clock me-1"></i>
                        ${formatTimestamp(timestamp)}
                        <span class="ms-3">
                            <i class="fas fa-robot me-1"></i>
                            ${platform}
                        </span>
                        <span class="ms-3">
                            <i class="fas fa-star me-1"></i>
                            ${importance}
                        </span>
                    </small>
                </div>
                ${tagHtml ? `<div class="memory-tags">${tagHtml}</div>` : ''}
            </div>
        `;
    }).join('');

    $memoryList.html(memoryItems);
}

// 搜索记忆
function searchMemories() {
    const query = $('#searchInput').val().trim();
    loadMemories(query);
}

// 按标签过滤
function filterByTag() {
    const selectedTag = $('#tagFilter').val();
    if (selectedTag) {
        // 实现标签过滤逻辑
        loadMemories(`tag:${selectedTag}`);
    } else {
        loadMemories();
    }
}

// 加载标签列表
function loadTags() {
    $.get('/api/tags', function(response) {
        if (response.success) {
            const $tagFilter = $('#tagFilter');
            $tagFilter.empty();
            $tagFilter.append('<option value="">所有标签</option>');

            response.tags.forEach(tag => {
                $tagFilter.append(`<option value="${tag}">${tag}</option>`);
            });
        }
    });
}

// 显示统计信息
function showStats() {
    statsModal.show();

    $.get('/api/stats', function(response) {
        if (response.success) {
            const stats = response.stats;
            const statsHtml = `
                <div class="stats-grid">
                    <div class="stats-card primary">
                        <div class="stats-number">${stats.discrete_memories || 0}</div>
                        <div class="stats-label">离散记忆</div>
                    </div>
                    <div class="stats-card success">
                        <div class="stats-number">${stats.knowledge_clusters || 0}</div>
                        <div class="stats-label">知识聚类</div>
                    </div>
                    <div class="stats-card info">
                        <div class="stats-number">${stats.contextual_memories || 0}</div>
                        <div class="stats-label">情境记忆</div>
                    </div>
                    <div class="stats-card warning">
                        <div class="stats-number">${(stats.compression_ratio * 100).toFixed(1)}%</div>
                        <div class="stats-label">压缩率</div>
                    </div>
                </div>
                <div class="mt-4">
                    <h6>系统信息</h6>
                    <ul class="list-group">
                        <li class="list-group-item d-flex justify-content-between">
                            <span>总存储大小</span>
                            <span>${formatBytes(stats.total_storage_size || 0)}</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>平均相关性</span>
                            <span>${(stats.average_relevance || 0).toFixed(3)}</span>
                        </li>
                        <li class="list-group-item d-flex justify-content-between">
                            <span>最后更新时间</span>
                            <span>${formatTimestamp(stats.last_update)}</span>
                        </li>
                    </ul>
                </div>
            `;
            $('#statsContent').html(statsHtml);
        } else {
            $('#statsContent').html(`<div class="alert alert-danger">${response.error}</div>`);
        }
    }).fail(function(xhr) {
        $('#statsContent').html(`<div class="alert alert-danger">加载失败: ${xhr.responseJSON?.error || '未知错误'}</div>`);
    });
}

// 打开编辑模态框
function openEditModal() {
    $('#editContent').val(currentFileContent);
    editModal.show();
}

// 保存编辑的内容
function saveEditedContent() {
    currentFileContent = $('#editContent').val();
    showContentPreview(currentFileContent);
    editModal.hide();
    showSuccess('内容已更新');
}

// 工具函数
function showLoading($element) {
    const loadingHtml = '<div class="text-center py-3"><div class="spinner-border text-primary" role="status"><span class="visually-hidden">加载中...</span></div></div>';
    $element.html(loadingHtml);
}

function showSuccess(message) {
    // 创建临时提示
    const $alert = $(`
        <div class="alert alert-success alert-dismissible fade show position-fixed" style="top: 20px; right: 20px; z-index: 9999;">
            <i class="fas fa-check-circle me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `);
    $('body').append($alert);
    setTimeout(() => $alert.alert('close'), 3000);
}

function showError(message) {
    const $alert = $(`
        <div class="alert alert-danger alert-dismissible fade show position-fixed" style="top: 20px; right: 20px; z-index: 9999;">
            <i class="fas fa-exclamation-circle me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `);
    $('body').append($alert);
    setTimeout(() => $alert.alert('close'), 5000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatTimestamp(timestamp) {
    if (!timestamp) return '未知时间';

    try {
        const date = new Date(timestamp);
        return date.toLocaleString('zh-CN');
    } catch (e) {
        return timestamp;
    }
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}