#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证滚动条和内容区域是左右布局的测试
"""

import tkinter as tk
from image_cutter import ImageCutterApp
from tkinterdnd2 import TkinterDnD

def test_layout_structure():
    """测试布局结构"""
    print("验证滚动条和内容区域布局结构...")
    
    root = TkinterDnD.Tk()
    root.geometry("600x400")
    app = ImageCutterApp(root)
    
    # 检查初始状态
    print("初始状态:")
    print(f"  canvas_frame存在: {hasattr(app, 'canvas_frame')}")
    print(f"  canvas可见: {app.canvas_visible}")
    
    # 加载一张图片来触发滚动区域显示
    from PIL import Image
    test_img = Image.new('RGB', (300, 300), color='blue')
    test_img.save('temp_test.png')
    
    try:
        app.load_image('temp_test.png')
        
        print("\n加载图片后:")
        print(f"  canvas可见: {app.canvas_visible}")
        
        # 检查canvas_frame的布局
        if hasattr(app, 'canvas_frame') and app.canvas_frame:
            children = app.canvas_frame.winfo_children()
            print(f"  canvas_frame子组件数量: {len(children)}")
            
            canvas_widget = None
            scrollbar_widget = None
            
            for child in children:
                if 'canvas' in str(type(child)).lower():
                    canvas_widget = child
                elif 'scrollbar' in str(type(child)).lower():
                    scrollbar_widget = child
            
            if canvas_widget and scrollbar_widget:
                # 检查布局信息
                canvas_info = canvas_widget.pack_info()
                scrollbar_info = scrollbar_widget.pack_info()
                
                print(f"\nCanvas布局信息:")
                print(f"  side: {canvas_info.get('side', 'N/A')}")
                print(f"  fill: {canvas_info.get('fill', 'N/A')}")
                print(f"  expand: {canvas_info.get('expand', 'N/A')}")
                
                print(f"\nScrollbar布局信息:")
                print(f"  side: {scrollbar_info.get('side', 'N/A')}")
                print(f"  fill: {scrollbar_info.get('fill', 'N/A')}")
                print(f"  expand: {scrollbar_info.get('expand', 'N/A')}")
                
                # 验证是否为左右布局
                canvas_side = canvas_info.get('side')
                scrollbar_side = scrollbar_info.get('side')
                
                if canvas_side == 'left' and scrollbar_side == 'right':
                    print("\n布局正确：Canvas在左侧，Scrollbar在右侧")
                    success = True
                else:
                    print(f"\n布局错误：Canvas在{canvas_side}侧，Scrollbar在{scrollbar_side}侧")
                    success = False
            else:
                print("\n找不到Canvas或Scrollbar组件")
                success = False
        else:
            print("\ncanvas_frame不存在")
            success = False
            
    except Exception as e:
        print(f"\n测试失败: {e}")
        success = False
    
    # 清理
    try:
        import os
        if os.path.exists('temp_test.png'):
            os.remove('temp_test.png')
        if hasattr(app, 'session_folder') and os.path.exists(app.session_folder):
            import shutil
            shutil.rmtree(app.session_folder)
    except:
        pass
    
    root.destroy()
    return success

if __name__ == "__main__":
    print("滚动条布局验证测试")
    print("=" * 40)
    
    success = test_layout_structure()
    
    if success:
        print("\n🎉 滚动条布局修复成功！Canvas和Scrollbar现在是左右布局。")
    else:
        print("\n💥 滚动条布局仍有问题。")