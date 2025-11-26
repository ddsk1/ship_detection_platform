#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
DINO模型实现
支持DINO和DINO-X
"""

from typing import List, Dict, Any, Union
from pathlib import Path
import numpy as np
import cv2

from .base import BaseDetector, Detection
from core.registry import register_model
from core.logger import get_logger

logger = get_logger(__name__)


@register_model("dino")
@register_model("dinox")
class DINODetector(BaseDetector):
    """DINO检测器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化DINO检测器
        
        Args:
            config: 配置字典
        """
        super().__init__(config)
        
        self.model_type = config.get('model_type', 'dinox')
        self.input_size = config.get('input_size', (800, 800))
        self.api_token = config.get('api_token', None)
        self.prompts = config.get('prompts', [])
        
        # 加载模型
        if config.get('use_cloud_api', True):
            self._init_cloud_api()
        else:
            self._init_local_model(config.get('weights_path'))
    
    def _init_cloud_api(self) -> None:
        """初始化云端API"""
        try:
            from dds_cloudapi_sdk import Config, Client
            
            if not self.api_token:
                raise ValueError("使用云端API需要提供api_token")
            
            logger.info("初始化DINO云端API")
            self.api_config = Config(self.api_token)
            self.client = Client(self.api_config)
            self.use_cloud = True
            logger.info("DINO云端API初始化成功")
        
        except Exception as e:
            logger.error(f"初始化DINO云端API失败: {e}")
            raise
    
    def _init_local_model(self, weights_path: Union[str, Path] = None) -> None:
        """初始化本地模型"""
        try:
            import torch
            from transformers import AutoModelForObjectDetection, AutoProcessor
            
            logger.info("初始化DINO本地模型")
            
            if weights_path:
                self.model = AutoModelForObjectDetection.from_pretrained(str(weights_path))
            else:
                # 使用预训练模型
                self.model = AutoModelForObjectDetection.from_pretrained(
                    "IDEA-Research/grounding-dino-base"
                )
            
            self.processor = AutoProcessor.from_pretrained("IDEA-Research/grounding-dino-base")
            self.model.to(self.device)
            self.model.eval()
            self.use_cloud = False
            
            logger.info("DINO本地模型初始化成功")
        
        except Exception as e:
            logger.error(f"初始化DINO本地模型失败: {e}")
            raise
    
    def load_model(self, weights_path: Union[str, Path]) -> None:
        """
        加载模型权重
        
        Args:
            weights_path: 权重文件路径
        """
        if self.use_cloud:
            logger.warning("云端API模式不支持加载本地权重")
            return
        
        self._init_local_model(weights_path)
    
    def preprocess(self, image: np.ndarray) -> Any:
        """
        预处理图像
        
        Args:
            image: 输入图像 (BGR格式)
        
        Returns:
            预处理后的数据
        """
        # 转换为RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        if self.use_cloud:
            return image_rgb
        else:
            # 本地模型预处理
            inputs = self.processor(
                images=image_rgb,
                text=self.prompts,
                return_tensors="pt"
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            return inputs
    
    def inference(self, preprocessed_data: Any) -> Any:
        """
        模型推理
        
        Args:
            preprocessed_data: 预处理后的数据
        
        Returns:
            模型输出
        """
        if self.use_cloud:
            return self._cloud_inference(preprocessed_data)
        else:
            return self._local_inference(preprocessed_data)
    
    def _cloud_inference(self, image: np.ndarray) -> Any:
        """云端API推理"""
        try:
            from dds_cloudapi_sdk import TextPrompt
            from dds_cloudapi_sdk.tasks.dinox import DinoxTask
            
            # 保存临时图像
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
                cv2.imwrite(f.name, cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
                temp_path = f.name
            
            # 创建任务
            task = DinoxTask(
                image_path=temp_path,
                prompts=[TextPrompt(text=p) for p in self.prompts],
            )
            
            # 运行任务
            self.client.run_task(task)
            
            # 清理临时文件
            import os
            os.unlink(temp_path)
            
            return task.result
        
        except Exception as e:
            logger.error(f"DINO云端推理失败: {e}")
            raise
    
    def _local_inference(self, inputs: Dict) -> Any:
        """本地模型推理"""
        try:
            import torch
            
            with torch.no_grad():
                outputs = self.model(**inputs)
            
            return outputs
        
        except Exception as e:
            logger.error(f"DINO本地推理失败: {e}")
            raise
    
    def postprocess(self, model_output: Any, original_shape: tuple) -> List[Detection]:
        """
        后处理模型输出
        
        Args:
            model_output: 模型输出
            original_shape: 原始图像尺寸
        
        Returns:
            检测结果列表
        """
        if self.use_cloud:
            return self._cloud_postprocess(model_output, original_shape)
        else:
            return self._local_postprocess(model_output, original_shape)
    
    def _cloud_postprocess(self, result: Any, original_shape: tuple) -> List[Detection]:
        """云端API结果后处理"""
        detections = []
        
        if result and hasattr(result, 'objects'):
            for obj in result.objects:
                # 获取边界框
                bbox = obj.bbox
                
                detection = Detection(
                    bbox=bbox,
                    confidence=float(obj.score),
                    class_id=0,  # DINO-X不使用固定类别ID
                    class_name=obj.category
                )
                
                detections.append(detection)
        
        return detections
    
    def _local_postprocess(self, outputs: Any, original_shape: tuple) -> List[Detection]:
        """本地模型结果后处理"""
        detections = []
        
        # 解析输出
        logits = outputs.logits[0]
        boxes = outputs.pred_boxes[0]
        
        # 过滤低置信度结果
        probs = logits.sigmoid()
        max_probs, labels = probs.max(dim=-1)
        
        mask = max_probs > self.conf_threshold
        
        filtered_boxes = boxes[mask]
        filtered_probs = max_probs[mask]
        filtered_labels = labels[mask]
        
        # 转换坐标
        h, w = original_shape
        for box, prob, label in zip(filtered_boxes, filtered_probs, filtered_labels):
            # 将归一化坐标转换为绝对坐标
            cx, cy, bw, bh = box.cpu().numpy()
            x1 = (cx - bw / 2) * w
            y1 = (cy - bh / 2) * h
            x2 = (cx + bw / 2) * w
            y2 = (cy + bh / 2) * h
            
            detection = Detection(
                bbox=[float(x1), float(y1), float(x2), float(y2)],
                confidence=float(prob),
                class_id=int(label),
                class_name=self.prompts[int(label)] if int(label) < len(self.prompts) else str(label)
            )
            
            detections.append(detection)
        
        return detections
    
    def train(self, train_config: Dict[str, Any]) -> None:
        """
        训练DINO模型
        
        Args:
            train_config: 训练配置
        """
        if self.use_cloud:
            logger.error("云端API模式不支持训练")
            raise NotImplementedError("云端API模式不支持训练")
        
        logger.info("开始训练DINO模型")
        
        # TODO: 实现DINO本地训练逻辑
        logger.warning("DINO本地训练功能待实现")
    
    def export(self, export_path: Union[str, Path], format: str = "onnx") -> None:
        """
        导出模型
        
        Args:
            export_path: 导出路径
            format: 导出格式
        """
        if self.use_cloud:
            logger.error("云端API模式不支持导出")
            raise NotImplementedError("云端API模式不支持导出")
        
        logger.info(f"导出DINO模型为 {format} 格式")
        
        try:
            import torch
            
            export_path = Path(export_path)
            export_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format == "onnx":
                # 创建示例输入
                dummy_image = torch.randn(1, 3, *self.input_size).to(self.device)
                dummy_text = self.prompts[0] if self.prompts else "object"
                dummy_inputs = self.processor(
                    images=np.zeros((*self.input_size, 3), dtype=np.uint8),
                    text=[dummy_text],
                    return_tensors="pt"
                )
                dummy_inputs = {k: v.to(self.device) for k, v in dummy_inputs.items()}
                
                # 导出ONNX
                torch.onnx.export(
                    self.model,
                    (dummy_inputs,),
                    str(export_path),
                    export_params=True,
                    opset_version=14,
                    do_constant_folding=True,
                )
                
                logger.info(f"模型已导出到: {export_path}")
            else:
                logger.warning(f"不支持的导出格式: {format}")
        
        except Exception as e:
            logger.error(f"DINO导出失败: {e}")
            raise


if __name__ == "__main__":
    # 测试DINO检测器（云端API）
    config = {
        'model_type': 'dinox',
        'use_cloud_api': True,
        'api_token': 'your_api_token',
        'prompts': ['crack', 'defect', 'weld'],
        'confidence_threshold': 0.3,
    }
    
    try:
        detector = DINODetector(config)
        print(f"DINO检测器已创建: {detector.model_type}")
    except Exception as e:
        print(f"创建DINO检测器失败: {e}")
