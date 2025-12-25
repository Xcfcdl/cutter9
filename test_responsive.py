#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试响应式UI布局效果
"""

import sys
import time
from image_cutter import ImageCutterApp
from tkinterdnd2 import TkinterDnD
import tkinter as tk

def test_responsive_layout():
    """测试响应式布局"""
    print("开始测试响应式UI布局...")
    
    # 创建测试窗口
    root = TkinterDnD.Tk()
    root.title("响应式UI测试")
    
    # 创建应用
    app = ImageCutterApp(root)
    
    # 测试不同窗口尺寸
    test_sizes = [
        (800, 600),   # 最小尺寸
        (900, 700),   # 紧凑模式
        (1200, 800),  # 正常模式
        (1400, 900),  # 大屏模式
    ]
    
    def animate_resizing():
        """动画展示窗口大小变化"""
        for i, (width, height) in enumerate(test_sizes):
            print(f"测试尺寸 {i+1}: {width}x{height}")
            root.geometry(f"{width}x{height}")
            root.update()
            time.sleep(1)
            
            # 检查模式状态
            expected_compact = width < 1000
            if app.is_compact_mode == expected_compact:
                print(f"  ✓ 模式正确: {'紧凑' if expected_compact else '正常'}")
            else:
                print(f"  ✗ 模式错误: 期望{'紧凑' if expected_compact else '正常'}，实际{'紧凑' if app.is_compact_mode else '正常'}")
        
        print("响应式测试完成！")
        root.destroy()
    
    # 延迟执行动画，让窗口先显示
    root.after(1000, animate_resizing)
    root.mainloop()

def test_manual_resizing():
    """测试手动调整窗口大小"""
    print("手动调整窗口大小测试...")
    print("请手动调整窗口大小观察响应式效果:")
    print("- 窗口宽度 < 1000px: 紧凑模式（2列布局）")
    print("- 窗口宽度 >= 1000px: 正常模式（3列布局）")
    print("- 按 Ctrl+C 退出测试")
    
    root = TkinterDnD.Tk()
    app = ImageCutterApp(root)
    
    # 添加状态显示
    status_label = tk.Label(root, text="", bg='yellow', fg='black')
    status_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def update_status():
        mode = "紧凑模式" if app.is_compact_mode else "正常模式"
        status_label.config(text=f"当前模式: {mode} | 窗口大小: {app.window_width}x{app.window_height}")
        root.after(100, update_status)
    
    update_status()
    root.mainloop()

def main():
    print("响应式UI测试工具")
    print("=" * 40)
    print("1. 自动测试不同窗口尺寸")
    print("2. 手动调整窗口大小测试")
    print("=" * 40)
    
    choice = input("请选择测试模式 (1/2): ").strip()
    
    if choice == "1":
        test_responsive_layout()
    elif choice == "2":
        test_manual_resizing()
    else:
        print("无效选择，运行自动测试...")
        test_responsive_layout()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n测试已中断")
    except Exception as e:
        print(f"测试失败: {e}")
        sys.exit(1)