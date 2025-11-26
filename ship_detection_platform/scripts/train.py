#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
训练脚本
支持多种模型的训练
"""

import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core import Config, load_config, MODEL_REGISTRY, setup_logger, get_logger
from models import YOLODetector, DINODetector

logger = get_logger(__name__)


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='训练目标检测模型')
    
    # 基本参数
    parser.add_argument('--model', type=str, default='yolov8',
                        help='模型名称 (yolov8, yolov5, dino, etc.)')
    parser.add_argument('--config', type=str, default=None,
                        help='配置文件路径')
    
    # 数据参数
    parser.add_argument('--data', type=str, required=True,
                        help='数据集配置文件路径 (YAML格式)')
    parser.add_argument('--data-root', type=str, default='./datasets',
                        help='数据集根目录')
    
    # 训练参数
    parser.add_argument('--epochs', type=int, default=100,
                        help='训练轮数')
    parser.add_argument('--batch-size', type=int, default=16,
                        help='批量大小')
    parser.add_argument('--img-size', type=int, default=640,
                        help='输入图像尺寸')
    parser.add_argument('--lr', type=float, default=0.01,
                        help='学习率')
    parser.add_argument('--weight-decay', type=float, default=0.0005,
                        help='权重衰减')
    parser.add_argument('--warmup-epochs', type=int, default=3,
                        help='预热轮数')
    
    # 模型参数
    parser.add_argument('--weights', type=str, default=None,
                        help='预训练权重路径')
    parser.add_argument('--pretrained', action='store_true',
                        help='使用预训练模型')
    parser.add_argument('--resume', type=str, default=None,
                        help='恢复训练的检查点路径')
    
    # 输出参数
    parser.add_argument('--project', type=str, default='runs/train',
                        help='项目输出目录')
    parser.add_argument('--name', type=str, default='exp',
                        help='实验名称')
    parser.add_argument('--exist-ok', action='store_true',
                        help='如果输出目录存在则继续')
    
    # 设备参数
    parser.add_argument('--device', type=str, default='cuda',
                        help='设备 (cuda/cpu)')
    parser.add_argument('--workers', type=int, default=8,
                        help='数据加载工作进程数')
    
    # 其他参数
    parser.add_argument('--optimizer', type=str, default='auto',
                        help='优化器 (adam, sgd, auto)')
    parser.add_argument('--augment', action='store_true', default=True,
                        help='使用数据增强')
    parser.add_argument('--verbose', action='store_true',
                        help='详细输出')
    
    args = parser.parse_args()
    return args


def train_yolo(args):
    """训练YOLO模型"""
    logger.info("=" * 50)
    logger.info("开始训练YOLO模型")
    logger.info("=" * 50)
    
    # 创建模型配置
    model_config = {
        'version': args.model,
        'device': args.device,
        'weights_path': args.weights,
    }
    
    # 创建检测器
    detector = YOLODetector(model_config)
    
    # 训练配置
    train_config = {
        'data_yaml': args.data,
        'epochs': args.epochs,
        'batch_size': args.batch_size,
        'img_size': args.img_size,
        'project': args.project,
        'name': args.name,
        'exist_ok': args.exist_ok,
        'pretrained': args.pretrained,
        'optimizer': args.optimizer,
        'lr0': args.lr,
        'weight_decay': args.weight_decay,
        'warmup_epochs': args.warmup_epochs,
        'augment': args.augment,
    }
    
    # 恢复训练
    if args.resume:
        logger.info(f"从检查点恢复训练: {args.resume}")
        detector.load_model(args.resume)
    
    # 开始训练
    results = detector.train(train_config)
    
    logger.info("=" * 50)
    logger.info("训练完成！")
    logger.info("=" * 50)
    
    return results


def train_dino(args):
    """训练DINO模型"""
    logger.info("=" * 50)
    logger.info("开始训练DINO模型")
    logger.info("=" * 50)
    
    logger.warning("DINO训练功能正在开发中...")
    logger.info("建议使用官方DINO训练代码或云端API进行训练")
    
    return None


def main():
    """主函数"""
    args = parse_args()
    
    # 设置日志
    log_dir = Path(args.project) / args.name / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    setup_logger(log_file=log_dir / 'train.log', level='INFO')
    
    # 打印配置
    logger.info("训练配置:")
    for key, value in vars(args).items():
        logger.info(f"  {key}: {value}")
    
    # 根据模型类型选择训练函数
    if 'yolo' in args.model.lower():
        results = train_yolo(args)
    elif 'dino' in args.model.lower():
        results = train_dino(args)
    else:
        logger.error(f"不支持的模型: {args.model}")
        logger.info(f"支持的模型: {MODEL_REGISTRY.list()}")
        sys.exit(1)
    
    logger.info("训练流程结束")


if __name__ == "__main__":
    main()
