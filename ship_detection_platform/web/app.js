// 全局配置
const CONFIG = {
    apiUrl: 'http://localhost:8000',
    wsUrl: 'ws://localhost:8001',
    confThreshold: 0.25,
    iouThreshold: 0.45
};

// WebSocket连接
let ws = null;
let isStreaming = false;

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initImageDetection();
    initVideoDetection();
    initRealtimeDetection();
    initSettings();
    checkAPIStatus();
});

// ==================== 导航 ====================
function initNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const tab = link.dataset.tab;
            switchTab(tab);
        });
    });
}

function switchTab(tabName) {
    // 更新导航
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        if (link.dataset.tab === tabName) {
            link.classList.add('active');
        }
    });
    
    // 更新内容
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName + 'Tab').classList.add('active');
}

// ==================== API状态检查 ====================
async function checkAPIStatus() {
    try {
        const response = await fetch(`${CONFIG.apiUrl}/api/health`);
        const data = await response.json();
        updateStatus(data.status === 'healthy');
    } catch (error) {
        updateStatus(false);
    }
}

function updateStatus(isOnline) {
    const statusEl = document.getElementById('apiStatus');
    if (isOnline) {
        statusEl.className = 'status-indicator online';
        statusEl.innerHTML = '<i class="fas fa-circle"></i> 在线';
    } else {
        statusEl.className = 'status-indicator offline';
        statusEl.innerHTML = '<i class="fas fa-circle"></i> 离线';
    }
}

// ==================== 图像检测 ====================
function initImageDetection() {
    const uploadArea = document.getElementById('uploadArea');
    const imageInput = document.getElementById('imageInput');
    const detectBtn = document.getElementById('detectBtn');
    const clearBtn = document.getElementById('clearImageBtn');
    const confSlider = document.getElementById('confThreshold');
    const iouSlider = document.getElementById('iouThreshold');
    
    // 点击上传
    uploadArea.addEventListener('click', () => imageInput.click());
    
    // 拖拽上传
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary)';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'var(--border)';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--border)';
        const files = e.dataTransfer.files;
        if (files.length > 0) handleImageUpload(files[0]);
    });
    
    // 文件选择
    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleImageUpload(e.target.files[0]);
    });
    
    // 检测按钮
    detectBtn.addEventListener('click', performDetection);
    
    // 清除按钮
    clearBtn.addEventListener('click', clearImage);
    
    // 滑块更新
    confSlider.addEventListener('input', (e) => {
        document.getElementById('confValue').textContent = e.target.value;
        CONFIG.confThreshold = parseFloat(e.target.value);
    });
    
    iouSlider.addEventListener('input', (e) => {
        document.getElementById('iouValue').textContent = e.target.value;
        CONFIG.iouThreshold = parseFloat(e.target.value);
    });
}

function handleImageUpload(file) {
    if (!file.type.startsWith('image/')) {
        showToast('请上传图像文件', 'error');
        return;
    }
    
    const reader = new FileReader();
    reader.onload = (e) => {
        const previewImg = document.getElementById('previewImage');
        previewImg.src = e.target.result;
        previewImg.dataset.file = file.name;
        
        document.getElementById('uploadArea').style.display = 'none';
        document.getElementById('previewContainer').style.display = 'block';
        document.getElementById('detectBtn').disabled = false;
        
        // 保存文件用于后续检测
        window.currentImageFile = file;
    };
    reader.readAsDataURL(file);
}

function clearImage() {
    document.getElementById('uploadArea').style.display = 'block';
    document.getElementById('previewContainer').style.display = 'none';
    document.getElementById('detectBtn').disabled = true;
    document.getElementById('resultContainer').innerHTML = '<div class="empty-state"><i class="fas fa-image"></i><p>等待检测结果...</p></div>';
    document.getElementById('resultStats').style.display = 'none';
    document.getElementById('detectionList').style.display = 'none';
    window.currentImageFile = null;
}

