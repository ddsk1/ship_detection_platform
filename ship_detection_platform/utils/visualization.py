#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
可视化工具
"""

from typing import List, Tuple, Optional
from pathlib import Path
import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def draw_detections(
    image: np.ndarray,
    detections: List,
    class_names: Optional[List[str]] = None,
    colors: Optional[List[Tuple[int, int, int]]] = None,
    thickness: int = 2,
    font_scale: float = 0.5
) -> np.ndarray:
    """
    在图像上绘制检测框
    
    Args:
        image: 输入图像
        detections: 检测结果列表
        class_names: 类别名称列表
        colors: 颜色列表
        thickness: 线条粗细
        font_scale: 字体缩放
    
    Returns:
        绘制后的图像
    """
    result = image.copy()
    
    for det in detections:
        bbox = det.bbox if hasattr(det, 'bbox') else det['bbox']
        conf = det.confidence if hasattr(det, 'confidence') else det['confidence']
        cls_id = det.class_id if hasattr(det, 'class_id') else det['class_id']
        cls_name = det.class_name if hasattr(det, 'class_name') else det.get('class_name', str(cls_id))
        
        x1, y1, x2, y2 = [int(v) for v in bbox]
        
        # 选择颜色
        if colors and cls_id < len(colors):
            color = colors[cls_id]
        else:
            # 随机颜色
            np.random.seed(cls_id)
            color = tuple(np.random.randint(0, 255, 3).tolist())
        
        # 绘制边界框
        cv2.rectangle(result, (x1, y1), (x2, y2), color, thickness)
        
        # 绘制标签
        label = f"{cls_name} {conf:.2f}"
        (text_width, text_height), baseline = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
        )
        
        # 绘制标签背景
        cv2.rectangle(
            result,
            (x1, y1 - text_height - baseline - 5),
            (x1 + text_width, y1),
            color,
            -1
        )
        
        # 绘制文本
        cv2.putText(
            result,
            label,
            (x1, y1 - baseline - 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (255, 255, 255),
            thickness
        )
    
    return result


def create_detection_video(
    video_path: str,
    output_path: str,
    detector,
    show_fps: bool = True
) -> None:
    """
    创建检测视频
    
    Args:
        video_path: 输入视频路径
        output_path: 输出视频路径
        detector: 检测器对象
        show_fps: 是否显示FPS
    """
    cap = cv2.VideoCapture(video_path)
    
    # 获取视频属性
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # 创建视频写入器
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    import time
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # 检测
        start_time = time.time()
        detections = detector.detect(frame)
        inference_time = time.time() - start_time
        
        # 绘制
        result = draw_detections(frame, detections)
        
        # 添加FPS信息
        if show_fps:
            fps_text = f"FPS: {1/inference_time:.1f} | Frame: {frame_count}"
            cv2.putText(result, fps_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        out.write(result)
    
    cap.release()
    out.release()


def plot_detection_results(
    image: np.ndarray,
    detections: List,
    save_path: Optional[str] = None
) -> None:
    """
    使用matplotlib绘制检测结果
    
    Args:
        image: 输入图像 (BGR格式)
        detections: 检测结果
        save_path: 保存路径
    """
    # 转换为RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    fig, ax = plt.subplots(1, figsize=(12, 8))
    ax.imshow(image_rgb)
    
    for det in detections:
        bbox = det.bbox if hasattr(det, 'bbox') else det['bbox']
        conf = det.confidence if hasattr(det, 'confidence') else det['confidence']
        cls_name = det.class_name if hasattr(det, 'class_name') else det.get('class_name', 'object')
        
        x1, y1, x2, y2 = bbox
        width = x2 - x1
        height = y2 - y1
        
        # 创建矩形
        rect = patches.Rectangle(
            (x1, y1), width, height,
            linewidth=2, edgecolor='r', facecolor='none'
        )
        ax.add_patch(rect)
        
        # 添加标签
        label = f"{cls_name} {conf:.2f}"
        ax.text(x1, y1 - 5, label, color='white', fontsize=10,
                bbox=dict(boxstyle='round', facecolor='red', alpha=0.5))
    
    ax.axis('off')
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
    else:
        plt.show()
    
    plt.close()


def create_comparison_plot(
    images: List[np.ndarray],
    titles: List[str],
    save_path: Optional[str] = None
) -> None:
    """
    创建对比图
    
    Args:
        images: 图像列表
        titles: 标题列表
        save_path: 保存路径
    """
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(5*n, 5))
    
    if n == 1:
        axes = [axes]
    
    for ax, img, title in zip(axes, images, titles):
        # 转换为RGB
        if len(img.shape) == 3 and img.shape[2] == 3:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        else:
            img_rgb = img
        
        ax.imshow(img_rgb)
        ax.set_title(title)
        ax.axis('off')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
    else:
        plt.show()
    
    plt.close()
