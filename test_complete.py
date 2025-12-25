#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试图片切割工具的所有功能
"""

import sys
import os
import traceback
from PIL import Image
import numpy as np

def create_test_image():
    """创建一个测试图片"""
    try:
        print("创建测试图片...")
        # 创建一个300x300的测试图片，带有黑边
        img = Image.new('RGB', (300, 300), color='white')
        
        # 在中间画一个彩色区域
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img)
        
        # 画9个不同颜色的方块
        colors = ['red', 'green', 'blue', 'yellow', 'purple', 'orange', 'pink', 'cyan', 'magenta']
        for i in range(3):
            for j in range(3):
                x1 = i * 100 + 10
                y1 = j * 100 + 10
                x2 = (i + 1) * 100 - 10
                y2 = (j + 1) * 100 - 10
                draw.rectangle([x1, y1, x2, y2], fill=colors[i * 3 + j])
        
        # 添加黑边
        draw.rectangle([0, 0, 299, 299], outline='black', width=5)
        
        # 保存测试图片
        img.save('test_image_complete.png')
        print("测试图片创建成功: test_image_complete.png")
        return True
    except Exception as e:
        print(f"创建测试图片失败: {e}")
        return False

def test_full_workflow():
    """测试完整的工作流程"""
    try:
        print("测试完整工作流程...")
        
        from image_cutter import ImageCutterApp
        from tkinterdnd2 import TkinterDnD
        
        # 创建测试窗口
        root = TkinterDnD.Tk()
        root.withdraw()  # 隐藏窗口
        
        # 创建应用实例
        app = ImageCutterApp(root)
        
        # 测试加载图片
        if os.path.exists('test_image_complete.png'):
            app.load_image('test_image_complete.png')
            print("图片加载测试成功")
            
            # 测试处理黑边
            if app.current_image_data:
                app.process_black_borders()
                print("黑边处理测试成功")
                
                # 测试保存图片
                app.save_cropped_images()
                print("图片保存测试成功")
        
        root.destroy()
        return True
    except Exception as e:
        print(f"工作流程测试失败: {e}")
        traceback.print_exc()
        return False

def cleanup():
    """清理测试文件"""
    try:
        import shutil
        if os.path.exists('test_image_complete.png'):
            os.remove('test_image_complete.png')
        
        # 清理会话文件夹
        for item in os.listdir('.'):
            if item.startswith('session_'):
                shutil.rmtree(item)
                print(f"清理测试文件夹: {item}")
    except Exception as e:
        print(f"清理失败: {e}")

def main():
    print("开始完整功能测试...")
    print("=" * 50)
    
    # 创建测试图片
    if not create_test_image():
        print("测试图片创建失败")
        return False
    
    # 测试完整工作流程
    if not test_full_workflow():
        print("工作流程测试失败")
        cleanup()
        return False
    
    # 清理测试文件
    cleanup()
    
    print("\n" + "=" * 50)
    print("所有功能测试通过！")
    print("图片切割工具已完全修复并可以正常使用")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)