#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
YOLO视频处理测试脚本 - 连接WebSocket，发送视频帧并显示处理结果
"""

import cv2
import base64
import json
import time
import threading
import argparse
import websocket
import numpy as np
from pathlib import Path
import os
import sys

# 全局变量
ws_client = None
ws_connected = False
latest_result = None
stop_processing = False
frame_count = 0

def on_ws_message(ws, message):
    """WebSocket收到消息的回调"""
    global latest_result
    try:
        # 解析JSON消息
        result = json.loads(message)
        latest_result = result
        print(f"收到处理结果: 检测到 {len(result.get('objects', []))} 个对象")
    except Exception as e:
        print(f"解析消息出错: {str(e)}")

def on_ws_error(ws, error):
    """WebSocket错误回调"""
    print(f"WebSocket错误: {str(error)}")

def on_ws_close(ws, close_status_code, close_msg):
    """WebSocket连接关闭回调"""
    global ws_connected
    ws_connected = False
    print(f"WebSocket连接关闭: {close_status_code} - {close_msg}")

def on_ws_open(ws):
    """WebSocket连接建立回调"""
    global ws_connected
    ws_connected = True
    print("WebSocket连接已建立")

def connect_websocket(endpoint):
    """连接到WebSocket服务器"""
    global ws_client, ws_connected
    
    if ws_client is not None:
        try:
            ws_client.close()
        except:
            pass
    
    print(f"连接到WebSocket: {endpoint}")
    ws_client = websocket.WebSocketApp(
        endpoint,
        on_open=on_ws_open,
        on_message=on_ws_message,
        on_error=on_ws_error,
        on_close=on_ws_close
    )
    
    # 在后台线程运行WebSocket连接
    ws_thread = threading.Thread(target=ws_client.run_forever)
    ws_thread.daemon = True
    ws_thread.start()
    
    # 等待连接建立
    start_time = time.time()
    while time.time() - start_time < 5:
        if ws_connected:
            return True
        time.sleep(0.1)
    
    print("WebSocket连接超时")
    return False

def send_frame_to_websocket(frame):
    """将视频帧发送到WebSocket服务器"""
    global ws_client, frame_count
    
    if ws_client is None or not ws_connected:
        print("WebSocket未连接")
        return False
    
    try:
        # 将帧转换为JPEG格式
        _, buffer = cv2.imencode('.jpg', frame)
        
        # 转换为base64
        base64_frame = base64.b64encode(buffer).decode('utf-8')
        
        # 构建消息
        frame_count += 1
        message = {
            "frame": f"data:image/jpeg;base64,{base64_frame}",
            "frame_count": frame_count,
            "timestamp": int(time.time() * 1000)
        }
        
        # 发送消息
        ws_client.send(json.dumps(message))
        return True
    except Exception as e:
        print(f"发送帧时出错: {str(e)}")
        return False

def process_video(video_path, endpoint):
    """处理视频文件"""
    global latest_result, stop_processing
    
    # 打开视频文件
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"无法打开视频: {video_path}")
        return
    
    # 获取视频信息
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"视频信息: {width}x{height}, {fps} FPS")
    
    # 创建结果窗口
    cv2.namedWindow('原始视频', cv2.WINDOW_NORMAL)
    cv2.namedWindow('YOLO处理结果', cv2.WINDOW_NORMAL)
    
    cv2.resizeWindow('原始视频', width // 2, height // 2)
    cv2.resizeWindow('YOLO处理结果', width // 2, height // 2)
    
    # 处理主循环
    frame_time = 1.0 / fps
    last_result_time = 0
    
    while not stop_processing:
        start_time = time.time()
        
        # 读取视频帧
        ret, frame = cap.read()
        if not ret:
            print("视频结束")
            break
        
        # 显示原始视频
        cv2.imshow('原始视频', frame)
        
        # 发送帧到WebSocket
        send_frame_to_websocket(frame)
        
        # 显示最新的YOLO处理结果（如果有）
        if latest_result and time.time() - last_result_time > 0.1:  # 限制更新频率
            last_result_time = time.time()
            
            if 'processed_frame' in latest_result:
                # 解码处理后的帧
                try:
                    processed_frame_base64 = latest_result['processed_frame']
                    if processed_frame_base64.startswith('data:image'):
                        processed_frame_base64 = processed_frame_base64.split(',', 1)[1]
                    
                    img_data = base64.b64decode(processed_frame_base64)
                    nparr = np.frombuffer(img_data, np.uint8)
                    processed_frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    
                    if processed_frame is not None:
                        cv2.imshow('YOLO处理结果', processed_frame)
                except Exception as e:
                    print(f"解码处理帧出错: {str(e)}")
            
            # 也可以从检测结果中读取并显示在原始视频上
            elif 'objects' in latest_result:
                display_frame = frame.copy()
                for obj in latest_result['objects']:
                    if 'bbox' in obj:
                        x1, y1, x2, y2 = obj['bbox']
                        cls_name = obj.get('class', 'unknown')
                        conf = obj.get('confidence', 0)
                        
                        # 确定颜色（根据风险等级）
                        if obj.get('risk_level') == 'high':
                            color = (0, 0, 255)  # 红色
                        else:
                            color = (0, 255, 0)  # 绿色
                        
                        # 绘制边界框
                        cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, 2)
                        
                        # 添加标签文本
                        label = f"{cls_name} {conf:.2f}"
                        cv2.putText(display_frame, label, (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                cv2.imshow('YOLO处理结果', display_frame)
        
        # 处理键盘事件
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC键退出
            break
        
        # 控制帧率
        elapsed = time.time() - start_time
        if elapsed < frame_time:
            time.sleep(frame_time - elapsed)
    
    # 清理资源
    cap.release()
    cv2.destroyAllWindows()
    
    if ws_client:
        ws_client.close()

def process_camera(camera_index, endpoint):
    """处理摄像头输入"""
    global latest_result, stop_processing
    
    # 打开摄像头
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"无法打开摄像头 {camera_index}")
        return
    
    # 设置摄像头分辨率
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # 创建结果窗口
    cv2.namedWindow('摄像头输入', cv2.WINDOW_NORMAL)
    cv2.namedWindow('YOLO处理结果', cv2.WINDOW_NORMAL)
    
    # 处理主循环
    last_result_time = 0
    
    while not stop_processing:
        start_time = time.time()
        
        # 读取摄像头帧
        ret, frame = cap.read()
        if not ret:
            print("无法读取摄像头")
            break
        
        # 显示原始视频
        cv2.imshow('摄像头输入', frame)
        
        # 发送帧到WebSocket
        send_frame_to_websocket(frame)
        
        # 显示最新的YOLO处理结果（如果有）
        if latest_result and time.time() - last_result_time > 0.1:  # 限制更新频率
            last_result_time = time.time()
            
            if 'processed_frame' in latest_result:
                # 解码处理后的帧
                try:
                    processed_frame_base64 = latest_result['processed_frame']
                    if processed_frame_base64.startswith('data:image'):
                        processed_frame_base64 = processed_frame_base64.split(',', 1)[1]
                    
                    img_data = base64.b64decode(processed_frame_base64)
                    nparr = np.frombuffer(img_data, np.uint8)
                    processed_frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    
                    if processed_frame is not None:
                        cv2.imshow('YOLO处理结果', processed_frame)
                except Exception as e:
                    print(f"解码处理帧出错: {str(e)}")
            
            # 也可以从检测结果中读取并显示在原始视频上
            elif 'objects' in latest_result:
                display_frame = frame.copy()
                for obj in latest_result['objects']:
                    if 'bbox' in obj:
                        x1, y1, x2, y2 = obj['bbox']
                        cls_name = obj.get('class', 'unknown')
                        conf = obj.get('confidence', 0)
                        
                        # 确定颜色（根据风险等级）
                        if obj.get('risk_level') == 'high':
                            color = (0, 0, 255)  # 红色
                        else:
                            color = (0, 255, 0)  # 绿色
                        
                        # 绘制边界框
                        cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, 2)
                        
                        # 添加标签文本
                        label = f"{cls_name} {conf:.2f}"
                        cv2.putText(display_frame, label, (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                cv2.imshow('YOLO处理结果', display_frame)
        
        # 处理键盘事件
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC键退出
            break
        
        # 控制帧率
        elapsed = time.time() - start_time
        if elapsed < 0.033:  # 约30FPS
            time.sleep(0.033 - elapsed)
    
    # 清理资源
    cap.release()
    cv2.destroyAllWindows()
    
    if ws_client:
        ws_client.close()

def find_video_file():
    """在当前目录及其子目录中寻找第一个视频文件"""
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv']
    
    # 首先检查当前目录
    for ext in video_extensions:
        video_files = list(Path('.').glob(f'*{ext}'))
        if video_files:
            return str(video_files[0])
    
    # 然后检查上级目录
    for ext in video_extensions:
        video_files = list(Path('..').glob(f'*{ext}'))
        if video_files:
            return str(video_files[0])
    
    # 然后检查子目录
    for ext in video_extensions:
        video_files = list(Path('.').glob(f'**/*{ext}'))
        if video_files:
            return str(video_files[0])
    
    return None

def main():
    """主函数"""
    global stop_processing
    
    parser = argparse.ArgumentParser(description='YOLO视频处理测试')
    parser.add_argument('--endpoint', type=str, default='ws://localhost:8001/ws/ezviz-stream',
                        help='WebSocket服务器端点')
    parser.add_argument('--video', type=str, default=None,
                        help='视频文件路径，不指定时使用摄像头或自动查找')
    parser.add_argument('--camera', type=int, default=0,
                        help='摄像头索引，默认为0')
    
    args = parser.parse_args()
    
    # 连接WebSocket
    if not connect_websocket(args.endpoint):
        print("无法连接到WebSocket服务器，退出")
        return 1
    
    try:
        # 如果指定了视频文件
        if args.video:
            if os.path.exists(args.video):
                process_video(args.video, args.endpoint)
            else:
                print(f"视频文件不存在: {args.video}")
                return 1
        else:
            # 尝试查找视频文件
            video_file = find_video_file()
            if video_file:
                print(f"找到视频文件: {video_file}")
                process_video(video_file, args.endpoint)
            else:
                # 如果没有找到视频文件，使用摄像头
                print(f"未找到视频文件，使用摄像头 {args.camera}")
                process_camera(args.camera, args.endpoint)
    
    except KeyboardInterrupt:
        print("用户中断")
    except Exception as e:
        print(f"处理时出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        stop_processing = True
        if ws_client:
            ws_client.close()
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 