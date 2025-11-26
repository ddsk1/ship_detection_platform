#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
REST API服务
基于FastAPI实现
"""

import sys
from pathlib import Path
import io
import base64
from typing import List, Optional

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import uvicorn
import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from core import setup_logger, get_logger
from models import YOLODetector, DINODetector

logger = get_logger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="船舶组立目标检测平台API",
    description="支持YOLO、DINO等多种检测模型的REST API",
    version="1.0.0"
)

# 添加CORS支持
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局检测器
detector = None


class DetectionResult(BaseModel):
    """检测结果模型"""
    bbox: List[float]
    confidence: float
    class_id: int
    class_name: str


class DetectionResponse(BaseModel):
    """检测响应模型"""
    success: bool
    message: str
    detections: List[DetectionResult]
    image_size: tuple
    inference_time: float


@app.on_event("startup")
async def startup_event():
    """启动时初始化"""
    global detector
    
    logger.info("初始化检测器...")
    
    # 默认使用YOLOv8
    config = {
        'version': 'yolov8n',
        'device': 'cuda',
        'confidence_threshold': 0.25,
        'iou_threshold': 0.45,
    }
    
    detector = YOLODetector(config)
    logger.info("检测器初始化完成")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "船舶组立目标检测平台API",
        "version": "1.0.0",
        "endpoints": {
            "detect": "/api/detect",
            "detect_base64": "/api/detect/base64",
            "models": "/api/models",
            "health": "/api/health"
        }
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "detector_loaded": detector is not None
    }


@app.get("/api/models")
async def list_models():
    """列出支持的模型"""
    return {
        "models": [
            "yolov8n", "yolov8s", "yolov8m", "yolov8l", "yolov8x",
            "yolov5n", "yolov5s", "yolov5m", "yolov5l", "yolov5x",
            "dino", "dinox"
        ]
    }


@app.post("/api/detect", response_model=DetectionResponse)
async def detect_image(
    file: UploadFile = File(...),
    conf_threshold: float = Query(0.25, ge=0.0, le=1.0),
    iou_threshold: float = Query(0.45, ge=0.0, le=1.0)
):
    """
    检测上传的图像
    
    Args:
        file: 上传的图像文件
        conf_threshold: 置信度阈值
        iou_threshold: IOU阈值
    
    Returns:
        检测结果
    """
    try:
        # 读取图像
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="无效的图像文件")
        
        # 更新阈值
        detector.conf_threshold = conf_threshold
        detector.iou_threshold = iou_threshold
        
        # 检测
        import time
        start_time = time.time()
        detections = detector.detect(image)
        inference_time = time.time() - start_time
        
        # 构建响应
        detection_results = [
            DetectionResult(
                bbox=det.bbox,
                confidence=det.confidence,
                class_id=det.class_id,
                class_name=det.class_name
            )
            for det in detections
        ]
        
        return DetectionResponse(
            success=True,
            message=f"检测完成，找到 {len(detections)} 个对象",
            detections=detection_results,
            image_size=image.shape[:2],
            inference_time=inference_time
        )
    
    except Exception as e:
        logger.error(f"检测失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/detect/base64")
async def detect_base64_image(
    image_base64: str,
    conf_threshold: float = Query(0.25, ge=0.0, le=1.0),
    iou_threshold: float = Query(0.45, ge=0.0, le=1.0)
):
    """
    检测Base64编码的图像
    
    Args:
        image_base64: Base64编码的图像
        conf_threshold: 置信度阈值
        iou_threshold: IOU阈值
    
    Returns:
        检测结果
    """
    try:
        # 解码Base64
        if ',' in image_base64:
            image_base64 = image_base64.split(',')[1]
        
        image_data = base64.b64decode(image_base64)
        nparr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="无效的图像数据")
        
        # 更新阈值
        detector.conf_threshold = conf_threshold
        detector.iou_threshold = iou_threshold
        
        # 检测
        import time
        start_time = time.time()
        detections = detector.detect(image)
        inference_time = time.time() - start_time
        
        # 可视化
        result_img = detector.visualize(image, detections)
        
        # 编码为Base64
        _, buffer = cv2.imencode('.jpg', result_img)
        result_base64 = base64.b64encode(buffer).decode('utf-8')
        
        # 构建响应
        detection_results = [det.to_dict() for det in detections]
        
        return {
            "success": True,
            "message": f"检测完成，找到 {len(detections)} 个对象",
            "detections": detection_results,
            "image_size": image.shape[:2],
            "inference_time": inference_time,
            "result_image": f"data:image/jpeg;base64,{result_base64}"
        }
    
    except Exception as e:
        logger.error(f"检测失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/detect/visualize")
async def detect_and_visualize(
    file: UploadFile = File(...),
    conf_threshold: float = Query(0.25, ge=0.0, le=1.0),
    iou_threshold: float = Query(0.45, ge=0.0, le=1.0)
):
    """
    检测图像并返回可视化结果
    
    Args:
        file: 上传的图像文件
        conf_threshold: 置信度阈值
        iou_threshold: IOU阈值
    
    Returns:
        可视化的图像
    """
    try:
        # 读取图像
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="无效的图像文件")
        
        # 更新阈值
        detector.conf_threshold = conf_threshold
        detector.iou_threshold = iou_threshold
        
        # 检测
        detections = detector.detect(image)
        
        # 可视化
        result_img = detector.visualize(image, detections)
        
        # 编码为JPEG
        _, buffer = cv2.imencode('.jpg', result_img)
        
        return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/jpeg")
    
    except Exception as e:
        logger.error(f"检测失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='REST API服务')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='主机地址')
    parser.add_argument('--port', type=int, default=8000, help='端口号')
    parser.add_argument('--reload', action='store_true', help='开发模式（自动重载）')
    
    args = parser.parse_args()
    
    # 设置日志
    setup_logger(level='INFO')
    
    logger.info(f"启动REST API服务: http://{args.host}:{args.port}")
    
    # 启动服务
    uvicorn.run(
        "rest_api:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )


if __name__ == "__main__":
    main()
