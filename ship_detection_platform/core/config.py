#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
配置管理模块
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional, Union
from dataclasses import dataclass, field, asdict


@dataclass
class ModelConfig:
    """模型配置"""
    name: str = "yolov8"
    version: str = "v8n"
    num_classes: int = 80
    input_size: tuple = (640, 640)
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    device: str = "cuda"
    pretrained: bool = True
    weights_path: Optional[str] = None
    custom_params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DatasetConfig:
    """数据集配置"""
    name: str = "ship_parts"
    data_root: str = "./datasets"
    train_path: str = "train"
    val_path: str = "val"
    test_path: str = "test"
    format: str = "coco"  # coco, yolo, voc
    classes: list = field(default_factory=list)
    image_size: tuple = (640, 640)
    augmentation: bool = True


@dataclass
class TrainingConfig:
    """训练配置"""
    epochs: int = 100
    batch_size: int = 16
    learning_rate: float = 0.001
    optimizer: str = "adam"
    scheduler: str = "cosine"
    warmup_epochs: int = 3
    weight_decay: float = 0.0005
    save_dir: str = "./runs/train"
    save_period: int = 10
    resume: bool = False
    checkpoint_path: Optional[str] = None
    distributed: bool = False
    num_workers: int = 8
    mixed_precision: bool = True


@dataclass
class InferenceConfig:
    """推理配置"""
    source: str = "image.jpg"  # image, video, camera, directory
    output_dir: str = "./runs/detect"
    save_images: bool = True
    save_labels: bool = True
    show_results: bool = True
    line_thickness: int = 2
    hide_labels: bool = False
    hide_conf: bool = False


@dataclass
class Config:
    """主配置类"""
    model: ModelConfig = field(default_factory=ModelConfig)
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    inference: InferenceConfig = field(default_factory=InferenceConfig)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def save(self, path: Union[str, Path]) -> None:
        """保存配置到文件"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(self.to_dict(), f, allow_unicode=True, default_flow_style=False)
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'Config':
        """从字典创建配置"""
        model_cfg = ModelConfig(**config_dict.get('model', {}))
        dataset_cfg = DatasetConfig(**config_dict.get('dataset', {}))
        training_cfg = TrainingConfig(**config_dict.get('training', {}))
        inference_cfg = InferenceConfig(**config_dict.get('inference', {}))
        
        return cls(
            model=model_cfg,
            dataset=dataset_cfg,
            training=training_cfg,
            inference=inference_cfg
        )
    
    @classmethod
    def from_file(cls, path: Union[str, Path]) -> 'Config':
        """从文件加载配置"""
        path = Path(path)
        
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            config_dict = yaml.safe_load(f)
        
        return cls.from_dict(config_dict)
    
    def update(self, **kwargs) -> None:
        """更新配置"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                if isinstance(value, dict):
                    # 更新子配置
                    sub_config = getattr(self, key)
                    for sub_key, sub_value in value.items():
                        if hasattr(sub_config, sub_key):
                            setattr(sub_config, sub_key, sub_value)
                else:
                    setattr(self, key, value)


def load_config(config_path: Optional[Union[str, Path]] = None, **kwargs) -> Config:
    """
    加载配置
    
    Args:
        config_path: 配置文件路径，如果为None则使用默认配置
        **kwargs: 额外的配置参数，用于覆盖文件中的配置
    
    Returns:
        Config对象
    """
    if config_path is not None:
        config = Config.from_file(config_path)
    else:
        config = Config()
    
    # 更新配置
    if kwargs:
        config.update(**kwargs)
    
    return config


def create_default_configs():
    """创建默认配置文件"""
    configs_dir = Path("configs")
    
    # YOLO配置
    yolo_config = Config(
        model=ModelConfig(
            name="yolov8",
            version="v8n",
            num_classes=10,
            input_size=(640, 640),
        ),
        dataset=DatasetConfig(
            name="ship_parts",
            classes=[
                "weld", "bolt", "plate", "crack", "defect",
                "person", "safety_helmet", "safety_vest", "gloves", "tools"
            ]
        ),
        training=TrainingConfig(
            epochs=100,
            batch_size=16,
        )
    )
    yolo_config.save(configs_dir / "yolo_default.yaml")
    
    # DINO配置
    dino_config = Config(
        model=ModelConfig(
            name="dino",
            version="dinox",
            num_classes=10,
            input_size=(800, 800),
        ),
        dataset=DatasetConfig(
            name="ship_parts",
            format="coco",
        ),
        training=TrainingConfig(
            epochs=50,
            batch_size=8,
            learning_rate=0.0001,
        )
    )
    dino_config.save(configs_dir / "dino_default.yaml")
    
    print(f"默认配置文件已创建在 {configs_dir}")


if __name__ == "__main__":
    # 测试配置
    config = Config()
    print("默认配置:")
    print(config.to_dict())
    
    # 创建默认配置文件
    create_default_configs()
