#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
检测脚本
支持图像、视频、摄像头检测
"""

import sys
import argparse
from pathlib import Path
import cv2
import time

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core import setup_logger, get_logger, MODEL_REGISTRY
from models import YOLODetector, DINODetector, SAMDetector, CLIPDetector

logger = get_logger(__name__)


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='目标检测推理')
    
    # 模型参数
    parser.add_argument('--model', type=str, default='yolov8',
                        help='模型名称 (yolov8, yolov5, dino, sam, clip)')
    parser.add_argument('--weights', type=str, required=True,
                        help='模型权重路径')
    parser.add_argument('--device', type=str, default='cuda',
                        help='设备 (cuda/cpu)')
    
    # 输入参数
    parser.add_argument('--source', type=str, required=True,
                        help='输入源 (图像路径/视频路径/摄像头索引/目录)')
    parser.add_argument('--img-size', type=int, default=640,
                        help='推理图像尺寸')
    
    # 输出参数
    parser.add_argument('--output', type=str, default='runs/detect',
                        help='输出目录')
    parser.add_argument('--save-img', action='store_true', default=True,
                        help='保存结果图像')
    parser.add_argument('--save-txt', action='store_true',
                        help='保存结果标注文件')
    parser.add_argument('--show', action='store_true',
                        help='显示结果')
    parser.add_argument('--hide-labels', action='store_true',
                        help='隐藏标签')
    parser.add_argument('--hide-conf', action='store_true',
                        help='隐藏置信度')
    
    # 检测参数
    parser.add_argument('--conf', type=float, default=0.25,
                        help='置信度阈值')
    parser.add_argument('--iou', type=float, default=0.45,
                        help='NMS IOU阈值')
    parser.add_argument('--classes', nargs='+', type=int, default=None,
                        help='过滤类别')
    parser.add_argument('--line-thickness', type=int, default=2,
                        help='边界框线条粗细')
    
    # 特殊参数
    parser.add_argument('--api-token', type=str, default=None,
                        help='DINO云端API Token')
    parser.add_argument('--prompts', nargs='+', type=str, default=None,
                        help='DINO/CLIP文本提示')
    
    args = parser.parse_args()
    return args


def create_detector(args):
    """创建检测器"""
    model_name = args.model.lower()
    
    # 基础配置
    config = {
        'device': args.device,
        'confidence_threshold': args.conf,
        'iou_threshold': args.iou,
        'input_size': (args.img_size, args.img_size),
    }
    
    # 根据模型类型创建检测器
    if 'yolo' in model_name:
        config['version'] = args.model
        detector = YOLODetector(config)
        if args.weights:
            detector.load_model(args.weights)
    
    elif 'dino' in model_name:
        config['model_type'] = args.model
        config['use_cloud_api'] = args.api_token is not None
        config['api_token'] = args.api_token
        config['prompts'] = args.prompts or []
        detector = DINODetector(config)
        if args.weights and not config['use_cloud_api']:
            detector.load_model(args.weights)
    
    elif model_name == 'sam':
        config['model_type'] = 'vit_h'
        config['checkpoint_path'] = args.weights
        detector = SAMDetector(config)
    
    elif model_name == 'clip':
        config['model_name'] = 'ViT-B/32'
        config['text_prompts'] = args.prompts or []
        detector = CLIPDetector(config)
    
    else:
        raise ValueError(f"不支持的模型: {model_name}")
    
    return detector


def detect_image(detector, image_path, args):
    """检测单张图像"""
    logger.info(f"处理图像: {image_path}")
    
    # 读取图像
    image = cv2.imread(str(image_path))
    if image is None:
        logger.error(f"无法读取图像: {image_path}")
        return
    
    # 检测
    start_time = time.time()
    detections = detector.detect(image)
    inference_time = time.time() - start_time
    
    logger.info(f"检测到 {len(detections)} 个对象，耗时: {inference_time:.3f}s")
    
    # 可视化
    if args.save_img or args.show:
        result_img = detector.visualize(
            image,
            detections,
            show_conf=not args.hide_conf,
            line_thickness=args.line_thickness
        )
        
        # 保存
        if args.save_img:
            output_path = Path(args.output) / Path(image_path).name
            output_path.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(output_path), result_img)
            logger.info(f"结果已保存: {output_path}")
        
        # 显示
        if args.show:
            cv2.imshow('Detection Result', result_img)
            cv2.waitKey(0)
    
    # 保存标注
    if args.save_txt:
        detector.save_results(image, detections, Path(args.output) / Path(image_path).name)
    
    return detections


def detect_video(detector, video_path, args):
    """检测视频"""
    logger.info(f"处理视频: {video_path}")
    
    # 打开视频
    if video_path.isdigit():
        cap = cv2.VideoCapture(int(video_path))
    else:
        cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        logger.error(f"无法打开视频: {video_path}")
        return
    
    # 获取视频信息
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    logger.info(f"视频信息: {width}x{height} @ {fps}fps, 共{total_frames}帧")
    
    # 创建视频写入器
    output_video = None
    if args.save_img:
        output_path = Path(args.output) / f"{Path(video_path).stem}_result.mp4"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        output_video = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    
    frame_count = 0
    total_time = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # 检测
            start_time = time.time()
            detections = detector.detect(frame)
            inference_time = time.time() - start_time
            total_time += inference_time
            
            # 可视化
            result_frame = detector.visualize(
                frame,
                detections,
                show_conf=not args.hide_conf,
                line_thickness=args.line_thickness
            )
            
            # 添加FPS信息
            fps_text = f"FPS: {1/inference_time:.1f} | Objects: {len(detections)}"
            cv2.putText(result_frame, fps_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # 保存
            if output_video:
                output_video.write(result_frame)
            
            # 显示
            if args.show:
                cv2.imshow('Detection Result', result_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            if frame_count % 30 == 0:
                logger.info(f"已处理 {frame_count}/{total_frames} 帧")
    
    finally:
        cap.release()
        if output_video:
            output_video.release()
        cv2.destroyAllWindows()
    
    avg_fps = frame_count / total_time if total_time > 0 else 0
    logger.info(f"处理完成: {frame_count} 帧, 平均FPS: {avg_fps:.2f}")


def main():
    """主函数"""
    args = parse_args()
    
    # 设置日志
    setup_logger(level='INFO')
    
    # 打印配置
    logger.info("检测配置:")
    for key, value in vars(args).items():
        logger.info(f"  {key}: {value}")
    
    # 创建检测器
    logger.info(f"创建检测器: {args.model}")
    detector = create_detector(args)
    
    # 判断输入类型
    source = Path(args.source)
    
    if source.is_file():
        # 单个文件
        suffix = source.suffix.lower()
        if suffix in ['.jpg', '.jpeg', '.png', '.bmp', '.webp']:
            # 图像
            detect_image(detector, source, args)
        elif suffix in ['.mp4', '.avi', '.mov', '.mkv']:
            # 视频
            detect_video(detector, source, args)
        else:
            logger.error(f"不支持的文件类型: {suffix}")
    
    elif source.is_dir():
        # 目录
        image_files = []
        for ext in ['.jpg', '.jpeg', '.png', '.bmp', '.webp']:
            image_files.extend(source.glob(f'*{ext}'))
        
        logger.info(f"找到 {len(image_files)} 张图像")
        for image_file in image_files:
            detect_image(detector, image_file, args)
    
    elif args.source.isdigit():
        # 摄像头
        detect_video(detector, args.source, args)
    
    else:
        logger.error(f"无效的输入源: {args.source}")
    
    logger.info("检测完成")


if __name__ == "__main__":
    main()
