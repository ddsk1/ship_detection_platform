# 船舶组立工业视觉目标检测平台

## 项目简介

这是一个通用的工业视觉目标检测平台，专门针对船舶组立场景设计。平台集成了多种先进的目标检测模型，包括：

- **YOLO系列**：实时目标检测，适合快速检测场景
- **DINO**：基于Transformer的检测模型，高精度检测
- **大模型**：集成SAM、CLIP等视觉大模型，支持零样本检测

## 主要功能

### 1. 多模型支持
- YOLO (v5/v8/v11)
- DINO/DINO-X
- SAM (Segment Anything Model)
- CLIP (零样本分类)

### 2. 完整训练流程
- 数据预处理和增强
- 模型训练和验证
- 超参数优化
- 模型导出和部署

### 3. 多种推理方式
- 图片检测
- 视频检测
- 实时流检测
- 批量检测

### 4. 工业化部署
- RESTful API接口
- WebSocket实时通信
- 模型版本管理
- 性能监控和日志

## 项目结构

```
ship_detection_platform/
├── configs/                  # 配置文件
│   ├── models/              # 模型配置
│   ├── datasets/            # 数据集配置
│   └── training/            # 训练配置
├── core/                    # 核心模块
│   ├── __init__.py
│   ├── config.py           # 配置管理
│   ├── registry.py         # 模型注册
│   └── logger.py           # 日志管理
├── models/                  # 模型实现
│   ├── __init__.py
│   ├── base.py             # 基类
│   ├── yolo.py             # YOLO模型
│   ├── dino.py             # DINO模型
│   └── large_models.py     # 大模型（SAM/CLIP）
├── data/                    # 数据处理
│   ├── __init__.py
│   ├── dataset.py          # 数据集类
│   ├── augmentation.py     # 数据增强
│   └── loader.py           # 数据加载器
├── training/                # 训练模块
│   ├── __init__.py
│   ├── trainer.py          # 训练器
│   ├── validator.py        # 验证器
│   └── optimizer.py        # 优化器
├── inference/               # 推理模块
│   ├── __init__.py
│   ├── detector.py         # 检测器
│   ├── predictor.py        # 预测器
│   └── post_process.py     # 后处理
├── api/                     # API接口
│   ├── __init__.py
│   ├── rest_api.py         # REST API
│   └── websocket_api.py    # WebSocket API
├── utils/                   # 工具函数
│   ├── __init__.py
│   ├── visualization.py    # 可视化
│   ├── metrics.py          # 评估指标
│   └── io.py               # IO操作
├── scripts/                 # 脚本工具
│   ├── train.py            # 训练脚本
│   ├── detect.py           # 检测脚本
│   ├── export.py           # 模型导出
│   └── evaluate.py         # 评估脚本
├── tests/                   # 测试
│   └── __init__.py
├── requirements.txt         # 依赖包
├── setup.py                # 安装脚本
└── README.md               # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 准备数据

将数据集放在 `datasets/` 目录下，支持COCO、YOLO、Pascal VOC等格式。

### 3. 训练模型

```bash
# YOLO训练
python scripts/train.py --model yolov8 --config configs/training/yolo.yaml

# DINO训练
python scripts/train.py --model dino --config configs/training/dino.yaml
```

### 4. 运行检测

```bash
# 图片检测
python scripts/detect.py --model yolov8 --source image.jpg

# 视频检测
python scripts/detect.py --model yolov8 --source video.mp4

# 摄像头实时检测
python scripts/detect.py --model yolov8 --source 0
```

### 5. 启动API服务

```bash
# REST API
python api/rest_api.py --port 8000

# WebSocket API
python api/websocket_api.py --port 8001
```

## 配置说明

### 模型配置

在 `configs/models/` 目录下配置各个模型的参数。

### 训练配置

在 `configs/training/` 目录下配置训练超参数。

### 数据集配置

在 `configs/datasets/` 目录下配置数据集路径和类别信息。

## 应用场景

本平台特别适用于船舶组立过程中的以下检测任务：

- 焊缝质量检测
- 零部件定位识别
- 缺陷检测
- 安全装备检测
- 组装进度监控

## 性能特点

- **高精度**：多模型融合，提供最佳检测精度
- **实时性**：支持实时视频流检测
- **可扩展**：模块化设计，易于添加新模型
- **工业化**：完整的部署方案和API接口

## 技术支持

如有问题，请提交Issue或联系开发团队。

## 许可证

MIT License
