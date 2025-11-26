# ⚡ 快速参考卡片

## 🚀 5秒启动

```bash
# Windows
双击 START_ALL.bat

# Linux/Mac
./START_ALL.sh
```

然后访问: **http://localhost:8080**

---

## 📍 关键文件位置

```
重要文档:
  📘 README.md              - 项目介绍
  🎯 PROJECT_OVERVIEW.md    - 完整总览
  ⚡ QUICK_REFERENCE.md     - 本文档
  🌐 WEB_GUIDE.md           - Web指南
  ✅ FINAL_SUMMARY.md       - 完成总结

快速开始:
  🚀 DEMO.py                - 功能演示
  🔧 START_ALL.bat          - 一键启动
  📖 docs/QUICKSTART.md     - 快速入门

配置文件:
  ⚙️  configs/yolo_ship.yaml    - YOLO配置
  ⚙️  configs/dino_ship.yaml    - DINO配置
  ⚙️  configs/data_example.yaml - 数据配置
```

---

## 💻 常用命令

### 检测命令
```bash
# 图像检测
python scripts/detect.py --model yolov8 --weights yolov8n.pt --source image.jpg

# 视频检测
python scripts/detect.py --model yolov8 --weights yolov8n.pt --source video.mp4

# 实时检测
python scripts/detect.py --model yolov8 --weights yolov8n.pt --source 0
```

### 训练命令
```bash
python scripts/train.py \
    --model yolov8n \
    --data configs/data_example.yaml \
    --epochs 100 \
    --batch-size 16
```

### 服务启动
```bash
# REST API
python api/rest_api.py --port 8000

# WebSocket
python api/websocket_api.py --port 8001

# Web前端
python web/server.py --port 8080
```

---

## 🔌 API端点速查

### REST API (http://localhost:8000)
```
GET  /api/health              健康检查
GET  /api/models              模型列表
POST /api/detect              图像检测
POST /api/detect/base64       Base64检测
POST /api/detect/visualize    可视化结果
```

### WebSocket (ws://localhost:8001)
```
WS /ws/detect                 实时检测
WS /ws/stream                 视频流
```

---

## 🎨 Python代码示例

### 基础检测
```python
from models import YOLODetector

detector = YOLODetector({'version': 'yolov8n'})
detections = detector.detect('image.jpg')

for det in detections:
    print(f"{det.class_name}: {det.confidence:.2f}")
```

### API调用
```python
import requests

with open('image.jpg', 'rb') as f:
    r = requests.post('http://localhost:8000/api/detect', files={'file': f})
    result = r.json()
    print(f"检测到 {len(result['detections'])} 个对象")
```

---

## 🎯 模型选择指南

| 场景 | 推荐模型 | 原因 |
|------|----------|------|
| 实时预览 | YOLOv8n | 速度最快 |
| 通用检测 | YOLOv8s | 速度和精度平衡 |
| 高精度 | YOLOv8l | 精度最高 |
| 零样本 | DINO | 不需要训练 |
| 分割 | SAM | 像素级分割 |

---

## ⚙️ 常用参数

### 检测参数
```
--conf 0.25      置信度阈值 (0.1-0.9)
--iou 0.45       IOU阈值 (0.1-0.9)
--device cuda    设备选择 (cuda/cpu)
--img-size 640   图像尺寸
```

### 训练参数
```
--epochs 100        训练轮数
--batch-size 16     批量大小
--lr 0.01          学习率
--workers 8        数据加载进程数
```

---

## 🔧 故障排查

| 问题 | 解决方案 |
|------|----------|
| 页面显示"离线" | 启动后端API服务 |
| 摄像头无法访问 | 检查浏览器权限 |
| CUDA错误 | 使用CPU: --device cpu |
| 端口被占用 | 修改端口号 |

---

## 📱 Web界面速查

### 页面布局
```
导航栏: [图像检测] [视频检测] [实时检测] [设置]

图像检测:
  左侧: 上传 + 参数设置
  右侧: 结果展示 + 统计

实时检测:
  左侧: 摄像头预览
  右侧: 检测结果
```

### 快捷操作
- 拖拽上传图像
- 滑块调整参数
- 点击启动摄像头
- 实时查看结果

---

## 🎓 学习路径

**新手**: 
1. 运行 `DEMO.py`
2. 阅读 `QUICKSTART.md`
3. 使用 Web 界面

**开发者**:
1. 查看 `PROJECT_OVERVIEW.md`
2. 阅读代码注释
3. 运行示例 `examples/`

**集成者**:
1. 阅读 `API_USAGE.md`
2. 测试 API 端点
3. 编写客户端代码

---

## 📊 性能参考

### RTX 3060
```
YOLOv8n: 150 FPS @ 640x640
YOLOv8s: 100 FPS @ 640x640
YOLOv8m: 65 FPS @ 640x640
YOLOv8l: 40 FPS @ 640x640
```

### 延迟
```
本地:   1-5ms
局域网: 5-20ms
公网:   50-200ms
```

---

## 🆘 获取帮助

```bash
# 查看演示
python DEMO.py

# 查看文档
start PROJECT_OVERVIEW.md    (Windows)
open PROJECT_OVERVIEW.md     (Mac)
xdg-open PROJECT_OVERVIEW.md (Linux)

# 检查服务状态
curl http://localhost:8000/api/health
```

---

## 📞 支持资源

**文档**: 项目根目录的 `.md` 文件  
**示例**: `examples/` 目录  
**配置**: `configs/` 目录  
**问题**: 查看文档中的"常见问题"章节

---

## ✅ 检查清单

部署前检查:
- [ ] Python 3.8+ 已安装
- [ ] 依赖包已安装 (`pip install -r requirements.txt`)
- [ ] 模型权重已下载（自动或手动）
- [ ] 端口 8000/8001/8080 未被占用

开始检测:
- [ ] 后端服务已启动
- [ ] Web界面可访问
- [ ] 测试图像已准备
- [ ] 参数已调整

---

**版本**: v1.0.0  
**更新**: 2024-11

---

💡 **提示**: 首次使用建议运行 `python DEMO.py` 了解系统功能！
