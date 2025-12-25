#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试路径问题的测试脚本
"""

import os
import shutil
from datetime import datetime

def test_path_handling():
    """测试路径处理"""
    print("调试路径处理问题...")
    
    # 模拟程序中的路径创建过程
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_folder = os.path.abspath(f"session_{session_id}")
    original_folder = os.path.join(session_folder, "originals")
    cropped_folder = os.path.join(session_folder, "cropped")
    
    print(f"session_id: {session_id}")
    print(f"session_folder: {session_folder}")
    print(f"original_folder: {original_folder}")
    print(f"cropped_folder: {cropped_folder}")
    
    # 检查路径分隔符
    print(f"路径分隔符: {os.sep}")
    print(f"当前工作目录: {os.getcwd()}")
    
    # 创建文件夹
    try:
        os.makedirs(session_folder, exist_ok=True)
        os.makedirs(original_folder, exist_ok=True)
        os.makedirs(cropped_folder, exist_ok=True)
        print("文件夹创建成功")
    except Exception as e:
        print(f"文件夹创建失败: {e}")
        return False
    
    # 测试文件复制
    test_file = "test_image.png" if os.path.exists("test_image.png") else None
    if not test_file:
        # 创建一个测试文件
        from PIL import Image
        img = Image.new('RGB', (100, 100), color='red')
        test_file = "test_temp.png"
        img.save(test_file)
        print(f"创建临时测试文件: {test_file}")
    
    try:
        # 模拟文件复制过程
        image_id = "1_1"
        original_filename = f"{image_id}_original.png"
        original_path = os.path.join(original_folder, original_filename)
        
        print(f"源文件: {test_file}")
        print(f"目标路径: {original_path}")
        print(f"目标文件存在: {os.path.exists(original_path)}")
        
        # 复制文件
        original_path = os.path.join(original_folder, original_filename)
        shutil.copy2(test_file, original_path)
        
        # 验证复制结果
        if os.path.exists(original_path):
            print(f"文件复制成功: {original_path}")
            print(f"文件大小: {os.path.getsize(original_path)} bytes")
        else:
            print(f"文件复制失败: {original_path}")
            return False
            
    except Exception as e:
        print(f"文件复制失败: {e}")
        return False
    
    # 清理测试文件
    try:
        if os.path.exists("test_temp.png"):
            os.remove("test_temp.png")
        shutil.rmtree(session_folder)
        print("清理完成")
    except Exception as e:
        print(f"清理失败: {e}")
    
    return True

def test_path_formats():
    """测试不同路径格式"""
    print("\n测试不同路径格式...")
    
    session_id = "20251225_200742"
    image_id = "1_4"
    
    # 测试不同的路径组合
    paths_to_test = [
        f"session_{session_id}\\originals\\{image_id}_original.jpeg",  # Windows格式
        f"session_{session_id}/originals/{image_id}_original.jpeg",    # Unix格式
        os.path.join(f"session_{session_id}", "originals", f"{image_id}_original.jpeg"),  # os.path.join
    ]
    
    for i, path in enumerate(paths_to_test):
        print(f"路径 {i+1}: {path}")
        print(f"  规范化: {os.path.normpath(path)}")
        print(f"  绝对路径: {os.path.abspath(path)}")
        print(f"  存在: {os.path.exists(path)}")
        print()

if __name__ == "__main__":
    print("路径问题调试工具")
    print("=" * 40)
    
    success = test_path_handling()
    test_path_formats()
    
    if success:
        print("路径处理测试通过")
    else:
        print("路径处理测试失败")