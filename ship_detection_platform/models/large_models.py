#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
大模型实现
包括SAM (Segment Anything Model) 和 CLIP
"""

from typing import List, Dict, Any, Union, Optional
from pathlib import Path
import numpy as np
import cv2
import torch

from .base import BaseDetector, Detection
from core.registry import register_model
from core.logger import get_logger

logger = get_logger(__name__)


@register_model("sam")
class SAMDetector(BaseDetector):
    """SAM (Segment Anything Model) 检测器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化SAM检测器
        
        Args:
            config: 配置字典
        """
        super().__init__(config)
        
        self.model_type = config.get('model_type', 'vit_h')
        self.checkpoint_path = config.get('checkpoint_path', None)
        self.points_per_side = config.get('points_per_side', 32)
        self.pred_iou_thresh = config.get('pred_iou_thresh', 0.88)
        self.stability_score_thresh = config.get('stability_score_thresh', 0.95)
        
        self._load_sam_model()
    
    def _load_sam_model(self) -> None:
        """加载SAM模型"""
        try:
            from segment_anything import sam_model_registry, SamAutomaticMaskGenerator, SamPredictor
            
            logger.info(f"加载SAM模型: {self.model_type}")
            
            if self.checkpoint_path is None:
                # 自动下载预训练模型
                logger.info("未指定权重路径，将下载预训练模型")
                checkpoint_map = {
                    'vit_h': 'sam_vit_h_4b8939.pth',
                    'vit_l': 'sam_vit_l_0b3195.pth',
                    'vit_b': 'sam_vit_b_01ec64.pth'
                }
                self.checkpoint_path = checkpoint_map.get(self.model_type, 'sam_vit_h_4b8939.pth')
            
            # 加载模型
            sam = sam_model_registry[self.model_type](checkpoint=self.checkpoint_path)
            sam.to(device=self.device)
            
            # 创建自动掩码生成器
            self.mask_generator = SamAutomaticMaskGenerator(
                model=sam,
                points_per_side=self.points_per_side,
                pred_iou_thresh=self.pred_iou_thresh,
                stability_score_thresh=self.stability_score_thresh,
            )
            
            # 创建预测器（用于交互式分割）
            self.predictor = SamPredictor(sam)
            
            logger.info("SAM模型加载成功")
        
        except Exception as e:
            logger.error(f"加载SAM模型失败: {e}")
            raise
    
    def load_model(self, weights_path: Union[str, Path]) -> None:
        """
        加载模型权重
        
        Args:
            weights_path: 权重文件路径
        """
        self.checkpoint_path = str(weights_path)
        self._load_sam_model()
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """
        预处理图像
        
        Args:
            image: 输入图像 (BGR格式)
        
        Returns:
            预处理后的图像 (RGB格式)
        """
        # 转换为RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return image_rgb
    
    def inference(self, preprocessed_data: np.ndarray) -> List[Dict]:
        """
        模型推理 - 自动生成所有掩码
        
        Args:
            preprocessed_data: 预处理后的图像
        
        Returns:
            掩码列表
        """
        masks = self.mask_generator.generate(preprocessed_data)
        return masks
    
    def inference_with_points(
        self,
        image: np.ndarray,
        point_coords: np.ndarray,
        point_labels: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        基于点提示的推理
        
        Args:
            image: 输入图像 (RGB格式)
            point_coords: 点坐标 [[x1, y1], [x2, y2], ...]
            point_labels: 点标签 [1, 1, 0, ...] (1=前景, 0=背景)
        
        Returns:
            包含掩码和分数的字典
        """
        self.predictor.set_image(image)
        
        masks, scores, logits = self.predictor.predict(
            point_coords=point_coords,
            point_labels=point_labels,
            multimask_output=True,
        )
        
        return {
            'masks': masks,
            'scores': scores,
            'logits': logits
        }
    
    def inference_with_box(
        self,
        image: np.ndarray,
        box: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        基于边界框提示的推理
        
        Args:
            image: 输入图像 (RGB格式)
            box: 边界框 [x1, y1, x2, y2]
        
        Returns:
            包含掩码和分数的字典
        """
        self.predictor.set_image(image)
        
        masks, scores, logits = self.predictor.predict(
            box=box,
            multimask_output=False,
        )
        
        return {
            'masks': masks,
            'scores': scores,
            'logits': logits
        }
    
    def postprocess(self, model_output: List[Dict], original_shape: tuple) -> List[Detection]:
        """
        后处理模型输出
        
        Args:
            model_output: SAM模型输出（掩码列表）
            original_shape: 原始图像尺寸
        
        Returns:
            检测结果列表
        """
        detections = []
        
        for i, mask_data in enumerate(model_output):
            # 获取掩码
            segmentation = mask_data['segmentation']
            
            # 计算边界框
            y_indices, x_indices = np.where(segmentation)
            if len(y_indices) == 0:
                continue
            
            x1, y1 = float(x_indices.min()), float(y_indices.min())
            x2, y2 = float(x_indices.max()), float(y_indices.max())
            
            # 获取置信度
            conf = float(mask_data.get('predicted_iou', 0.0))
            
            detection = Detection(
                bbox=[x1, y1, x2, y2],
                confidence=conf,
                class_id=0,  # SAM不区分类别
                class_name="object",
                mask=segmentation
            )
            
            detections.append(detection)
        
        return detections
    
    def train(self, train_config: Dict[str, Any]) -> None:
        """SAM不支持训练"""
        logger.error("SAM模型不支持直接训练")
        raise NotImplementedError("SAM模型不支持直接训练")
    
    def export(self, export_path: Union[str, Path], format: str = "onnx") -> None:
        """
        导出模型
        
        Args:
            export_path: 导出路径
            format: 导出格式
        """
        logger.info(f"导出SAM模型为 {format} 格式")
        logger.warning("SAM导出功能待完善")


@register_model("clip")
class CLIPDetector(BaseDetector):
    """CLIP零样本检测器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化CLIP检测器
        
        Args:
            config: 配置字典
        """
        super().__init__(config)
        
        self.model_name = config.get('model_name', 'ViT-B/32')
        self.text_prompts = config.get('text_prompts', [])
        
        self._load_clip_model()
    
    def _load_clip_model(self) -> None:
        """加载CLIP模型"""
        try:
            import clip
            
            logger.info(f"加载CLIP模型: {self.model_name}")
            
            self.model, self.preprocess_fn = clip.load(self.model_name, device=self.device)
            self.model.eval()
            
            # 编码文本提示
            if self.text_prompts:
                self._encode_text_prompts()
            
            logger.info("CLIP模型加载成功")
        
        except Exception as e:
            logger.error(f"加载CLIP模型失败: {e}")
            raise
    
    def _encode_text_prompts(self) -> None:
        """编码文本提示"""
        import clip
        
        text_inputs = clip.tokenize(self.text_prompts).to(self.device)
        
        with torch.no_grad():
            self.text_features = self.model.encode_text(text_inputs)
            self.text_features /= self.text_features.norm(dim=-1, keepdim=True)
    
    def load_model(self, weights_path: Union[str, Path]) -> None:
        """CLIP使用预训练模型，不支持自定义权重加载"""
        logger.warning("CLIP检测器使用预训练模型")
    
    def preprocess(self, image: np.ndarray) -> torch.Tensor:
        """
        预处理图像
        
        Args:
            image: 输入图像 (BGR格式)
        
        Returns:
            预处理后的张量
        """
        # 转换为RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # CLIP预处理
        from PIL import Image
        image_pil = Image.fromarray(image_rgb)
        image_tensor = self.preprocess_fn(image_pil).unsqueeze(0).to(self.device)
        
        return image_tensor
    
    def inference(self, preprocessed_data: torch.Tensor) -> torch.Tensor:
        """
        模型推理
        
        Args:
            preprocessed_data: 预处理后的张量
        
        Returns:
            图像特征
        """
        with torch.no_grad():
            image_features = self.model.encode_image(preprocessed_data)
            image_features /= image_features.norm(dim=-1, keepdim=True)
        
        return image_features
    
    def classify_image(self, image: Union[np.ndarray, str, Path]) -> Dict[str, float]:
        """
        对整张图像进行分类
        
        Args:
            image: 输入图像
        
        Returns:
            类别及其概率
        """
        # 预处理
        if isinstance(image, (str, Path)):
            image = cv2.imread(str(image))
        
        preprocessed = self.preprocess(image)
        
        # 推理
        image_features = self.inference(preprocessed)
        
        # 计算相似度
        similarity = (100.0 * image_features @ self.text_features.T).softmax(dim=-1)
        
        # 转换为字典
        results = {}
        for i, prompt in enumerate(self.text_prompts):
            results[prompt] = float(similarity[0, i])
        
        return results
    
    def detect_with_sliding_window(
        self,
        image: np.ndarray,
        window_size: tuple = (224, 224),
        stride: int = 112
    ) -> List[Detection]:
        """
        使用滑动窗口进行检测
        
        Args:
            image: 输入图像
            window_size: 窗口大小
            stride: 滑动步长
        
        Returns:
            检测结果列表
        """
        h, w = image.shape[:2]
        win_h, win_w = window_size
        
        detections = []
        
        for y in range(0, h - win_h + 1, stride):
            for x in range(0, w - win_w + 1, stride):
                # 提取窗口
                window = image[y:y+win_h, x:x+win_w]
                
                # 分类
                probs = self.classify_image(window)
                
                # 找到最大概率的类别
                max_class = max(probs, key=probs.get)
                max_prob = probs[max_class]
                
                if max_prob > self.conf_threshold:
                    detection = Detection(
                        bbox=[float(x), float(y), float(x+win_w), float(y+win_h)],
                        confidence=max_prob,
                        class_id=self.text_prompts.index(max_class),
                        class_name=max_class
                    )
                    detections.append(detection)
        
        # NMS去除重叠框
        detections = self._nms(detections)
        
        return detections
    
    def _nms(self, detections: List[Detection]) -> List[Detection]:
        """非极大值抑制"""
        if not detections:
            return []
        
        # 按置信度排序
        detections = sorted(detections, key=lambda x: x.confidence, reverse=True)
        
        keep = []
        while detections:
            current = detections.pop(0)
            keep.append(current)
            
            # 移除与当前框IoU过高的框
            detections = [
                det for det in detections
                if self._compute_iou(current.bbox, det.bbox) < self.iou_threshold
            ]
        
        return keep
    
    @staticmethod
    def _compute_iou(box1: List[float], box2: List[float]) -> float:
        """计算两个框的IoU"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        
        # 计算交集
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i < x1_i or y2_i < y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # 计算并集
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def postprocess(self, model_output: Any, original_shape: tuple) -> List[Detection]:
        """CLIP的后处理在detect_with_sliding_window中实现"""
        return []
    
    def train(self, train_config: Dict[str, Any]) -> None:
        """CLIP不支持训练"""
        logger.error("CLIP模型不支持直接训练")
        raise NotImplementedError("CLIP模型不支持直接训练")
    
    def export(self, export_path: Union[str, Path], format: str = "onnx") -> None:
        """
        导出模型
        
        Args:
            export_path: 导出路径
            format: 导出格式
        """
        logger.info(f"导出CLIP模型为 {format} 格式")
        logger.warning("CLIP导出功能待完善")


if __name__ == "__main__":
    # 测试SAM检测器
    print("=== 测试SAM检测器 ===")
    sam_config = {
        'model_type': 'vit_b',
        'device': 'cpu',
    }
    
    try:
        sam_detector = SAMDetector(sam_config)
        print("SAM检测器创建成功")
    except Exception as e:
        print(f"SAM检测器创建失败: {e}")
    
    # 测试CLIP检测器
    print("\n=== 测试CLIP检测器 ===")
    clip_config = {
        'model_name': 'ViT-B/32',
        'text_prompts': ['a photo of a ship', 'a photo of a weld', 'a photo of a defect'],
        'device': 'cpu',
        'confidence_threshold': 0.5,
    }
    
    try:
        clip_detector = CLIPDetector(clip_config)
        print("CLIP检测器创建成功")
    except Exception as e:
        print(f"CLIP检测器创建失败: {e}")
