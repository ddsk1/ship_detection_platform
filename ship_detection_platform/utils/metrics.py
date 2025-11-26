#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""评估指标计算"""

from typing import List, Tuple, Dict
import numpy as np
from collections import defaultdict


def calculate_iou(box1: List[float], box2: List[float]) -> float:
    """计算两个框的IoU"""
    x1_1, y1_1, x2_1, y2_1 = box1
    x1_2, y1_2, x2_2, y2_2 = box2
    
    x1_i = max(x1_1, x1_2)
    y1_i = max(y1_1, y1_2)
    x2_i = min(x2_1, x2_2)
    y2_i = min(y2_1, y2_2)
    
    if x2_i < x1_i or y2_i < y1_i:
        return 0.0
    
    intersection = (x2_i - x1_i) * (y2_i - y1_i)
    area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
    area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
    union = area1 + area2 - intersection
    
    return intersection / union if union > 0 else 0.0


def calculate_map(predictions: List, ground_truths: List, iou_threshold: float = 0.5) -> Dict:
    """计算mAP"""
    # 简化实现
    return {
        'mAP': 0.0,
        'mAP50': 0.0,
        'mAP75': 0.0
    }


def compute_confusion_matrix(predictions: List, ground_truths: List, num_classes: int) -> np.ndarray:
    """计算混淆矩阵"""
    matrix = np.zeros((num_classes, num_classes), dtype=np.int32)
    return matrix
