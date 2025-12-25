#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的图片切割工具是否能正常启动
"""

import sys
import traceback

def test_import():
    """测试所有模块导入"""
    try:
        print("正在测试模块导入...")
        import customtkinter as ctk
        import tkinter as tk
        from tkinter import filedialog, messagebox
        import tkinter.font as tkFont
        from tkinterdnd2 import DND_FILES, TkinterDnD
        from PIL import Image, ImageTk, ImageDraw
        import cv2
        import numpy as np
        import os
        import shutil
        from datetime import datetime
        import json
        import re
        print("所有模块导入成功")
        return True
    except ImportError as e:
        print(f"模块导入失败: {e}")
        return False
    except Exception as e:
        print(f"其他错误: {e}")
        return False

def test_ui_creation():
    """测试UI创建"""
    try:
        print("正在测试UI创建...")
        from image_cutter import ImageCutterApp
        from tkinterdnd2 import TkinterDnD
        
        # 创建测试窗口
        root = TkinterDnD.Tk()
        root.withdraw()  # 隐藏窗口
        
        # 尝试创建应用实例
        app = ImageCutterApp(root)
        
        print("UI创建成功")
        root.destroy()
        return True
    except Exception as e:
        print(f"❌ UI创建失败: {e}")
        traceback.print_exc()
        return False

def main():
    print("开始测试图片切割工具修复...")
    print("=" * 50)
    
    # 测试模块导入
    if not test_import():
        print("\n模块导入测试失败，请检查依赖安装")
        return False
    
    # 测试UI创建
    if not test_ui_creation():
        print("\nUI创建测试失败")
        return False
    
    print("\n" + "=" * 50)
    print("所有测试通过！图片切割工具修复成功")
    print("\n可以使用以下命令启动程序:")
    print("python image_cutter.py")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
