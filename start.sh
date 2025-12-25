#!/bin/bash
echo "正在安装依赖..."
pip install -r requirements.txt
echo "启动9宫格图片拆分工具..."
python image_cutter.py