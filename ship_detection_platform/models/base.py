#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
基础检测器抽象类
定义所有检测模型的通用接口
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Union, Optional
from pathlib import Path
import numpy as np
import cv2
from dataclasses import dataclass


@dataclass
class Detection:
    """检测结果"""
    bbox: List[float]  # [x1, y1, x2, y2]
    confidence: float
    class_id: int
    class_name: str
    mask: Optional[np.ndarray] = None  # 分割掩码（如果有）
    keypoints: Optional[List[float]] = None  # 关键点（如果有）
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            'bbox': self.bbox,
            'confidence': float(self.confidence),
            'class_id': int(self.class_id),
            'class_name': self.class_name,
        }
        if self.mask is not None:
            result['mask'] = self.mask.tolist()
        if self.keypoints is not None:
            result['keypoints'] = self.keypoints
        return result


class BaseDetector(ABC):
    """基础检测器抽象类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化检测器
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.model = None
        self.class_names = config.get('class_names', [])
        self.device = config.get('device', 'cuda')
        self.conf_threshold = config.get('confidence_threshold', 0.25)
        self.iou_threshold = config.get('iou_threshold', 0.45)
    
    @abstractmethod
    def load_model(self, weights_path: Union[str, Path]) -> None:
        """
        加载模型权重
        
        Args:
            weights_path: 权重文件路径
        """
        pass
    
    @abstractmethod
    def preprocess(self, image: np.ndarray) -> Any:
        """
        预处理图像
        
        Args:
            image: 输入图像 (numpy array, BGR格式)
        
        Returns:
            预处理后的数据
        """
        pass
    
    @abstractmethod
    def inference(self, preprocessed_data: Any) -> Any:
        """
        模型推理
        
        Args:
            preprocessed_data: 预处理后的数据
        
        Returns:
            模型输出
        """
        pass
    
    @abstractmethod
    def postprocess(self, model_output: Any, original_shape: tuple) -> List[Detection]:
        """
        后处理模型输出
        
        Args:
            model_output: 模型输出
            original_shape: 原始图像尺寸
        
        Returns:
            检测结果列表
        """
        pass
    
    def detect(self, image: Union[np.ndarray, str, Path]) -> List[Detection]:
        """
        执行完整的检测流程
        
        Args:
            image: 输入图像（numpy array或图像路径）
        
        Returns:
            检测结果列表
        """
        # 读取图像
        if isinstance(image, (str, Path)):
            image = cv2.imread(str(image))
            if image is None:
                raise ValueError(f"无法读取图像: {image}")
        
        # 保存原始尺寸
        original_shape = image.shape[:2]
        
        # 预处理
        preprocessed = self.preprocess(image)
        
        # 推理
        output = self.inference(preprocessed)
        
        # 后处理
        detections = self.postprocess(output, original_shape)
        
        return detections
    
    def detect_batch(self, images: List[Union[np.ndarray, str, Path]]) -> List[List[Detection]]:
        """
        批量检测
        
        Args:
            images: 图像列表
        
        Returns:
            每张图像的检测结果列表
        """
        results = []
        for image in images:
            detections = self.detect(image)
            results.append(detections)
        return results
    
    def visualize(
        self,
        image: np.ndarray,
        detections: List[Detection],
        show_conf: bool = True,
        line_thickness: int = 2
    ) -> np.ndarray:
        """
        可视化检测结果
        
        Args:
            image: 原始图像
            detections: 检测结果列表
            show_conf: 是否显示置信度
            line_thickness: 线条粗细
        
        Returns:
            可视化后的图像
        """
        result_img = image.copy()
        
        for det in detections:
            # 绘制边界框
            x1, y1, x2, y2 = [int(v) for v in det.bbox]
            
            # 根据类别设置颜色（简单的哈希着色）
            color = self._get_color(det.class_id)
            
            cv2.rectangle(result_img, (x1, y1), (x2, y2), color, line_thickness)
            
            # 绘制标签
            label = det.class_name
            if show_conf:
                label += f" {det.confidence:.2f}"
            
            # 计算文本尺寸
            (text_width, text_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            
            # 绘制文本背景
            cv2.rectangle(
                result_img,
                (x1, y1 - text_height - baseline - 5),
                (x1 + text_width, y1),
                color,
                -1
            )
            
            # 绘制文本
            cv2.putText(
                result_img,
                label,
                (x1, y1 - baseline - 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )
            
            # 如果有掩码，绘制掩码
            if det.mask is not None:
                mask = det.mask.astype(np.uint8)
                colored_mask = np.zeros_like(result_img)
                colored_mask[:] = color
                result_img = cv2.addWeighted(
                    result_img,
                    1.0,
                    cv2.bitwise_and(colored_mask, colored_mask, mask=mask),
                    0.3,
                    0
                )
        
        return result_img
    
    @staticmethod
    def _get_color(class_id: int) -> tuple:
        """根据类别ID生成颜色"""
        np.random.seed(class_id)
        return tuple(np.random.randint(0, 255, 3).tolist())
    
    def save_results(
        self,
        image: np.ndarray,
        detections: List[Detection],
        output_path: Union[str, Path],
        save_txt: bool = True
    ) -> None:
        """
        保存检测结果
        
        Args:
            image: 原始图像
            detections: 检测结果
            output_path: 输出路径
            save_txt: 是否保存文本标注
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 保存可视化图像
        result_img = self.visualize(image, detections)
        cv2.imwrite(str(output_path), result_img)
        
        # 保存文本标注
        if save_txt:
            txt_path = output_path.with_suffix('.txt')
            with open(txt_path, 'w') as f:
                for det in detections:
                    # YOLO格式: class_id x_center y_center width height confidence
                    x1, y1, x2, y2 = det.bbox
                    h, w = image.shape[:2]
                    x_center = ((x1 + x2) / 2) / w
                    y_center = ((y1 + y2) / 2) / h
                    width = (x2 - x1) / w
                    height = (y2 - y1) / h
                    
                    f.write(
                        f"{det.class_id} {x_center:.6f} {y_center:.6f} "
                        f"{width:.6f} {height:.6f} {det.confidence:.6f}\n"
                    )
    
    @abstractmethod
    def train(self, train_config: Dict[str, Any]) -> None:
        """
        训练模型
        
        Args:
            train_config: 训练配置
        """
        pass
    
    @abstractmethod
    def export(self, export_path: Union[str, Path], format: str = "onnx") -> None:
        """
        导出模型
        
        Args:
            export_path: 导出路径
            format: 导出格式 (onnx, torchscript, etc.)
        """
        pass
