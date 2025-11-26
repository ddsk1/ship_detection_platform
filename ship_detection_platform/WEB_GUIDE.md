# Web前端完整指南

## 🎯 快速开始

### 方法1：一键启动（推荐）

**Windows:**
```batch
# 双击运行
START_ALL.bat
```

**Linux/Mac:**
```bash
chmod +x START_ALL.sh
./START_ALL.sh
```

### 方法2：手动启动

```bash
# 终端1: REST API
python api/rest_api.py --port 8000

# 终端2: WebSocket API
python api/websocket_api.py --port 8001

# 终端3: Web前端
python web/server.py --port 8080

# 浏览器访问
http://localhost:8080
```

## 📱 界面功能详解

### 1. 图像检测

#### 上传图像
- **方式1**: 点击上传区域选择文件
- **方式2**: 直接拖拽图像到上传区域
- **支持格式**: JPG, JPEG, PNG, BMP

#### 调整参数
```
置信度阈值 (0.1-0.9)
├─ 0.1-0.3: 检测更多对象（可能有误检）
├─ 0.25-0.4: 推荐值（平衡）
└─ 0.5-0.9: 只保留高置信度结果

IOU阈值 (0.1-0.9)
├─ 0.1-0.3: 保留更多重叠框
├─ 0.4-0.5: 推荐值
└─ 0.6-0.9: 严格去重
```

#### 模型选择
| 模型 | 速度 | 精度 | 适用场景 |
|------|------|------|----------|
| YOLOv8n | ⚡⚡⚡⚡⚡ | ⭐⭐⭐ | 实时预览 |
| YOLOv8s | ⚡⚡⚡⚡ | ⭐⭐⭐⭐ | 通用检测 |
| YOLOv8m | ⚡⚡⚡ | ⭐⭐⭐⭐ | 精度优先 |
| YOLOv8l | ⚡⚡ | ⭐⭐⭐⭐⭐ | 高精度 |
| DINO | ⚡⚡ | ⭐⭐⭐⭐⭐ | 特殊场景 |

#### 结果展示
- ✅ 可视化检测框
- ✅ 检测对象数量
- ✅ 推理时间
- ✅ 图像尺寸
- ✅ 详细检测列表

### 2. 视频检测

#### 上传视频
- 支持格式: MP4, AVI, MOV
- 建议分辨率: 720p-1080p
- 建议时长: < 1分钟（长视频处理时间较长）

#### 处理流程
```
上传视频 → 预览 → 开始处理 → 显示进度 → 查看结果
```

### 3. 实时检测

#### 启动摄像头
1. 点击"启动摄像头"
2. 浏览器请求权限
3. 允许访问摄像头
4. 自动开始实时检测

#### 性能指标
- **FPS**: 每秒处理帧数
- **延迟**: 单帧处理时间
- **检测对象**: 当前检测到的对象数

#### 优化建议
```javascript
// 在 app.js 中调整帧率
setTimeout(streamVideo, 100); // 10 FPS (默认)
setTimeout(streamVideo, 33);  // 30 FPS (高性能)
setTimeout(streamVideo, 200); // 5 FPS (低配置)
```

### 4. 系统设置

#### API配置
```
REST API地址: http://localhost:8000
WebSocket地址: ws://localhost:8001
```

**远程服务器配置示例：**
```
REST API地址: http://192.168.1.100:8000
WebSocket地址: ws://192.168.1.100:8001
```

#### 显示选项
- [x] 显示标签
- [x] 显示置信度
- [x] 显示FPS

## 🛠️ 开发自定义

### 修改颜色主题

编辑 `web/styles.css`:
```css
:root {
    --primary: #2563eb;  /* 主色调 */
    --success: #10b981;  /* 成功色 */
    --danger: #ef4444;   /* 危险色 */
}
```

### 添加新的检测类别

