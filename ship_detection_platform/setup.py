#!/usr/bin/env python
# -*- coding: utf-8 -*-

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("requirements.txt", "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="ship-detection-platform",
    version="1.0.0",
    author="Detection Team",
    author_email="team@example.com",
    description="船舶组立工业视觉目标检测平台",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/ship-detection-platform",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "ship-detect=scripts.detect:main",
            "ship-train=scripts.train:main",
            "ship-export=scripts.export:main",
            "ship-eval=scripts.evaluate:main",
        ],
    },
)
