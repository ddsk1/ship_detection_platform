# 快速开始指南

## 1. 安装

### 环境要求
- Python 3.8+
- CUDA 11.0+ (GPU版本)
- 8GB+ RAM

### 安装步骤

```bash
# 克隆项目
cd ship_detection_platform

# 安装依赖
pip install -r requirements.txt

# 或者使用setup.py安装
pip install -e .
```

## 2. 准备数据集

### YOLO格式数据集

```
datasets/ship_parts/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
├── labels/
│   ├── train/
│   ├── val/
│   └── test/
├── classes.txt
└── data.yaml
```

### 创建data.yaml

```yaml
path: ./datasets/ship_parts
train: images/train
val: images/val
nc: 10
names:
  0: weld
  1: bolt
  2: plate
  # ... 其他类别
```

## 3. 训练模型

### 训练YOLO

```bash
python scripts/train.py \
    --model yolov8n \
    --data configs/data_example.yaml \
    --epochs 100 \
    --batch-size 16 \
    --img-size 640 \
    --device cuda
```

### 恢复训练

```bash
python scripts/train.py \
    --model yolov8n \
    --data configs/data_example.yaml \
    --resume runs/train/exp/weights/last.pt
```

## 4. 运行检测

### 检测图像

```bash
python scripts/detect.py \
    --model yolov8 \
    --weights runs/train/exp/weights/best.pt \
    --source path/to/image.jpg \
    --save-img
```

### 检测视频

```bash
python scripts/detect.py \
    --model yolov8 \
    --weights runs/train/exp/weights/best.pt \
    --source path/to/video.mp4 \
    --save-img \
    --show
```

### 实时摄像头检测

```bash
python scripts/detect.py \
    --model yolov8 \
    --weights runs/train/exp/weights/best.pt \
    --source 0 \
    --show
```

## 5. 启动API服务

### REST API

```bash
python api/rest_api.py --host 0.0.0.0 --port 8000
```

访问: http://localhost:8000

### WebSocket API

```bash
python api/websocket_api.py --host 0.0.0.0 --port 8001
```

WebSocket端点: ws://localhost:8001/ws/detect

## 6. 使用不同模型

### DINO模型

```bash
# 使用云端API
python scripts/detect.py \
    --model dino \
    --api-token YOUR_API_TOKEN \
    --prompts weld crack defect \
    --source image.jpg
```

### SAM模型

```bash
python scripts/detect.py \
    --model sam \
    --weights path/to/sam_vit_h.pth \
    --source image.jpg
```

## 7. Python代码示例

### 基础检测

```python
from models import YOLODetector

# 创建检测器
config = {
    'version': 'yolov8n',
    'device': 'cuda',
    'confidence_threshold': 0.25,
}
detector = YOLODetector(config)

# 检测图像
detections = detector.detect('image.jpg')

# 打印结果
for det in detections:
    print(f"{det.class_name}: {det.confidence:.2f} at {det.bbox}")
```

### 批量检测

```python
from pathlib import Path
from models import YOLODetector

detector = YOLODetector({'version': 'yolov8n'})

# 获取所有图像
images = list(Path('images').glob('*.jpg'))

# 批量检测
for image_path in images:
    detections = detector.detect(str(image_path))
    print(f"{image_path.name}: {len(detections)} objects")
```

## 8. 常见问题

### Q: CUDA out of memory
A: 减小batch_size或使用更小的模型（如yolov8n）

### Q: 训练速度慢
A: 使用mixed_precision训练，或增加num_workers

### Q: 检测精度低
A: 增加训练轮数，使用更大的模型，或增强数据增强

## 9. 下一步

- 查看完整文档: `docs/USER_GUIDE.md`
- API文档: `docs/API_REFERENCE.md`
- 模型选择指南: `docs/MODEL_SELECTION.md`
