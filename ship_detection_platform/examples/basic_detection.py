#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
基础检测示例
演示如何使用不同模型进行目标检测
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import cv2
from models import YOLODetector, DINODetector, SAMDetector


def example_yolo_detection():
    """YOLO检测示例"""
    print("=" * 50)
    print("YOLO检测示例")
    print("=" * 50)
    
    # 创建检测器
    config = {
        'version': 'yolov8n',
        'device': 'cuda',
        'confidence_threshold': 0.25,
        'iou_threshold': 0.45,
    }
    
    detector = YOLODetector(config)
    
    # 检测图像（请替换为实际图像路径）
    image_path = "test_image.jpg"
    
    if Path(image_path).exists():
        detections = detector.detect(image_path)
        
        print(f"检测到 {len(detections)} 个对象:")
        for i, det in enumerate(detections, 1):
            print(f"  {i}. {det.class_name} - 置信度: {det.confidence:.2f} - 位置: {det.bbox}")
        
        # 可视化并保存
        image = cv2.imread(image_path)
        result_img = detector.visualize(image, detections)
        cv2.imwrite("yolo_result.jpg", result_img)
        print("结果已保存到 yolo_result.jpg")
    else:
        print(f"图像文件不存在: {image_path}")


def example_dino_detection():
    """DINO检测示例（云端API）"""
    print("\n" + "=" * 50)
    print("DINO检测示例")
    print("=" * 50)
    
    # 配置（需要API Token）
    config = {
        'model_type': 'dinox',
        'use_cloud_api': True,
        'api_token': 'YOUR_API_TOKEN',  # 替换为实际的API Token
        'prompts': ['weld', 'crack', 'defect', 'bolt'],
        'confidence_threshold': 0.3,
    }
    
    try:
        detector = DINODetector(config)
        
        image_path = "test_image.jpg"
        if Path(image_path).exists():
            detections = detector.detect(image_path)
            
            print(f"检测到 {len(detections)} 个对象:")
            for i, det in enumerate(detections, 1):
                print(f"  {i}. {det.class_name} - 置信度: {det.confidence:.2f}")
        else:
            print(f"图像文件不存在: {image_path}")
    
    except Exception as e:
        print(f"DINO检测失败: {e}")
        print("提示: 请设置正确的API Token")


def example_batch_detection():
    """批量检测示例"""
    print("\n" + "=" * 50)
    print("批量检测示例")
    print("=" * 50)
    
    detector = YOLODetector({'version': 'yolov8n', 'device': 'cpu'})
    
    # 获取所有图像（请替换为实际目录）
    image_dir = Path("images")
    if image_dir.exists():
        images = list(image_dir.glob("*.jpg"))
        
        print(f"找到 {len(images)} 张图像")
        
        for image_path in images[:5]:  # 只处理前5张
            detections = detector.detect(str(image_path))
            print(f"{image_path.name}: 检测到 {len(detections)} 个对象")
    else:
        print(f"目录不存在: {image_dir}")


def example_video_detection():
    """视频检测示例"""
    print("\n" + "=" * 50)
    print("视频检测示例")
    print("=" * 50)
    
    detector = YOLODetector({'version': 'yolov8n', 'device': 'cuda'})
    
    video_path = "test_video.mp4"
    
    if Path(video_path).exists():
        cap = cv2.VideoCapture(video_path)
        
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # 每10帧检测一次
            if frame_count % 10 == 0:
                detections = detector.detect(frame)
                print(f"帧 {frame_count}: 检测到 {len(detections)} 个对象")
            
            # 只处理前100帧
            if frame_count >= 100:
                break
        
        cap.release()
        print(f"处理完成，共 {frame_count} 帧")
    else:
        print(f"视频文件不存在: {video_path}")


def main():
    """主函数"""
    print("船舶组立目标检测平台 - 基础示例")
    print()
    
    # 1. YOLO检测
    example_yolo_detection()
    
    # 2. DINO检测（需要API Token）
    # example_dino_detection()
    
    # 3. 批量检测
    # example_batch_detection()
    
    # 4. 视频检测
    # example_video_detection()
    
    print("\n所有示例完成!")


if __name__ == "__main__":
    main()
