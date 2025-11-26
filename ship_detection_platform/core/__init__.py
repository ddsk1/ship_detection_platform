#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
核心模块
"""

from .config import Config, load_config
from .registry import MODEL_REGISTRY, DATASET_REGISTRY, register_model, register_dataset
from .logger import setup_logger, get_logger

__all__ = [
    'Config',
    'load_config',
    'MODEL_REGISTRY',
    'DATASET_REGISTRY',
    'register_model',
    'register_dataset',
    'setup_logger',
    'get_logger',
]