async function performDetection() {
    if (!window.currentImageFile) return;
    
    showLoading(true);
    
    try {
        const formData = new FormData();
        formData.append('file', window.currentImageFile);
        
        const response = await fetch(
            `${CONFIG.apiUrl}/api/detect?conf_threshold=${CONFIG.confThreshold}&iou_threshold=${CONFIG.iouThreshold}`,
            {
                method: 'POST',
                body: formData
            }
        );
        
        if (!response.ok) throw new Error('检测失败');
        
        const result = await response.json();
        displayDetectionResult(result);
        showToast(`检测完成，找到 ${result.detections.length} 个对象`, 'success');
    } catch (error) {
        showToast('检测失败: ' + error.message, 'error');
        console.error(error);
    } finally {
        showLoading(false);
    }
}

function displayDetectionResult(result) {
    // 显示结果图像
    const resultContainer = document.getElementById('resultContainer');
    resultContainer.innerHTML = `<img src="${document.getElementById('previewImage').src}" alt="结果">`;
    
    // 在图像上绘制检测框
    drawDetections(result.detections);
    
    // 显示统计
    document.getElementById('objectCount').textContent = result.detections.length;
    document.getElementById('inferenceTime').textContent = (result.inference_time * 1000).toFixed(1) + 'ms';
    document.getElementById('imageSize').textContent = `${result.image_size[0]}x${result.image_size[1]}`;
    document.getElementById('resultStats').style.display = 'grid';
    
    // 显示检测列表
    const detectionItems = document.getElementById('detectionItems');
    detectionItems.innerHTML = result.detections.map((det, i) => `
        <div class="detection-item">
            <div class="detection-info">
                <div class="detection-icon" style="background: ${getColorForClass(det.class_id)}">
                    <i class="fas fa-cube"></i>
                </div>
                <div class="detection-details">
                    <span class="detection-name">${det.class_name}</span>
                    <span class="detection-conf">置信度: ${(det.confidence * 100).toFixed(1)}%</span>
                </div>
            </div>
        </div>
    `).join('');
    document.getElementById('detectionList').style.display = 'block';
}

function drawDetections(detections) {
    const img = document.getElementById('previewImage');
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    
    ctx.drawImage(img, 0, 0);
    
    detections.forEach(det => {
        const [x1, y1, x2, y2] = det.bbox;
        const color = getColorForClass(det.class_id);
        
        // 绘制边界框
        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
        
        // 绘制标签
        ctx.fillStyle = color;
        ctx.fillRect(x1, y1 - 30, ctx.measureText(det.class_name).width + 20, 30);
        ctx.fillStyle = 'white';
        ctx.font = '16px Arial';
        ctx.fillText(`${det.class_name} ${(det.confidence * 100).toFixed(0)}%`, x1 + 5, y1 - 8);
    });
    
    document.getElementById('resultContainer').innerHTML = '';
    document.getElementById('resultContainer').appendChild(canvas);
}

function getColorForClass(classId) {
    const colors = ['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6', '#ec4899'];
    return colors[classId % colors.length];
}

// ==================== 视频检测 ====================
function initVideoDetection() {
    const videoUploadArea = document.getElementById('videoUploadArea');
    const videoInput = document.getElementById('videoInput');
    const processBtn = document.getElementById('processVideoBtn');
    const clearBtn = document.getElementById('clearVideoBtn');
    
    videoUploadArea.addEventListener('click', () => videoInput.click());
    
    videoInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleVideoUpload(e.target.files[0]);
    });
    
    processBtn.addEventListener('click', processVideo);
    clearBtn.addEventListener('click', clearVideo);
}

function handleVideoUpload(file) {
    if (!file.type.startsWith('video/')) {
        showToast('请上传视频文件', 'error');
        return;
    }
    
    const videoEl = document.getElementById('videoElement');
    videoEl.src = URL.createObjectURL(file);
    
    document.getElementById('videoUploadArea').style.display = 'none';
    document.getElementById('videoPreview').style.display = 'block';
    
    window.currentVideoFile = file;
}

function clearVideo() {
    document.getElementById('videoUploadArea').style.display = 'block';
    document.getElementById('videoPreview').style.display = 'none';
    document.getElementById('videoProgress').style.display = 'none';
    window.currentVideoFile = null;
}

