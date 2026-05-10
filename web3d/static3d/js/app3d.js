/**
 * MemoryBrain 3D 应用逻辑
 * 管理用户界面交互和数据流
 */

let memoryBrain3D = null;
let currentNetworkData = null;
let isLoading = false;

// 初始化应用
function initMemoryBrain3D() {
    console.log('🧠 初始化 MemoryBrain 3D...');

    // 创建3D引擎实例
    memoryBrain3D = new MemoryBrain3D('scene3d');

    // 初始化UI事件
    initUIEvents();

    // 加载初始数据
    loadNetworkData();

    // 设置全局函数供3D引擎调用
    window.showNodeDetails = showNodeDetails;
    window.hideNodeDetails = hideNodeDetails;

    // 启动性能监控
    startPerformanceMonitoring();
}

// Initialize UI Events
function initUIEvents() {
    // File upload functionality
    const fileUpload = document.getElementById('fileUpload');
    const uploadBtn = document.getElementById('uploadBtn');

    uploadBtn.addEventListener('click', () => {
        fileUpload.click();
    });

    fileUpload.addEventListener('change', handleFileUpload);

    // Search functionality
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');

    searchBtn.addEventListener('click', performSearch);
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });

    // Theme filtering
    const themeFilter = document.getElementById('themeFilter');
    themeFilter.addEventListener('change', (e) => {
        filterByTheme(e.target.value);
    });

    // View navigation tabs
    const navTabs = document.querySelectorAll('.nav-tab');
    navTabs.forEach(tab => {
        tab.addEventListener('click', (e) => {
            const view = e.currentTarget.dataset.view;
            switchView(view);
        });
    });

    // Panel controls
    const closePanelBtn = document.getElementById('closePanel');
    if (closePanelBtn) {
        closePanelBtn.addEventListener('click', hideInfoPanel);
    }

    // Timeline controls
    const closeTimelineBtn = document.getElementById('closeTimeline');
    if (closeTimelineBtn) {
        closeTimelineBtn.addEventListener('click', hideTimeline);
    }

    // Timeline slider
    const timelineSlider = document.querySelector('.timeline-slider input');
    if (timelineSlider) {
        timelineSlider.addEventListener('input', (e) => {
            filterByTimeRange(e.target.value);
        });
    }

    // Refresh functionality
    document.querySelector('.status-bar .btn').addEventListener('click', refreshData);
}

// 加载网络数据
function loadNetworkData() {
    showLoading(true);

    fetch('/api/memories3d')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentNetworkData = data;
                memoryBrain3D.loadNetworkData(data);
                updateUI(data);
                populateThemeFilter(data.nodes);
            } else {
                showError('加载数据失败: ' + data.error);
            }
        })
        .catch(error => {
            showError('网络请求失败: ' + error.message);
        })
        .finally(() => {
            showLoading(false);
        });
}

// 更新UI显示
function updateUI(data) {
    // 更新统计信息
    document.getElementById('totalNodes').textContent = data.total_nodes;
    document.getElementById('totalConnections').textContent = data.total_connections;
    document.getElementById('nodeCount').textContent = `节点: ${data.total_nodes}`;
    document.getElementById('connectionCount').textContent = `连接: ${data.total_connections}`;

    // 计算网络密度
    const maxConnections = (data.total_nodes * (data.total_nodes - 1)) / 2;
    const density = maxConnections > 0 ? (data.total_connections / maxConnections).toFixed(3) : 0;
    document.getElementById('networkDensity').textContent = density;

    // 计算平均连接数
    const avgConnections = data.total_nodes > 0 ? (data.total_connections * 2 / data.total_nodes).toFixed(2) : 0;
    document.getElementById('avgConnections').textContent = avgConnections;

    // 更新时间戳
    document.getElementById('lastUpdate').textContent = '最后更新: 刚刚';
}