编辑 `web/app.js`:
```javascript
function getColorForClass(classId) {
    const colors = [
        '#ef4444',  // 红色 - 危险
        '#f59e0b',  // 橙色 - 警告
        '#10b981',  // 绿色 - 正常
        // 添加更多颜色
    ];
    return colors[classId % colors.length];
}
```

### 修改实时检测帧率

编辑 `web/app.js`:
```javascript
// 找到这一行
setTimeout(streamVideo, 100); // 10 FPS

// 修改为
setTimeout(streamVideo, 50); // 20 FPS
```

## 🔧 故障排查

### 问题1: 页面显示"离线"

**原因**: 后端API服务未启动

**解决**:
```bash
# 检查服务是否运行
netstat -an | findstr "8000"  # Windows
lsof -i :8000                 # Linux/Mac

# 启动REST API
python api/rest_api.py --port 8000
```

### 问题2: 实时检测无法连接

**原因**: WebSocket服务未启动

**解决**:
```bash
# 检查WebSocket服务
netstat -an | findstr "8001"  # Windows
lsof -i :8001                 # Linux/Mac

# 启动WebSocket API
python api/websocket_api.py --port 8001
```

### 问题3: 摄像头无法访问

**原因**: 
- 浏览器未授权
- HTTPS要求
- 摄像头被占用

**解决**:
1. 检查浏览器权限设置
2. 使用 `localhost` 或 `127.0.0.1` (HTTP可用)
3. 关闭其他使用摄像头的应用

### 问题4: 跨域错误

**原因**: CORS配置问题

**解决**:
在 `api/rest_api.py` 中已配置CORS，确保：
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
)
```

### 问题5: 检测速度慢

**优化方案**:
1. 使用更小的模型（YOLOv8n）
2. 降低图像分辨率
3. 调整置信度阈值
4. 使用GPU加速

## 📊 性能基准

### 检测速度 (RTX 3060)

| 模型 | 图像大小 | FPS | 延迟 |
|------|----------|-----|------|
| YOLOv8n | 640x640 | 150 | 6.7ms |
| YOLOv8s | 640x640 | 100 | 10ms |
| YOLOv8m | 640x640 | 65 | 15ms |
| YOLOv8l | 640x640 | 40 | 25ms |

### 网络延迟

| 场景 | 延迟 |
|------|------|
| 本地 | 1-5ms |
| 局域网 | 5-20ms |
| 公网 | 50-200ms |

## 🔒 安全建议

### 生产环境部署

1. **使用HTTPS**
```bash
# 使用nginx反向代理
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8080;
    }
}
```

2. **添加认证**
- 使用JWT Token
- 添加API密钥
- 实现用户登录

3. **限制访问**
```python
# 在FastAPI中添加
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.get("/api/protected")
async def protected_route(token: str = Depends(security)):
    # 验证token
    pass
```

## 📱 移动端适配

Web界面已支持响应式设计，可在移动设备上使用。

**推荐配置**:
- 使用Chrome/Safari移动版
- 竖屏模式
- WiFi连接（避免流量消耗）

## 🎨 界面截图说明

### 主界面布局
```
┌──────────────────────────────────────┐
│  导航栏  [图像] [视频] [实时] [设置]  │
├──────────────┬───────────────────────┤
│              │                       │
│   上传区域   │      结果显示         │
│              │                       │
│   参数设置   │      统计信息         │
│              │                       │
│  [开始检测]  │      检测列表         │
│              │                       │
└──────────────┴───────────────────────┘
```

## 💡 使用技巧

1. **快速测试**: 使用YOLOv8n模型快速验证
2. **精确检测**: 使用YOLOv8l或DINO模型
3. **批量处理**: 使用Python脚本代替Web界面
4. **保存结果**: 右键点击结果图像保存

## 📞 技术支持

遇到问题？

1. 查看浏览器控制台 (F12)
2. 查看后端日志
3. 检查网络连接
4. 提交Issue

---

**文档版本**: 1.0.0  
**最后更新**: 2024-11
