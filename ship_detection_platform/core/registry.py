#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
模型和数据集注册器
用于管理和注册不同的模型和数据集实现
"""

from typing import Dict, Callable, Any, Optional
from functools import wraps


class Registry:
    """通用注册器"""
    
    def __init__(self, name: str):
        self.name = name
        self._registry: Dict[str, Any] = {}
    
    def register(self, name: Optional[str] = None) -> Callable:
        """
        注册装饰器
        
        Args:
            name: 注册名称，如果为None则使用类名或函数名
        
        Example:
            @registry.register("my_model")
            class MyModel:
                pass
        """
        def decorator(obj):
            obj_name = name if name is not None else obj.__name__
            
            # 允许同一个对象多次注册（不同名称）
            if obj_name in self._registry and self._registry[obj_name] is not obj:
                raise ValueError(f"{obj_name} 已在 {self.name} 中注册")
            
            self._registry[obj_name] = obj
            
            # 直接返回原对象，不包装
            return obj
        
        return decorator
    
    def get(self, name: str) -> Any:
        """
        获取注册的对象
        
        Args:
            name: 注册名称
        
        Returns:
            注册的对象
        """
        if name not in self._registry:
            raise KeyError(f"{name} 未在 {self.name} 中注册。可用的: {list(self._registry.keys())}")
        
        return self._registry[name]
    
    def list(self) -> list:
        """列出所有注册的名称"""
        return list(self._registry.keys())
    
    def contains(self, name: str) -> bool:
        """检查是否包含指定名称"""
        return name in self._registry
    
    def __contains__(self, name: str) -> bool:
        return self.contains(name)
    
    def __getitem__(self, name: str) -> Any:
        return self.get(name)
    
    def __repr__(self) -> str:
        return f"Registry(name={self.name}, items={list(self._registry.keys())})"


# 创建全局注册器实例
MODEL_REGISTRY = Registry("models")
DATASET_REGISTRY = Registry("datasets")
BACKBONE_REGISTRY = Registry("backbones")
LOSS_REGISTRY = Registry("losses")
OPTIMIZER_REGISTRY = Registry("optimizers")
SCHEDULER_REGISTRY = Registry("schedulers")
AUGMENTATION_REGISTRY = Registry("augmentations")


def register_model(name: Optional[str] = None):
    """注册模型"""
    return MODEL_REGISTRY.register(name)


def register_dataset(name: Optional[str] = None):
    """注册数据集"""
    return DATASET_REGISTRY.register(name)


def register_backbone(name: Optional[str] = None):
    """注册骨干网络"""
    return BACKBONE_REGISTRY.register(name)


def register_loss(name: Optional[str] = None):
    """注册损失函数"""
    return LOSS_REGISTRY.register(name)


def register_optimizer(name: Optional[str] = None):
    """注册优化器"""
    return OPTIMIZER_REGISTRY.register(name)


def register_scheduler(name: Optional[str] = None):
    """注册学习率调度器"""
    return SCHEDULER_REGISTRY.register(name)


def register_augmentation(name: Optional[str] = None):
    """注册数据增强"""
    return AUGMENTATION_REGISTRY.register(name)


# 示例：注册内置组件
@register_optimizer("adam")
def build_adam_optimizer(params, lr=0.001, **kwargs):
    """构建Adam优化器"""
    import torch.optim as optim
    return optim.Adam(params, lr=lr, **kwargs)


@register_optimizer("sgd")
def build_sgd_optimizer(params, lr=0.001, momentum=0.9, **kwargs):
    """构建SGD优化器"""
    import torch.optim as optim
    return optim.SGD(params, lr=lr, momentum=momentum, **kwargs)


@register_scheduler("cosine")
def build_cosine_scheduler(optimizer, T_max, **kwargs):
    """构建余弦退火调度器"""
    import torch.optim.lr_scheduler as lr_scheduler
    return lr_scheduler.CosineAnnealingLR(optimizer, T_max=T_max, **kwargs)


@register_scheduler("step")
def build_step_scheduler(optimizer, step_size=30, gamma=0.1, **kwargs):
    """构建步进调度器"""
    import torch.optim.lr_scheduler as lr_scheduler
    return lr_scheduler.StepLR(optimizer, step_size=step_size, gamma=gamma, **kwargs)


if __name__ == "__main__":
    # 测试注册器
    print("模型注册器:", MODEL_REGISTRY)
    print("数据集注册器:", DATASET_REGISTRY)
    print("优化器注册器:", OPTIMIZER_REGISTRY)
    print("可用优化器:", OPTIMIZER_REGISTRY.list())