// 填充主题过滤器
function populateThemeFilter(nodes) {
    const themeFilter = document.getElementById('themeFilter');
    const themes = [...new Set(nodes.map(node => node.theme))];

    // 检查是否有上传的文档
    const hasUploadedDocs = nodes.some(node => node.is_uploaded);
    if (hasUploadedDocs && !themes.includes('Document')) {
        themes.push('Document');
    }

    // 清空现有选项（除了"所有主题"）
    while (themeFilter.children.length > 1) {
        themeFilter.removeChild(themeFilter.lastChild);
    }

    // 添加主题选项（按字母顺序排序，但Document在最后）
    const sortedThemes = themes.filter(t => t !== 'Document').sort();
    if (themes.includes('Document')) {
        sortedThemes.push('Document');
    }

    sortedThemes.forEach(theme => {
        const option = document.createElement('option');
        option.value = theme;
        option.textContent = theme;
        themeFilter.appendChild(option);
    });
}

// 搜索功能
function performSearch() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) {
        loadNetworkData();
        return;
    }

    showLoading(true);

    fetch(`/api/memories3d?search=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentNetworkData = data;
                memoryBrain3D.loadNetworkData(data);
                updateUI(data);
            } else {
                showError('搜索失败: ' + data.error);
            }
        })
        .catch(error => {
            showError('搜索请求失败: ' + error.message);
        })
        .finally(() => {
            showLoading(false);
        });
}

// 按主题过滤
function filterByTheme(theme) {
    if (!currentNetworkData) return;

    if (theme === '') {
        // 显示所有节点
        memoryBrain3D.loadNetworkData(currentNetworkData);
    } else {
        // 过滤特定主题的节点
        const filteredData = {
            ...currentNetworkData,
            nodes: currentNetworkData.nodes.filter(node => {
                if (theme === 'Document') {
                    return node.theme === theme || node.is_uploaded;
                }
                return node.theme === theme;
            }),
            connections: currentNetworkData.connections.filter(conn => {
                const sourceNode = currentNetworkData.nodes.find(n => n.id === conn.source);
                const targetNode = currentNetworkData.nodes.find(n => n.id === conn.target);
                if (!sourceNode || !targetNode) return false;

                const sourceMatches = theme === 'Document' ?
                    (sourceNode.theme === theme || sourceNode.is_uploaded) :
                    sourceNode.theme === theme;
                const targetMatches = theme === 'Document' ?
                    (targetNode.theme === theme || targetNode.is_uploaded) :
                    targetNode.theme === theme;

                return sourceMatches && targetMatches;
            })
        };
        memoryBrain3D.loadNetworkData(filteredData);
    }

    // 高亮显示匹配的节点
    memoryBrain3D.highlightNodesByTheme(theme);
}

// 按时间范围过滤
function filterByTimeRange(sliderValue) {
    if (!currentNetworkData) return;

    const days = parseInt(sliderValue) / 100 * 30; // 转换为天数
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - days);

    const startDate = new Date('2020-01-01'); // 很远的过去
    const endDate = cutoffDate;

    memoryBrain3D.filterByTimeRange(startDate, endDate);
}

// 显示节点详情
function showNodeDetails(nodeData) {
    const panel = document.getElementById('infoPanel');
    const nodeTitle = document.getElementById('nodeTitle');
    const nodeContent = document.getElementById('nodeContent');
    const nodeTags = document.getElementById('nodeTags');
    const nodeConnections = document.getElementById('nodeConnections');
    const nodeMetadata = document.getElementById('nodeMetadata');

    // 更新面板内容
    nodeTitle.textContent = nodeData.title;
    nodeContent.textContent = nodeData.content;

    // 更新标签
    nodeTags.innerHTML = '';
    nodeData.metadata.tags.forEach(tag => {
        const tagSpan = document.createElement('span');
        tagSpan.className = 'badge badge-secondary';
        tagSpan.textContent = tag;
        nodeTags.appendChild(tagSpan);
    });

    // 更新连接关系
    nodeConnections.innerHTML = '';
    if (nodeData.connections && nodeData.connections.length > 0) {
        nodeData.connections.forEach(connection => {
            const connDiv = document.createElement('div');
            connDiv.className = 'connection-item';
            connDiv.innerHTML = `
                <i class="fas fa-link"></i>
                <span>${connection}</span>
            `;
            nodeConnections.appendChild(connDiv);
        });
    } else {
        nodeConnections.innerHTML = '<p class="detail-text">No connections available</p>';
    }

    // 更新元数据
    const metadata = nodeData.metadata;
    nodeMetadata.innerHTML = `
        <div class="metadata-item">
            <strong>Platform:</strong> <span class="badge badge-primary">${metadata.platform}</span>
        </div>
        <div class="metadata-item">
            <strong>Importance:</strong> <span class="badge badge-${getImportanceColor(metadata.importance)}">${metadata.importance}</span>
        </div>
        <div class="metadata-item">
            <strong>Created:</strong> ${formatDate(metadata.timestamp)}
        </div>
        <div class="metadata-item">
            <strong>Location:</strong> ${metadata.location || 'Not set'}
        </div>
        ${metadata.file_type ? `<div class="metadata-item">
            <strong>File Type:</strong> <span class="badge badge-secondary">${metadata.file_type}</span>
        </div>` : ''}
        ${metadata.file_size ? `<div class="metadata-item">
            <strong>File Size:</strong> ${(metadata.file_size / 1024).toFixed(1)} KB
        </div>` : ''}
        ${nodeData.is_uploaded ? `<div class="metadata-item">
            <strong>Type:</strong> <span class="badge badge-success">Uploaded Document</span>
        </div>` : ''}
    `;

    // 显示面板
    panel.classList.add('show');
}

// 隐藏节点详情
function hideNodeDetails() {
    document.getElementById('infoPanel').classList.remove('show');
}

// 获取重要性对应的颜色
function getImportanceColor(importance) {
    switch (importance) {
        case '高': return 'error';
        case '中': return 'warning';
        case '低': return 'info';
        default: return 'secondary';
    }
}

// 格式化日期
function formatDate(dateString) {
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch (e) {
        return dateString;
    }
}

// 显示/隐藏加载指示器
function showLoading(show) {
    isLoading = show;
    const indicator = document.getElementById('loadingIndicator');
    if (show) {
        indicator.classList.add('show');
    } else {
        indicator.classList.remove('show');
    }
}

// 显示错误信息
function showError(message) {
    console.error('MemoryBrain 3D Error:', message);

    // 创建错误提示
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-toast';
    errorDiv.innerHTML = `
        <div class="error-content">
            <i class="fas fa-exclamation-triangle"></i>
            <span>${message}</span>
            <button class="close-error">&times;</button>
        </div>
    `;

    document.body.appendChild(errorDiv);

    // 自动消失
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    }, 5000);

    // 关闭按钮事件
    errorDiv.querySelector('.close-error').addEventListener('click', () => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    });
}

// 视图控制函数
function showTimeView() {
    document.getElementById('timelineControl').classList.add('show');
    document.getElementById('timeViewBtn').classList.add('active');
    document.getElementById('networkViewBtn').classList.remove('active');
}

function showNetworkView() {
    document.getElementById('timelineControl').classList.remove('show');
    document.getElementById('networkViewBtn').classList.add('active');
    document.getElementById('timeViewBtn').classList.remove('active');
}

function toggleStatsPanel() {
    const panel = document.getElementById('statsPanel');
    panel.classList.toggle('show');

    // 更新统计数据
    fetch('/api/stats3d')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const stats = data.stats;
                document.getElementById('totalNodes').textContent = stats.total_memories;
                document.getElementById('totalConnections').textContent = stats.total_connections;
                document.getElementById('networkDensity').textContent = stats.network_density;
                document.getElementById('avgConnections').textContent = stats.avg_connections_per_node;
            }
        });
}

function hideStatsPanel() {
    document.getElementById('statsPanel').classList.remove('show');
}

function hideInfoPanel() {
    document.getElementById('infoPanel').classList.remove('show');
}

function hideTimeline() {
    document.getElementById('timelineControl').classList.remove('show');
    document.getElementById('timeViewBtn').classList.remove('active');
    document.getElementById('networkViewBtn').classList.add('active');
}

// 全屏模式
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen();
    } else {
        document.exitFullscreen();
    }
}

// 性能监控
function startPerformanceMonitoring() {
    let frameCount = 0;
    let lastTime = performance.now();

    function updateFPS() {
        frameCount++;
        const currentTime = performance.now();

        if (currentTime - lastTime >= 1000) {
            const fps = Math.round((frameCount * 1000) / (currentTime - lastTime));
            document.getElementById('fpsCounter').textContent = `FPS: ${fps}`;

            frameCount = 0;
            lastTime = currentTime;
        }

        requestAnimationFrame(updateFPS);
    }

    updateFPS();
}

// View Management
function switchView(view) {
    // Update active tab
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.remove('active');
        tab.setAttribute('aria-selected', 'false');
    });

    const activeTab = document.querySelector(`[data-view="${view}"]`);
    if (activeTab) {
        activeTab.classList.add('active');
        activeTab.setAttribute('aria-selected', 'true');
    }

    // Handle view-specific logic
    switch (view) {
        case 'network':
            showNetworkView();
            break;
        case 'timeline':
            showTimelineView();
            break;
        case 'analytics':
            showAnalyticsView();
            break;
    }
}

function showNetworkView() {
    // Hide timeline control
    const timelineControl = document.getElementById('timelineControl');
    if (timelineControl) {
        timelineControl.classList.remove('show');
    }

    // Ensure network view is active
    if (memoryBrain3D) {
        memoryBrain3D.setViewMode('network');
    }

    console.log('🔄 Switched to Network View');
}

function showTimelineView() {
    // Show timeline control
    const timelineControl = document.getElementById('timelineControl');
    if (timelineControl) {
        timelineControl.classList.add('show');
    }

    // Set timeline view mode
    if (memoryBrain3D) {
        memoryBrain3D.setViewMode('timeline');
    }

    console.log('⏰ Switched to Timeline View');
}

function showAnalyticsView() {
    // Hide timeline control
    const timelineControl = document.getElementById('timelineControl');
    if (timelineControl) {
        timelineControl.classList.remove('show');
    }

    // Set analytics view mode
    if (memoryBrain3D) {
        memoryBrain3D.setViewMode('analytics');
    }

    console.log('📊 Switched to Analytics View');
}

// Refresh data functionality
function refreshData() {
    showLoading(true);
    loadNetworkData();
}

// Enhanced loading indicator
function showLoading(show) {
    isLoading = show;
    const indicator = document.getElementById('loadingIndicator');

    if (show) {
        indicator.style.display = 'flex';
        indicator.style.opacity = '1';
    } else {
        indicator.style.opacity = '0';
        setTimeout(() => {
            indicator.style.display = 'none';
        }, 300);
    }
}

// Enhanced error display
function showError(message) {
    console.error('MemoryBrain 3D Error:', message);

    // Create accessible error notification
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-notification';
    errorDiv.setAttribute('role', 'alert');
    errorDiv.setAttribute('aria-live', 'assertive');
    errorDiv.innerHTML = `
        <div class="error-content">
            <div class="error-icon">
                <i class="fas fa-exclamation-triangle"></i>
            </div>
            <div class="error-message">
                <h4>Error</h4>
                <p>${message}</p>
            </div>
            <button class="error-close" aria-label="Dismiss error">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;

    document.body.appendChild(errorDiv);

    // Auto-dismiss after 8 seconds
    const dismissTimer = setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    }, 8000);

    // Manual dismiss
    errorDiv.querySelector('.error-close').addEventListener('click', () => {
        clearTimeout(dismissTimer);
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    });

