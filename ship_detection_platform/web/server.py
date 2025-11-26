#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Web前端服务器
提供静态文件服务
"""

import sys
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import argparse

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


class CORSRequestHandler(SimpleHTTPRequestHandler):
    """支持CORS的请求处理器"""
    
    def end_headers(self):
        """添加CORS头"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()
    
    def do_OPTIONS(self):
        """处理OPTIONS请求"""
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{self.log_date_time_string()}] {format % args}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Web前端服务器')
    parser.add_argument('--host', type=str, default='localhost',
                       help='主机地址 (默认: localhost)')
    parser.add_argument('--port', type=int, default=8080,
                       help='端口号 (默认: 8080)')
    
    args = parser.parse_args()
    
    # 切换到web目录
    web_dir = Path(__file__).parent
    import os
    os.chdir(web_dir)
    
    # 创建服务器
    server_address = (args.host, args.port)
    httpd = HTTPServer(server_address, CORSRequestHandler)
    
    print("=" * 60)
    print("船舶组立目标检测平台 - Web前端")
    print("=" * 60)
    print(f"\n✓ 服务器启动成功！")
    print(f"\n访问地址: http://{args.host}:{args.port}")
    print(f"\n提示:")
    print(f"  1. 确保后端API服务已启动 (默认端口 8000)")
    print(f"  2. 确保WebSocket服务已启动 (默认端口 8001)")
    print(f"  3. 在浏览器中打开上面的地址")
    print(f"\n按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
        httpd.shutdown()


if __name__ == "__main__":
    main()
