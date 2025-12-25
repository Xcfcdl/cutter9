#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件访问问题的简单脚本
"""

import os
from PIL import Image

def test_file_access():
    """测试文件访问"""
    print("测试文件访问问题...")
    
    # 模拟错误路径
    problematic_path = "session_20251225_200742\\originals\\1_4_original.jpeg"
    print(f"测试路径: {problematic_path}")
    
    # 检查路径是否存在
    if os.path.exists(problematic_path):
        print("路径存在")
        try:
            # 尝试打开图片
            with Image.open(problematic_path) as img:
                print(f"图片尺寸: {img.size}")
        except Exception as e:
            print(f"打开图片失败: {e}")
    else:
        print("路径不存在")
        
        # 尝试规范化路径
        normalized_path = os.path.normpath(problematic_path)
        print(f"规范化路径: {normalized_path}")
        print(f"规范化后存在: {os.path.exists(normalized_path)}")
        
        # 尝试绝对路径
        abs_path = os.path.abspath(normalized_path)
        print(f"绝对路径: {abs_path}")
        print(f"绝对路径存在: {os.path.exists(abs_path)}")
    
    # 检查当前目录下的session文件夹
    current_dir = os.getcwd()
    print(f"\n当前目录: {current_dir}")
    
    for item in os.listdir(current_dir):
        if item.startswith("session_"):
            session_path = os.path.join(current_dir, item)
            print(f"找到会话文件夹: {session_path}")
            
            if os.path.exists(session_path):
                originals_path = os.path.join(session_path, "originals")
                if os.path.exists(originals_path):
                    print(f"  originals文件夹存在: {originals_path}")
                    files = os.listdir(originals_path)
                    print(f"  包含文件: {files}")
                else:
                    print(f"  originals文件夹不存在: {originals_path}")

if __name__ == "__main__":
    test_file_access()