// Use design system variables for styling
const designSystemStyles = document.createElement('style');
designSystemStyles.textContent = `
    .error-toast {
        background: var(--color-error) !important;
        border-radius: var(--radius-lg) !important;
        box-shadow: var(--shadow-xl) !important;
    }
`;
document.head.appendChild(designSystemStyles);
}

// Keyboard shortcuts
document.addEventListener('keydown', (event) => {
    // ESC key - hide all panels
    if (event.key === 'Escape') {
        hideInfoPanel();
    }

    // F key - fullscreen
    if (event.key === 'f' || event.key === 'F') {
        if (!event.ctrlKey && !event.metaKey) {
            event.preventDefault();
            toggleFullscreen();
        }
    }

    // S key - focus search
    if (event.key === 's' || event.key === 'S') {
        if (!event.ctrlKey && !event.metaKey) {
            event.preventDefault();
            document.getElementById('searchInput').focus();
        }
    }

    // Number keys 1-9 - switch themes
    if (event.key >= '1' && event.key <= '9') {
        const themeFilter = document.getElementById('themeFilter');
        const index = parseInt(event.key);
        if (themeFilter.children.length > index) {
            themeFilter.selectedIndex = index;
            themeFilter.dispatchEvent(new Event('change'));
        }
    }
});

