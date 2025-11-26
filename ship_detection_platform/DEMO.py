#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
船舶组立目标检测平台 - 演示脚本
展示平台的主要功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║          船舶组立工业视觉目标检测平台 v1.0.0                   ║
║                                                                ║
║          Ship Assembly Detection Platform                      ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
""")

print("✨ 平台功能演示")
print("=" * 60)

def demo_model_registry():
    """演示模型注册系统"""
    print("\n【1】模型注册系统")
    print("-" * 60)
    
    from core import MODEL_REGISTRY
    
    print("✓ 已注册的模型:")
    for model_name in MODEL_REGISTRY.list():
        print(f"  • {model_name}")
    
    print(f"\n✓ 共注册 {len(MODEL_REGISTRY.list())} 个模型")

def demo_config_system():
    """演示配置系统"""
    print("\n【2】配置管理系统")
    print("-" * 60)
    
    from core import Config
    
    # 创建配置
    config = Config()
    print("✓ 默认配置已创建")
    
    # 显示部分配置
    print(f"\n配置信息:")
    print(f"  • 模型: {config.model.name} ({config.model.version})")
    print(f"  • 设备: {config.model.device}")
    print(f"  • 批量大小: {config.training.batch_size}")
    print(f"  • 训练轮数: {config.training.epochs}")

def demo_logger():
    """演示日志系统"""
    print("\n【3】日志系统")
    print("-" * 60)
    
    from core import setup_logger, get_logger
    
    # 设置日志
    setup_logger(level='INFO')
    logger = get_logger(__name__)
    
    print("✓ 日志系统已初始化")
    print("\n示例日志输出:")
    logger.info("这是一条信息日志")
    logger.warning("这是一条警告日志")
    logger.success("这是一条成功日志")

def demo_yolo_detector():
    """演示YOLO检测器"""
    print("\n【4】YOLO检测器")
    print("-" * 60)
    
    try:
        from models import YOLODetector
        
        config = {
            'version': 'yolov8n',
            'device': 'cpu',  # 使用CPU避免GPU依赖
            'confidence_threshold': 0.25,
        }
        
        detector = YOLODetector(config)
        print(f"✓ YOLO检测器已创建: {detector.model_version}")
        print(f"✓ 设备: {detector.device}")
        print(f"✓ 置信度阈值: {detector.conf_threshold}")
        
    except Exception as e:
        print(f"⚠️  YOLO检测器创建失败: {e}")
        print("   提示: 需要安装 ultralytics 包")

def demo_api_info():
    """展示API信息"""
    print("\n【5】API服务")
    print("-" * 60)
    
    print("REST API端点:")
    print("  • GET  /api/health          - 健康检查")
    print("  • GET  /api/models          - 获取模型列表")
    print("  • POST /api/detect          - 图像检测")
    print("  • POST /api/detect/base64   - Base64图像检测")
    print("  • POST /api/detect/visualize - 可视化检测")
    
    print("\nWebSocket端点:")
    print("  • WS   /ws/detect           - 实时检测")
    print("  • WS   /ws/stream           - 视频流检测")

def demo_web_interface():
    """展示Web界面信息"""
    print("\n【6】Web前端界面")
    print("-" * 60)
    
    print("功能模块:")
    print("  • 📷 图像检测  - 上传图像进行检测")
    print("  • 🎬 视频检测  - 处理视频文件")
    print("  • 📹 实时检测  - 摄像头实时检测")
    print("  • ⚙️  系统设置  - 配置API地址")
    
    print("\n支持的模型:")
    print("  • YOLOv8 (Nano/Small/Medium/Large)")
    print("  • YOLOv5")
    print("  • DINO/DINO-X")

def demo_quick_start():
    """展示快速开始命令"""
    print("\n【7】快速开始命令")
    print("-" * 60)
    
    print("启动服务:")
    print("  Windows: START_ALL.bat")
    print("  Linux:   ./START_ALL.sh")
    
    print("\n命令行检测:")
    print("  python scripts/detect.py \\")
    print("      --model yolov8 \\")
    print("      --weights yolov8n.pt \\")
    print("      --source image.jpg")
    
    print("\n模型训练:")
    print("  python scripts/train.py \\")
    print("      --model yolov8n \\")
    print("      --data configs/data_example.yaml \\")
    print("      --epochs 100")

def show_project_structure():
    """显示项目结构"""
    print("\n【8】项目结构")
    print("-" * 60)
    
    structure = """
ship_detection_platform/
├── core/          核心模块 (配置、注册器、日志)
├── models/        模型实现 (YOLO、DINO、SAM、CLIP)
├── data/          数据处理 (数据集、加载器、增强)
├── api/           API服务 (REST、WebSocket)
├── web/           Web前端 (HTML、CSS、JS)
├── scripts/       脚本工具 (训练、检测)
├── utils/         工具函数 (可视化、指标)
├── configs/       配置文件
├── docs/          文档
└── examples/      示例代码
    """
    print(structure)

def show_next_steps():
    """显示后续步骤"""
    print("\n【9】后续步骤")
    print("-" * 60)
    
    print("\n1️⃣  安装依赖:")
    print("   pip install -r requirements.txt")
    
    print("\n2️⃣  准备数据:")
    print("   • 将数据放在 datasets/ 目录")
    print("   • 支持YOLO、COCO、VOC格式")
    
    print("\n3️⃣  启动服务:")
    print("   • 双击 START_ALL.bat (Windows)")
    print("   • 运行 ./START_ALL.sh (Linux/Mac)")
    
    print("\n4️⃣  访问界面:")
    print("   • 打开浏览器访问 http://localhost:8080")
    
    print("\n5️⃣  开始检测:")
    print("   • 上传图像或启动摄像头")
    print("   • 查看检测结果")

def show_features():
    """显示核心特性"""
    print("\n【10】核心特性")
    print("-" * 60)
    
    features = [
        ("✅", "多模型支持", "YOLO、DINO、SAM、CLIP"),
        ("✅", "完整训练流程", "数据处理、训练、验证、导出"),
        ("✅", "多种推理方式", "图像、视频、实时流"),
        ("✅", "工业化部署", "REST API、WebSocket"),
        ("✅", "可视化界面", "现代化Web前端"),
        ("✅", "模块化设计", "易于扩展和维护"),
        ("✅", "配置驱动", "灵活的配置管理"),
        ("✅", "完善文档", "详细的使用指南"),
    ]
    
    for icon, title, desc in features:
        print(f"{icon} {title:15s} - {desc}")

def main():
    """主函数"""
    try:
        # 运行演示
        demo_model_registry()
        demo_config_system()
        demo_logger()
        demo_yolo_detector()
        demo_api_info()
        demo_web_interface()
        demo_quick_start()
        show_project_structure()
        show_features()
        show_next_steps()
        
        print("\n" + "=" * 60)
        print("🎉 演示完成！")
        print("=" * 60)
        
        print("\n📚 更多信息:")
        print("  • 项目总览: PROJECT_OVERVIEW.md")
        print("  • 快速开始: docs/QUICKSTART.md")
        print("  • Web指南: WEB_GUIDE.md")
        print("  • API文档: docs/API_USAGE.md")
        
        print("\n💡 提示: 运行 START_ALL.bat 启动完整系统\n")
        
    except KeyboardInterrupt:
        print("\n\n演示已中断")
    except Exception as e:
        print(f"\n❌ 演示出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
