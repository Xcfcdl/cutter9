#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的文件加载测试
"""

import os
import sys
from PIL import Image, ImageDraw
from image_cutter import ImageCutterApp
from tkinterdnd2 import TkinterDnD

def create_test_image():
    """创建测试图片"""
    img = Image.new('RGB', (300, 300), color='white')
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
    
    # 保存测试图片
    test_file = "test_load_image.png"
    img.save(test_file)
    return test_file

def test_file_loading():
    """测试文件加载功能"""
    print("测试文件加载功能...")
    
    # 创建测试图片
    test_file = create_test_image()
    print(f"创建测试图片: {test_file}")
    
    try:
        # 创建应用实例
        root = TkinterDnD.Tk()
        root.withdraw()  # 隐藏窗口
        app = ImageCutterApp(root)
        
        print(f"会话文件夹: {app.session_folder}")
        print(f"原始文件夹: {app.original_folder}")
        print(f"切图文件夹: {app.cropped_folder}")
        
        # 测试加载图片
        print(f"加载图片: {test_file}")
        app.load_image(test_file)
        
        # 检查文件是否正确复制
        if app.current_image_data:
            original_backup = app.current_image_data.get('original_backup')
            if original_backup and os.path.exists(original_backup):
                print(f"文件复制成功: {original_backup}")
                print(f"文件大小: {os.path.getsize(original_backup)} bytes")
                
                # 验证可以重新打开
                with Image.open(original_backup) as img:
                    print(f"图片验证成功，尺寸: {img.size}")
                
                print("文件加载测试通过！")
                success = True
            else:
                print(f"文件复制失败: {original_backup}")
                success = False
        else:
            print("图片数据为空")
            success = False
        
        root.destroy()
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        success = False
    
    # 清理测试文件
    try:
        if os.path.exists(test_file):
            os.remove(test_file)
        # 清理会话文件夹
        if hasattr(app, 'session_folder') and os.path.exists(app.session_folder):
            import shutil
            shutil.rmtree(app.session_folder)
    except:
        pass
    
    return success

if __name__ == "__main__":
    print("文件加载功能测试")
    print("=" * 40)
    
    success = test_file_loading()
    
    if success:
        print("测试通过！")
    else:
        print("测试失败！")
    
    sys.exit(0 if success else 1)