// Enhanced metadata display for professional interface
function updateMetadataDisplay(metadata, isUploaded = false) {
    const metadataContainer = document.getElementById('nodeMetadata');

    let metadataHTML = `
        <div class="metadata-item">
            <strong>Platform:</strong>
            <span class="badge badge-primary">${metadata.platform}</span>
        </div>
        <div class="metadata-item">
            <strong>Importance:</strong>
            <span class="badge badge-${getImportanceColor(metadata.importance)}">${metadata.importance}</span>
        </div>
        <div class="metadata-item">
            <strong>Created:</strong>
            <span>${formatDate(metadata.timestamp)}</span>
        </div>
        <div class="metadata-item">
            <strong>Location:</strong>
            <span>${metadata.location || 'Not specified'}</span>
        </div>
    `;

    if (metadata.file_type) {
        metadataHTML += `
            <div class="metadata-item">
                <strong>File Type:</strong>
                <span class="badge badge-secondary">${metadata.file_type}</span>
            </div>
        `;
    }

    if (metadata.file_size) {
        metadataHTML += `
            <div class="metadata-item">
                <strong>File Size:</strong>
                <span>${(metadata.file_size / 1024).toFixed(1)} KB</span>
            </div>
        `;
    }

    if (isUploaded) {
        metadataHTML += `
            <div class="metadata-item">
                <strong>Type:</strong>
                <span class="badge badge-success">Uploaded Document</span>
            </div>
        `;
    }

    metadataContainer.innerHTML = metadataHTML;
}

