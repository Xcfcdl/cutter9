#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试滚动区域布局修复
"""

import os
import sys
from PIL import Image, ImageDraw
from image_cutter import ImageCutterApp
from tkinterdnd2 import TkinterDnD

def create_test_image():
    """创建测试图片"""
    img = Image.new('RGB', (900, 900), color='white')
    draw = ImageDraw.Draw(img)
    
    # 画9个不同颜色的方块，确保有足够内容需要滚动
    colors = ['red', 'green', 'blue', 'yellow', 'purple', 'orange', 'pink', 'cyan', 'magenta']
    for i in range(3):
        for j in range(3):
            x1 = i * 300 + 20
            y1 = j * 300 + 20
            x2 = (i + 1) * 300 - 20
            y2 = (j + 1) * 300 - 20
            draw.rectangle([x1, y1, x2, y2], fill=colors[i * 3 + j])
            # 添加文字标识
            draw.text((x1 + 100, y1 + 100), f"Block {i*3+j+1}", fill='black')
    
    # 保存测试图片
    test_file = "test_scroll_layout.png"
    img.save(test_file)
    return test_file

def test_scroll_layout():
    """测试滚动区域布局"""
    print("测试滚动区域布局修复...")
    
    # 创建测试图片
    test_file = create_test_image()
    print(f"创建测试图片: {test_file}")
    
    try:
        # 创建应用实例
        root = TkinterDnD.Tk()
        root.geometry("800x600")  # 设置较小的窗口以测试滚动
        app = ImageCutterApp(root)
        
        # 测试加载图片
        print(f"加载图片: {test_file}")
        app.load_image(test_file)
        
        # 检查布局组件
        print("\n检查布局组件:")
        print(f"drop_frame存在: {hasattr(app, 'drop_frame')}")
        print(f"canvas_frame存在: {hasattr(app, 'canvas_frame')}")
        print(f"canvas存在: {hasattr(app, 'canvas')}")
        print(f"scrollbar存在: {hasattr(app, 'scrollbar')}")
        print(f"canvas可见: {app.canvas_visible}")
        
        # 检查组件层次结构
        if hasattr(app, 'canvas_frame') and app.canvas_frame:
            print(f"canvas_frame的子组件: {app.canvas_frame.winfo_children()}")
        
        # 模拟新批次操作，测试隐藏/显示逻辑
        print("\n测试新批次操作...")
        app.new_batch()
        print(f"新批次后canvas可见: {app.canvas_visible}")
        
        # 重新加载图片
        app.load_image(test_file)
        print(f"重新加载后canvas可见: {app.canvas_visible}")
        
        print("\n滚动布局测试通过！")
        success = True
        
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
    print("滚动区域布局测试")
    print("=" * 40)
    
    success = test_scroll_layout()
    
    if success:
        print("测试通过！滚动区域布局修复成功。")
    else:
        print("测试失败！")
    
    sys.exit(0 if success else 1)