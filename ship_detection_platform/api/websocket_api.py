#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
WebSocket API服务
支持实时视频流检测
"""

import sys
from pathlib import Path
import asyncio
import json
import base64
from typing import Set

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from core import setup_logger, get_logger
from models import YOLODetector

logger = get_logger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="船舶组立目标检测平台WebSocket API",
    description="支持实时视频流检测的WebSocket API",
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

# 全局变量
detector = None
active_connections: Set[WebSocket] = set()


class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """接受新连接"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"新连接建立，当前连接数: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """断开连接"""
        self.active_connections.discard(websocket)
        logger.info(f"连接断开，当前连接数: {len(self.active_connections)}")
    
    async def send_message(self, message: dict, websocket: WebSocket):
        """发送消息到指定连接"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
    
    async def broadcast(self, message: dict):
        """广播消息到所有连接"""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"广播失败: {e}")
                disconnected.add(connection)
        
        # 移除断开的连接
        self.active_connections -= disconnected


manager = ConnectionManager()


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
        "message": "船舶组立目标检测平台WebSocket API",
        "version": "1.0.0",
        "websocket_endpoint": "/ws/detect",
        "active_connections": len(manager.active_connections)
    }


@app.websocket("/ws/detect")
async def websocket_detect(websocket: WebSocket):
    """
    WebSocket检测端点
    接收视频帧，返回检测结果
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # 接收消息
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # 解析图像
            if 'frame' not in message:
                await manager.send_message({
                    'error': '缺少frame字段'
                }, websocket)
                continue
            
            # 解码Base64图像
            frame_data = message['frame']
            if ',' in frame_data:
                frame_data = frame_data.split(',')[1]
            
            try:
                image_data = base64.b64decode(frame_data)
                nparr = np.frombuffer(image_data, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if image is None:
                    await manager.send_message({
                        'error': '无效的图像数据'
                    }, websocket)
                    continue
                
                # 检测
                import time
                start_time = time.time()
                detections = detector.detect(image)
                inference_time = time.time() - start_time
                
                # 可视化
                result_img = detector.visualize(image, detections)
                
                # 编码结果图像
                _, buffer = cv2.imencode('.jpg', result_img)
                result_base64 = base64.b64encode(buffer).decode('utf-8')
                
                # 构建响应
                response = {
                    'success': True,
                    'frame_count': message.get('frame_count', 0),
                    'timestamp': message.get('timestamp', 0),
                    'objects': [det.to_dict() for det in detections],
                    'num_objects': len(detections),
                    'inference_time': inference_time,
                    'processed_frame': f'data:image/jpeg;base64,{result_base64}'
                }
                
                # 发送响应
                await manager.send_message(response, websocket)
            
            except Exception as e:
                logger.error(f"处理帧时出错: {e}")
                await manager.send_message({
                    'error': f'处理失败: {str(e)}'
                }, websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket连接正常断开")
    
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        manager.disconnect(websocket)


@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """
    WebSocket视频流端点
    支持持续的视频流处理
    """
    await manager.connect(websocket)
    
    frame_count = 0
    
    try:
        while True:
            # 接收二进制数据
            data = await websocket.receive_bytes()
            
            # 解码图像
            nparr = np.frombuffer(data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                continue
            
            frame_count += 1
            
            # 检测
            detections = detector.detect(image)
            
            # 构建响应
            response = {
                'frame_count': frame_count,
                'num_objects': len(detections),
                'objects': [
                    {
                        'class': det.class_name,
                        'confidence': det.confidence,
                        'bbox': det.bbox
                    }
                    for det in detections
                ]
            }
            
            # 发送响应
            await manager.send_message(response, websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"视频流连接断开，共处理 {frame_count} 帧")
    
    except Exception as e:
        logger.error(f"视频流处理错误: {e}")
        manager.disconnect(websocket)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='WebSocket API服务')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='主机地址')
    parser.add_argument('--port', type=int, default=8001, help='端口号')
    parser.add_argument('--reload', action='store_true', help='开发模式（自动重载）')
    
    args = parser.parse_args()
    
    # 设置日志
    setup_logger(level='INFO')
    
    logger.info(f"启动WebSocket API服务: ws://{args.host}:{args.port}")
    
    # 启动服务
    uvicorn.run(
        "websocket_api:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )


if __name__ == "__main__":
    main()