// 处理文件上传
function handleFileUpload(event) {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    showLoading(true);

    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
        formData.append('files', files[i]);
    }

    fetch('/api/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showSuccess(`Successfully processed ${data.memories.length} document(s)`);

            // 重新加载网络数据以包含新上传的文档
            loadNetworkData();

            // 如果有新的记忆节点，高亮显示它们
            if (data.memories && data.memories.length > 0) {
                setTimeout(() => {
                    memoryBrain3D.highlightUploadedNodes(data.memories.map(m => m.id));
                }, 1000);
            }
        } else {
            showError('Upload failed: ' + data.error);
        }
    })
    .catch(error => {
        showError('Upload error: ' + error.message);
    })
    .finally(() => {
        showLoading(false);
        // 重置文件输入
        event.target.value = '';
    });
}

// 显示成功信息
function showSuccess(message) {
    console.log('MemoryBrain 3D Success:', message);

    // 创建成功提示
    const successDiv = document.createElement('div');
    successDiv.className = 'success-notification';
    successDiv.setAttribute('role', 'alert');
    successDiv.setAttribute('aria-live', 'polite');
    successDiv.innerHTML = `
        <div class="success-content">
            <div class="success-icon">
                <i class="fas fa-check-circle"></i>
            </div>
            <div class="success-message">
                <h4>Success</h4>
                <p>${message}</p>
            </div>
            <button class="success-close" aria-label="Dismiss success message">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;

    document.body.appendChild(successDiv);

    // 自动消失
    const dismissTimer = setTimeout(() => {
        if (successDiv.parentNode) {
            successDiv.parentNode.removeChild(successDiv);
        }
    }, 4000);

    // 关闭按钮事件
    successDiv.querySelector('.success-close').addEventListener('click', () => {
        clearTimeout(dismissTimer);
        if (successDiv.parentNode) {
            successDiv.parentNode.removeChild(successDiv);
        }
    });
}

// 添加额外的CSS样式
const additionalStyles = `
.error-toast {
    position: fixed;
    top: var(--spacing-4);
    left: 50%;
    transform: translateX(-50%);
    background: rgba(239, 68, 68, 0.95);
    color: var(--text-on-color);
    padding: var(--spacing-4) var(--spacing-5);
    border-radius: var(--radius-lg);
    z-index: var(--z-tooltip);
    box-shadow: var(--shadow-xl);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
}

.error-content {
    display: flex;
    align-items: center;
    gap: var(--spacing-3);
}

.error-content i {
    font-size: var(--text-lg);
}

.close-error {
    background: none;
    border: none;
    color: var(--text-on-color);
    font-size: var(--text-xl);
    cursor: pointer;
    margin-left: var(--spacing-3);
    opacity: 0.8;
    transition: opacity var(--transition-fast);
}

.close-error:hover {
    opacity: 1;
}

.error-notification {
    position: fixed;
    top: var(--spacing-4);
    right: var(--spacing-4);
    background: var(--color-error);
    color: var(--text-on-color);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-xl);
    z-index: var(--z-tooltip);
    max-width: 400px;
    animation: slideInRight var(--transition-normal);
}