async function processVideo() {
    showToast('视频处理功能开发中...', 'warning');
}

// ==================== 实时检测 ====================
function initRealtimeDetection() {
    const startBtn = document.getElementById('startCameraBtn');
    const stopBtn = document.getElementById('stopCameraBtn');
    
    startBtn.addEventListener('click', startCamera);
    stopBtn.addEventListener('click', stopCamera);
}

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        const video = document.getElementById('cameraVideo');
        video.srcObject = stream;
        
        document.getElementById('startCameraBtn').disabled = true;
        document.getElementById('stopCameraBtn').disabled = false;
        document.getElementById('cameraStats').style.display = 'grid';
        
        // 连接WebSocket
        connectWebSocket();
        
        // 开始发送帧
        isStreaming = true;
        streamVideo();
        
        showToast('摄像头已启动', 'success');
    } catch (error) {
        showToast('无法访问摄像头: ' + error.message, 'error');
    }
}

function stopCamera() {
    const video = document.getElementById('cameraVideo');
    if (video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
    }
    
    isStreaming = false;
    if (ws) ws.close();
    
    document.getElementById('startCameraBtn').disabled = false;
    document.getElementById('stopCameraBtn').disabled = true;
    document.getElementById('cameraStats').style.display = 'none';
    
    showToast('摄像头已停止', 'success');
}

function connectWebSocket() {
    ws = new WebSocket(`${CONFIG.wsUrl}/ws/detect`);
    
    ws.onopen = () => {
        console.log('WebSocket已连接');
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        displayRealtimeResult(data);
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket错误:', error);
        showToast('实时检测连接失败', 'error');
    };
}

function streamVideo() {
    if (!isStreaming) return;
    
    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('cameraCanvas');
    const ctx = canvas.getContext('2d');
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    ctx.drawImage(video, 0, 0);
    
    canvas.toBlob((blob) => {
        if (ws && ws.readyState === WebSocket.OPEN) {
            const reader = new FileReader();
            reader.onload = () => {
                ws.send(JSON.stringify({
                    frame: reader.result,
                    timestamp: Date.now()
                }));
            };
            reader.readAsDataURL(blob);
        }
        
        setTimeout(streamVideo, 100); // 10 FPS
    }, 'image/jpeg', 0.8);
}

function displayRealtimeResult(data) {
    if (data.processed_frame) {
        const canvas = document.getElementById('resultCanvas');
        const ctx = canvas.getContext('2d');
        const img = new Image();
        
        img.onload = () => {
            canvas.width = img.width;
            canvas.height = img.height;
            ctx.drawImage(img, 0, 0);
        };
        img.src = data.processed_frame;
    }
    
    // 更新统计
    if (data.inference_time) {
        document.getElementById('fpsValue').textContent = (1 / data.inference_time).toFixed(1);
        document.getElementById('latencyValue').textContent = (data.inference_time * 1000).toFixed(0) + 'ms';
    }
    
    // 更新检测列表
    document.getElementById('realtimeCount').textContent = data.num_objects || 0;
}

// ==================== 设置 ====================
function initSettings() {
    document.getElementById('testConnectionBtn').addEventListener('click', testConnection);
    
    // 加载保存的设置
    const savedApiUrl = localStorage.getItem('apiUrl');
    const savedWsUrl = localStorage.getItem('wsUrl');
    
    if (savedApiUrl) {
        document.getElementById('apiUrl').value = savedApiUrl;
        CONFIG.apiUrl = savedApiUrl;
    }
    
    if (savedWsUrl) {
        document.getElementById('wsUrl').value = savedWsUrl;
        CONFIG.wsUrl = savedWsUrl;
    }
}

async function testConnection() {
    const apiUrl = document.getElementById('apiUrl').value;
    CONFIG.apiUrl = apiUrl;
    localStorage.setItem('apiUrl', apiUrl);
    
    const result = await checkAPIStatus();
    if (result !== false) {
        showToast('连接成功', 'success');
    } else {
        showToast('连接失败', 'error');
    }
}

// ==================== 工具函数 ====================
function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    overlay.classList.toggle('active', show);
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
