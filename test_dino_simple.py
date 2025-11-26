#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简单测试 DINO-X API"""

from dds_cloudapi_sdk import Config, Client, TextPrompt
from dds_cloudapi_sdk.tasks.dinox import DinoxTask

IMAGE_PATH = r"D:\pic\微信图片_20251017134236.jpg"
API_TOKEN = "a375bd33c546361532a3ad038f08876c"

# 提示词
prompts = [
    "crack",
    "pothole",
    "rutting",
    "depression",
]

print("Testing DINO-X API...")
print(f"Image: {IMAGE_PATH}")
print(f"Prompts: {prompts}")
print("-" * 50)

try:
    # 初始化
    config = Config(API_TOKEN)
    client = Client(config)
    
    # 创建任务
    task = DinoxTask(
        image_path=IMAGE_PATH,
        prompts=[TextPrompt(text=p) for p in prompts],
    )
    
    print("Running detection...")
    client.run_task(task)
    
    # 获取结果
    result = task.result
    
    if result and hasattr(result, 'objects'):
        print(f"\nDetected {len(result.objects)} objects:")
        for i, obj in enumerate(result.objects, 1):
            print(f"  {i}. {obj.category} - score: {obj.score:.2%} - bbox: {obj.bbox}")
    else:
        print("No objects detected")
    
    print("\nTest completed!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