.error-content {
    display: flex;
    align-items: flex-start;
    gap: var(--spacing-3);
    padding: var(--spacing-4);
}

.error-icon {
    flex-shrink: 0;
    width: var(--spacing-6);
    height: var(--spacing-6);
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.2);
    border-radius: var(--radius-full);
}

.error-icon i {
    font-size: var(--text-lg);
}

.error-message {
    flex: 1;
    min-width: 0;
}

.error-message h4 {
    margin: 0 0 var(--spacing-1);
    font-size: var(--text-base);
    font-weight: var(--font-weight-semibold);
}

.error-message p {
    margin: 0;
    font-size: var(--text-sm);
    opacity: 0.9;
}

.error-close {
    flex-shrink: 0;
    background: none;
    border: none;
    color: var(--text-on-color);
    cursor: pointer;
    padding: var(--spacing-1);
    border-radius: var(--radius-sm);
    transition: background var(--transition-fast);
}

.error-close:hover {
    background: rgba(255, 255, 255, 0.2);
}

.success-notification {
    position: fixed;
    top: var(--spacing-4);
    right: var(--spacing-4);
    background: var(--color-success);
    color: var(--text-on-color);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-xl);
    z-index: var(--z-tooltip);
    max-width: 400px;
    animation: slideInRight var(--transition-normal);
}

.success-content {
    display: flex;
    align-items: flex-start;
    gap: var(--spacing-3);
    padding: var(--spacing-4);
}

.success-icon {
    flex-shrink: 0;
    width: var(--spacing-6);
    height: var(--spacing-6);
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.2);
    border-radius: var(--radius-full);
}

.success-icon i {
    font-size: var(--text-lg);
}

.success-message {
    flex: 1;
    min-width: 0;
}

.success-message h4 {
    margin: 0 0 var(--spacing-1);
    font-size: var(--text-base);
    font-weight: var(--font-weight-semibold);
}

.success-message p {
    margin: 0;
    font-size: var(--text-sm);
    opacity: 0.9;
}

.success-close {
    flex-shrink: 0;
    background: none;
    border: none;
    color: var(--text-on-color);
    cursor: pointer;
    padding: var(--spacing-1);
    border-radius: var(--radius-sm);
    transition: background var(--transition-fast);
}

.success-close:hover {
    background: rgba(255, 255, 255, 0.2);
}

@keyframes slideInRight {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}

.connection-item {
    display: flex;
    align-items: center;
    gap: var(--spacing-2);
    padding: var(--spacing-2) 0;
    color: var(--text-secondary);
}

.connection-item i {
    color: var(--brand-accent);
    font-size: var(--text-sm);
}

.metadata-item {
    margin-bottom: var(--spacing-2);
    display: flex;
    align-items: center;
    gap: var(--spacing-2);
}

.metadata-item strong {
    color: var(--text-primary);
    min-width: 80px;
    font-weight: var(--font-weight-medium);
}

.detail-text {
    color: var(--text-secondary);
    font-size: var(--text-sm);
    line-height: var(--line-height-relaxed);
}
`;

// 添加样式到页面
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);

console.log('✅ MemoryBrain 3D 应用初始化完成');
console.log('🎮 快捷键: ESC(关闭面板), F(全屏), S(搜索), T(时间轴), N(网络), 1-9(主题过滤)');