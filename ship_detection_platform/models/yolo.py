#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
YOLO模型实现
支持YOLOv5, YOLOv8等版本
"""

from typing import List, Dict, Any, Union
from pathlib import Path
import numpy as np
import cv2
import torch

from .base import BaseDetector, Detection
from core.registry import register_model
from core.logger import get_logger

logger = get_logger(__name__)


@register_model("yolov8")
@register_model("yolo")
class YOLODetector(BaseDetector):
    """YOLO检测器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化YOLO检测器
        
        Args:
            config: 配置字典
        """
        super().__init__(config)
        
        self.model_version = config.get('version', 'yolov8n')
        self.input_size = config.get('input_size', (640, 640))
        
        # 加载模型
        weights_path = config.get('weights_path')
        if weights_path:
            self.load_model(weights_path)
        else:
            # 使用预训练模型
            self._load_pretrained()
    
    def _load_pretrained(self) -> None:
        """加载预训练模型"""
        try:
            from ultralytics import YOLO
            logger.info(f"加载预训练YOLO模型: {self.model_version}")
            self.model = YOLO(f"{self.model_version}.pt")
            self.model.to(self.device)
            logger.info("YOLO模型加载成功")
        except Exception as e:
            logger.error(f"加载YOLO模型失败: {e}")
            raise
    
    def load_model(self, weights_path: Union[str, Path]) -> None:
        """
        加载模型权重
        
        Args:
            weights_path: 权重文件路径
        """
        try:
            from ultralytics import YOLO
            logger.info(f"加载YOLO权重: {weights_path}")
            self.model = YOLO(str(weights_path))
            self.model.to(self.device)
            logger.info("YOLO权重加载成功")
        except Exception as e:
            logger.error(f"加载YOLO权重失败: {e}")
            raise
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """
        预处理图像
        
        Args:
            image: 输入图像 (BGR格式)
        
        Returns:
            预处理后的图像
        """
        # YOLO的ultralytics库会自动处理预处理
        return image
    
    def inference(self, preprocessed_data: np.ndarray) -> Any:
        """
        模型推理
        
        Args:
            preprocessed_data: 预处理后的图像
        
        Returns:
            YOLO模型输出
        """
        results = self.model.predict(
            preprocessed_data,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            device=self.device,
            verbose=False
        )
        return results[0]  # 返回第一个结果
    
    def postprocess(self, model_output: Any, original_shape: tuple) -> List[Detection]:
        """
        后处理模型输出
        
        Args:
            model_output: YOLO模型输出
            original_shape: 原始图像尺寸
        
        Returns:
            检测结果列表
        """
        detections = []
        
        # 解析YOLO结果
        boxes = model_output.boxes
        
        for i in range(len(boxes)):
            # 获取边界框坐标
            xyxy = boxes.xyxy[i].cpu().numpy()
            
            # 获取置信度和类别
            conf = float(boxes.conf[i].cpu().numpy())
            cls_id = int(boxes.cls[i].cpu().numpy())
            
            # 获取类别名称
            cls_name = self.model.names[cls_id] if hasattr(self.model, 'names') else str(cls_id)
            
            # 创建检测对象
            detection = Detection(
                bbox=xyxy.tolist(),
                confidence=conf,
                class_id=cls_id,
                class_name=cls_name
            )
            
            detections.append(detection)
        
        return detections
    
    def train(self, train_config: Dict[str, Any]) -> None:
        """
        训练YOLO模型
        
        Args:
            train_config: 训练配置
        """
        logger.info("开始训练YOLO模型")
        
        try:
            results = self.model.train(
                data=train_config.get('data_yaml'),
                epochs=train_config.get('epochs', 100),
                batch=train_config.get('batch_size', 16),
                imgsz=train_config.get('img_size', 640),
                device=self.device,
                project=train_config.get('project', 'runs/train'),
                name=train_config.get('name', 'exp'),
                exist_ok=train_config.get('exist_ok', True),
                pretrained=train_config.get('pretrained', True),
                optimizer=train_config.get('optimizer', 'auto'),
                lr0=train_config.get('lr0', 0.01),
                weight_decay=train_config.get('weight_decay', 0.0005),
                warmup_epochs=train_config.get('warmup_epochs', 3),
                augment=train_config.get('augment', True),
                verbose=True
            )
            
            logger.info("YOLO模型训练完成")
            return results
        
        except Exception as e:
            logger.error(f"YOLO训练失败: {e}")
            raise
    
    def validate(self, val_config: Dict[str, Any]) -> Dict[str, float]:
        """
        验证模型
        
        Args:
            val_config: 验证配置
        
        Returns:
            验证指标
        """
        logger.info("开始验证YOLO模型")
        
        try:
            results = self.model.val(
                data=val_config.get('data_yaml'),
                batch=val_config.get('batch_size', 16),
                imgsz=val_config.get('img_size', 640),
                device=self.device,
                verbose=True
            )
            
            metrics = {
                'precision': float(results.box.p.mean()),
                'recall': float(results.box.r.mean()),
                'mAP50': float(results.box.map50),
                'mAP50-95': float(results.box.map),
            }
            
            logger.info(f"验证指标: {metrics}")
            return metrics
        
        except Exception as e:
            logger.error(f"YOLO验证失败: {e}")
            raise
    
    def export(self, export_path: Union[str, Path], format: str = "onnx") -> None:
        """
        导出模型
        
        Args:
            export_path: 导出路径
            format: 导出格式 (onnx, torchscript, tflite, etc.)
        """
        logger.info(f"导出YOLO模型为 {format} 格式")
        
        try:
            export_path = Path(export_path)
            export_path.parent.mkdir(parents=True, exist_ok=True)
            
            self.model.export(
                format=format,
                imgsz=self.input_size[0] if isinstance(self.input_size, tuple) else self.input_size
            )
            
            logger.info(f"模型已导出到: {export_path}")
        
        except Exception as e:
            logger.error(f"YOLO导出失败: {e}")
            raise


@register_model("yolov5")
class YOLOv5Detector(YOLODetector):
    """YOLOv5检测器"""
    
    def __init__(self, config: Dict[str, Any]):
        config['version'] = config.get('version', 'yolov5n')
        super().__init__(config)
    
    def _load_pretrained(self) -> None:
        """加载YOLOv5预训练模型"""
        try:
            logger.info(f"加载YOLOv5模型: {self.model_version}")
            self.model = torch.hub.load('ultralytics/yolov5', self.model_version, pretrained=True)
            self.model.to(self.device)
            self.model.conf = self.conf_threshold
            self.model.iou = self.iou_threshold
            logger.info("YOLOv5模型加载成功")
        except Exception as e:
            logger.error(f"加载YOLOv5模型失败: {e}")
            raise
    
    def inference(self, preprocessed_data: np.ndarray) -> Any:
        """YOLOv5推理"""
        results = self.model(preprocessed_data)
        return results
    
    def postprocess(self, model_output: Any, original_shape: tuple) -> List[Detection]:
        """YOLOv5后处理"""
        detections = []
        
        # 获取检测结果
        pred = model_output.xyxy[0].cpu().numpy()
        
        for det in pred:
            x1, y1, x2, y2, conf, cls_id = det
            
            cls_name = self.model.names[int(cls_id)] if hasattr(self.model, 'names') else str(int(cls_id))
            
            detection = Detection(
                bbox=[float(x1), float(y1), float(x2), float(y2)],
                confidence=float(conf),
                class_id=int(cls_id),
                class_name=cls_name
            )
            
            detections.append(detection)
        
        return detections


if __name__ == "__main__":
    # 测试YOLO检测器
    config = {
        'version': 'yolov8n',
        'device': 'cpu',
        'confidence_threshold': 0.25,
        'iou_threshold': 0.45,
    }
    
    detector = YOLODetector(config)
    print(f"YOLO检测器已创建: {detector.model_version}")
