# API使用文档

## REST API

### 启动服务

```bash
python api/rest_api.py --host 0.0.0.0 --port 8000
```

### API端点

#### 1. 健康检查

```bash
curl http://localhost:8000/api/health
```

响应：
```json
{
  "status": "healthy",
  "detector_loaded": true
}
```

#### 2. 检测图像（文件上传）

```bash
curl -X POST "http://localhost:8000/api/detect" \
  -F "file=@image.jpg" \
  -F "conf_threshold=0.25"
```

响应：
```json
{
  "success": true,
  "message": "检测完成，找到 3 个对象",
  "detections": [
    {
      "bbox": [100, 150, 300, 400],
      "confidence": 0.85,
      "class_id": 0,
      "class_name": "weld"
    }
  ],
  "image_size": [640, 480],
  "inference_time": 0.045
}
```

#### 3. 检测Base64图像

```python
import requests
import base64

# 读取并编码图像
with open('image.jpg', 'rb') as f:
    image_data = base64.b64encode(f.read()).decode()

# 发送请求
response = requests.post(
    'http://localhost:8000/api/detect/base64',
    json={'image_base64': image_data}
)

result = response.json()
print(f"检测到 {len(result['detections'])} 个对象")
```

#### 4. 检测并返回可视化图像

```bash
curl -X POST "http://localhost:8000/api/detect/visualize" \
  -F "file=@image.jpg" \
  --output result.jpg
```

## WebSocket API

### 启动服务

```bash
python api/websocket_api.py --host 0.0.0.0 --port 8001
```

### Python客户端示例

```python
import asyncio
import websockets
import json
import base64
import cv2

async def detect_video():
    uri = "ws://localhost:8001/ws/detect"
    
    async with websockets.connect(uri) as websocket:
        # 打开视频
        cap = cv2.VideoCapture(0)  # 使用摄像头
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 编码帧
            _, buffer = cv2.imencode('.jpg', frame)
            frame_base64 = base64.b64encode(buffer).decode()
            
            # 发送帧
            message = {
                'frame': f'data:image/jpeg;base64,{frame_base64}',
                'frame_count': 1,
                'timestamp': 1234567890
            }
            await websocket.send(json.dumps(message))
            
            # 接收结果
            response = await websocket.recv()
            result = json.loads(response)
            
            print(f"检测到 {result['num_objects']} 个对象")
            
            # 显示结果
            if 'processed_frame' in result:
                # 解码并显示结果帧
                processed_base64 = result['processed_frame'].split(',')[1]
                img_data = base64.b64decode(processed_base64)
                nparr = np.frombuffer(img_data, np.uint8)
                result_frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                cv2.imshow('Result', result_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()

# 运行
asyncio.run(detect_video())
```

### JavaScript客户端示例

```javascript
// 连接WebSocket
const ws = new WebSocket('ws://localhost:8001/ws/detect');

ws.onopen = () => {
    console.log('WebSocket连接已建立');
};

ws.onmessage = (event) => {
    const result = JSON.parse(event.data);
    console.log(`检测到 ${result.num_objects} 个对象`);
    
    // 显示结果图像
    if (result.processed_frame) {
        const img = document.getElementById('result');
        img.src = result.processed_frame;
    }
};

// 发送图像
function sendFrame(imageData) {
    const message = {
        frame: imageData,  // data:image/jpeg;base64,xxx
        frame_count: 1,
        timestamp: Date.now()
    };
    ws.send(JSON.stringify(message));
}

// 从canvas获取图像
const canvas = document.getElementById('video-canvas');
const imageData = canvas.toDataURL('image/jpeg');
sendFrame(imageData);
```

## 高级用法

### 调整检测参数

```python
import requests

# 自定义阈值
response = requests.post(
    'http://localhost:8000/api/detect',
    files={'file': open('image.jpg', 'rb')},
    params={
        'conf_threshold': 0.5,  # 置信度阈值
        'iou_threshold': 0.3    # IOU阈值
    }
)
```

### 批量处理

```python
import requests
from pathlib import Path

images = Path('images').glob('*.jpg')

for img_path in images:
    with open(img_path, 'rb') as f:
        response = requests.post(
            'http://localhost:8000/api/detect',
            files={'file': f}
        )
        result = response.json()
        print(f"{img_path.name}: {len(result['detections'])} objects")
```

### 性能优化

1. **使用HTTP/2**：提高并发性能
2. **批处理**：一次发送多个图像
3. **图像压缩**：降低传输大小
4. **异步处理**：使用异步HTTP客户端

## 错误处理

### 常见错误码

- `400`：无效的请求参数
- `500`：服务器内部错误
- `503`：服务不可用

### 错误响应示例

```json
{
  "detail": "无效的图像文件"
}
```

## 性能指标

### 吞吐量
- REST API: ~50 requests/s
- WebSocket: ~30 fps

### 延迟
- 平均延迟: 40-60ms
- P99延迟: 100ms

## 安全建议

1. 使用HTTPS/WSS加密传输
2. 添加API认证（JWT Token）
3. 限制请求频率
4. 验证输入数据
5. 使用防火墙限制访问
