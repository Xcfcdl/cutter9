import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD

# 设置customtkinter主题
ctk.set_appearance_mode("System")  # "System", "Dark", "Light"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"
from PIL import Image, ImageTk, ImageDraw
import cv2
import numpy as np
import os
import shutil
from datetime import datetime
import json
import re


class ModernImageCutterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎨 9宫格分镜切图整理工具 - 2025版本")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f8f9fa')
        
        # 会话管理
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_folder = f"session_{self.session_id}"
        self.original_folder = os.path.join(self.session_folder, "originals")
        self.cropped_folder = os.path.join(self.session_folder, "cropped")
        
        # 批次和编号管理
        self.current_batch = 1
        self.total_images = 0
        
        # 存储处理过的图片信息
        self.processed_images = []
        self.current_image_data = None
        
        # 创建UI
        self.setup_modern_ui()
        self.create_session_folders()
        
    def create_session_folders(self):
        """创建会话文件夹结构"""
        os.makedirs(self.session_folder, exist_ok=True)
        os.makedirs(self.original_folder, exist_ok=True)
        os.makedirs(self.cropped_folder, exist_ok=True)
        
    def setup_modern_ui(self):
        """设置现代化UI界面"""
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        
        # 创建顶部工具栏
        self.create_toolbar()
        
        # 主工作区域
        self.create_main_workspace()
        
        # 底部状态栏
        self.create_status_bar()
        
        # 设置拖拽事件
        self.setup_drag_drop()
        
    def create_toolbar(self):
        """创建现代化工具栏"""
        toolbar = ctk.CTkFrame(self.root, bg='#2c3e50', height=70)
        toolbar.grid(row=0, column=0, sticky=(tk.W, tk.E))
        toolbar.grid_propagate(False)
        
        # 左侧品牌区域
        brand_frame = tk.Frame(toolbar, bg='#2c3e50')
        brand_frame.pack(side=tk.LEFT, padx=25, pady=15)
        
        title_label = ctk.CTkLabel(brand_frame, text="🎨 9宫格分镜切图整理工具", 
                              font=("Microsoft YaHei UI", 18, "bold"),
                              fg='white', bg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(brand_frame, text="智能边框检测 · 精确裁剪", 
                                 font=("Microsoft YaHei UI", 10),
                                 fg='#bdc3c7', bg='#2c3e50')
        subtitle_label.pack()
        
        # 中间控制区域
        control_frame = tk.Frame(toolbar, bg='#2c3e50')
        control_frame.pack(side=tk.LEFT, padx=60, pady=15)
        
        # 比例选择器
        ratio_frame = tk.Frame(control_frame, bg='#34495e', relief=tk.RAISED, bd=1)
        ratio_frame.pack(side=tk.LEFT, padx=10)
        
        tk.Label(ratio_frame, text="📐 比例", font=("Microsoft YaHei UI", 9),
                fg='#ecf0f1', bg='#34495e').pack(padx=12, pady=(6, 2))
        
        self.ratio_var = ctk.StringVar(value="16:9")
        ratio_options = ["16:9", "4:3", "1:1", "原始比例"]
        
        self.ratio_combo = ctk.CTkComboBox(ratio_frame, textvariable=self.ratio_var, 
                                       values=ratio_options, state="readonly", width=8,
                                       font=("Microsoft YaHei UI", 9))
        self.ratio_combo.pack(padx=12, pady=(0, 6))
        self.ratio_combo.bind("<<ComboboxSelected>>", self.on_ratio_change)
        
        # 批次信息
        batch_frame = tk.Frame(control_frame, bg='#34495e', relief=tk.RAISED, bd=1)
        batch_frame.pack(side=tk.LEFT, padx=10)
        
        self.batch_label = tk.Label(batch_frame, text=f"批次 {self.current_batch}", 
                                   font=("Microsoft YaHei UI", 10, "bold"),
                                   fg='white', bg='#34495e')
        self.batch_label.pack(padx=15, pady=(8, 2))
        
        self.total_label = tk.Label(batch_frame, text=f"已处理 {self.total_images} 张", 
                                   font=("Microsoft YaHei UI", 8),
                                   fg='#bdc3c7', bg='#34495e')
        self.total_label.pack(padx=15, pady=(0, 8))
        
        # 右侧操作按钮
        button_frame = tk.Frame(toolbar, bg='#2c3e50')
        button_frame.pack(side=tk.RIGHT, padx=25, pady=15)
        
        self.process_btn = self.create_modern_button(button_frame, "🔧 处理黑边", 
                                                    self.process_black_borders, '#3498db', 
                                                    state='disabled')
        self.process_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_btn = self.create_modern_button(button_frame, "💾 保存切图", 
                                                 self.save_cropped_images, '#27ae60', 
                                                 state='disabled')
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        self.new_batch_btn = self.create_modern_button(button_frame, "📁 新批次", 
                                                      self.new_batch, '#e74c3c')
        self.new_batch_btn.pack(side=tk.LEFT, padx=5)
        
    def create_modern_button(self, parent, text, command, color, state='normal'):
        """创建现代化按钮"""
        btn = ctk.CTkButton(parent, text=text, command=command, 
                       font=("Microsoft YaHei UI", 10, "bold"),
                       fg='white', bg=color, 
                       activeforeground='white',
                       activebackground=self.darken_color(color),
                       relief=tk.FLAT, bd=0, padx=16, pady=8,
                       cursor='hand2', state=state)
        
        # 悬停效果
        def on_enter(e):
            if btn['state'] != 'disabled':
                btn.config(bg=self.lighten_color(color))
        
        def on_leave(e):
            if btn['state'] != 'disabled':
                btn.config(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
        
    def lighten_color(self, color):
        """使颜色变亮"""
        color_map = {
            '#3498db': '#5dade2',
            '#27ae60': '#52be80',
            '#e74c3c': '#ec7063'
        }
        return color_map.get(color, color)
        
    def darken_color(self, color):
        """使颜色变暗"""
        color_map = {
            '#3498db': '#2980b9',
            '#27ae60': '#229954',
            '#e74c3c': '#c0392b'
        }
        return color_map.get(color, color)
        
    def create_main_workspace(self):
        """创建主工作区域"""
        # 主容器
        workspace = tk.Frame(self.root, bg='#f8f9fa', relief=tk.FLAT)
        workspace.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=15, pady=10)
        workspace.columnconfigure(0, weight=1)
        workspace.rowconfigure(0, weight=1)
        
        # 工作区域容器
        self.work_container = tk.Frame(workspace, bg='white', relief=tk.RAISED, bd=1)
        self.work_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.work_container.columnconfigure(0, weight=1)
        self.work_container.rowconfigure(0, weight=1)
        
        # 创建画布和滚动条
        self.canvas = ctk.CTkCanvas(self.work_container, bg='white', highlightthickness=0)
        self.scrollbar = ctk.CTkScrollbar(self.work_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='white')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 初始欢迎界面
        self.create_welcome_screen()
        
    def create_welcome_screen(self):
        """创建欢迎界面"""
        welcome_frame = tk.Frame(self.scrollable_frame, bg='white')
        welcome_frame.pack(fill=tk.BOTH, expand=True, pady=40)
        
        # 拖拽区域
        self.drop_frame = tk.Frame(welcome_frame, bg='#f8f9fa', relief=tk.RIDGE, bd=3,
                                   cursor='hand2')
        self.drop_frame.pack(expand=True, padx=120, pady=30)
        
        # 拖拽内容
        drop_content = tk.Frame(self.drop_frame, bg='#f8f9fa')
        drop_content.pack(expand=True, padx=60, pady=80)
        
        # 图标
        icon_label = tk.Label(drop_content, text="📸", font=("Segoe UI Emoji", 64),
                             fg='#3498db', bg='#f8f9fa')
        icon_label.pack(pady=(0, 25))
        
        # 主标题
        self.drop_label = tk.Label(drop_content, 
                                  text="拖拽图片到此处开始处理", 
                                  font=("Microsoft YaHei UI", 20, "bold"),
                                  fg='#2c3e50', bg='#f8f9fa')
        self.drop_label.pack(pady=(0, 10))
        
        # 副标题
        subtitle_label = tk.Label(drop_content, 
                                 text="支持 JPG、PNG 格式 • 智能边框检测 • 多比例选择", 
                                 font=("Microsoft YaHei UI", 12),
                                 fg='#7f8c8d', bg='#f8f9fa')
        subtitle_label.pack()
        
        # 功能特性
        features_frame = tk.Frame(welcome_frame, bg='white')
        features_frame.pack(pady=40)
        
        features = [
            ("🎯", "智能检测", "自动识别黑边白边"),
            ("⚡", "快速处理", "一键批量处理"),
            ("📐", "多种比例", "16:9/4:3/1:1等"),
            ("💾", "自动保存", "会话文件管理")
        ]
        
        for i, (icon, title, desc) in enumerate(features):
            feature_frame = tk.Frame(features_frame, bg='white')
            feature_frame.grid(row=0, column=i, padx=25)
            
            tk.Label(feature_frame, text=icon, font=("Segoe UI Emoji", 28),
                    fg='#3498db', bg='white').pack()
            tk.Label(feature_frame, text=title, font=("Microsoft YaHei UI", 11, "bold"),
                    fg='#2c3e50', bg='white').pack(pady=(5, 2))
            tk.Label(feature_frame, text=desc, font=("Microsoft YaHei UI", 9),
                    fg='#7f8c8d', bg='white').pack()
        
        # 添加点击选择文件功能
        self.drop_frame.bind("<Button-1>", self.select_file)
        
    def select_file(self, event=None):
        """点击选择文件"""
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png"), ("所有文件", "*.*")]
        )
        if file_path:
            self.load_image(file_path)
            
    def create_status_bar(self):
        """创建状态栏"""
        status_frame = tk.Frame(self.root, bg='#34495e', height=35)
        status_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        status_frame.grid_propagate(False)
        
        # 状态信息
        self.status_var = tk.StringVar()
        self.status_var.set("✨ 就绪 - 拖拽图片开始智能处理")
        
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                               font=("Microsoft YaHei UI", 9),
                               fg='white', bg='#34495e')
        status_label.pack(side=tk.LEFT, padx=20, pady=8)
        
        # 版本信息
        version_label = tk.Label(status_frame, text="🚀 v2.0 • 2025年度版",
                                font=("Microsoft YaHei UI", 9),
                                fg='#bdc3c7', bg='#34495e')
        version_label.pack(side=tk.RIGHT, padx=20, pady=8)
        
    def setup_drag_drop(self):
        """设置拖拽功能"""
        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.on_drop)
        
    def on_drop(self, event):
        """处理拖拽事件"""
        files = self.root.tk.splitlist(event.data)
        if files:
            file_path = files[0]
            if file_path.lower().endswith(('.jpg', '.jpeg', '.png')):
                self.load_image(file_path)
            else:
                messagebox.showerror("错误", "请拖拽有效的图片文件 (JPG, PNG)")
                
    def load_image(self, file_path):
        """加载并处理图片"""
        try:
            self.status_var.set("⏳ 正在加载图片...")
            
            # 打开图片
            image = Image.open(file_path)
            
            # 生成编号
            self.total_images += 1
            image_id = f"{self.current_batch}_{self.total_images}"
            
            # 复制原图到会话文件夹
            original_filename = f"{image_id}_original{os.path.splitext(file_path)[1]}"
            original_path = os.path.join(self.original_folder, original_filename)
            shutil.copy2(file_path, original_path)
            
            # 切分图片
            cropped_images = self.split_image_3x3(image)
            
            # 检测黑边/白边
            processed_images = []
            for i, cropped_img in enumerate(cropped_images):
                has_border, border_mask, border_info = self.detect_borders(cropped_img)
                processed_images.append({
                    'id': f"{image_id}_{i+1}",
                    'image': cropped_img,
                    'has_border': has_border,
                    'border_mask': border_mask,
                    'border_info': border_info,
                    'should_process': has_border,
                    'position': i + 1
                })
            
            # 保存当前图片数据
            self.current_image_data = {
                'original_path': file_path,
                'original_backup': original_path,
                'batch': self.current_batch,
                'images': processed_images
            }
            
            # 显示切分结果
            self.display_cropped_images(processed_images)
            
            # 启用按钮
            self.process_btn.config(state="normal")
            self.save_btn.config(state="normal")
            
            # 更新状态
            self.total_label.config(text=f"已处理 {self.total_images} 张")
            self.status_var.set(f"📷 已加载图片 {image_id}")
            
        except Exception as e:
            messagebox.showerror("错误", f"加载图片失败: {str(e)}")
            self.status_var.set("❌ 加载失败")
            
    def split_image_3x3(self, image):
        """将图片切分为3x3网格"""
        width, height = image.size
        crop_width = width // 3
        crop_height = height // 3
        
        cropped_images = []
        for row in range(3):
            for col in range(3):
                left = col * crop_width
                top = row * crop_height
                right = left + crop_width
                bottom = top + crop_height
                
                cropped = image.crop((left, top, right, bottom))
                cropped_images.append(cropped)
                
        return cropped_images
        
    def detect_borders(self, image):
        """检测图片是否有黑边或白边（针对9宫格间隔产生的细边框）"""
        # 转换为numpy数组
        img_array = np.array(image)
        
        # 转换为灰度图
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
            
        # 检测黑色边框 (阈值 < 40)
        black_mask = (gray < 40).astype(np.uint8) * 255
        
        # 检测白色边框 (阈值 > 220)
        white_mask = (gray > 220).astype(np.uint8) * 255
        
        # 合并黑边和白边掩码
        combined_mask = cv2.bitwise_or(black_mask, white_mask)
        
        # 检查边缘是否有明显的黑边或白边
        height, width = combined_mask.shape
        
        # 计算检测区域（不超过5%的高度/宽度）
        max_border_height = max(2, int(height * 0.05))
        max_border_width = max(2, int(width * 0.05))
        
        # 检查四个边缘，使用更严格的阈值
        edge_threshold = 0.8
        
        # 检查上边缘
        top_area = combined_mask[0:max_border_height, :]
        top_edge_ratio = np.sum(top_area) / (top_area.shape[0] * top_area.shape[1] * 255)
        top_edge = top_edge_ratio > edge_threshold
        
        # 检查下边缘
        bottom_area = combined_mask[height-max_border_height:height, :]
        bottom_edge_ratio = np.sum(bottom_area) / (bottom_area.shape[0] * bottom_area.shape[1] * 255)
        bottom_edge = bottom_edge_ratio > edge_threshold
        
        # 检查左边缘
        left_area = combined_mask[:, 0:max_border_width]
        left_edge_ratio = np.sum(left_area) / (left_area.shape[0] * left_area.shape[1] * 255)
        left_edge = left_edge_ratio > edge_threshold
        
        # 检查右边缘
        right_area = combined_mask[:, width-max_border_width:width]
        right_edge_ratio = np.sum(right_area) / (right_area.shape[0] * right_area.shape[1] * 255)
        right_edge = right_edge_ratio > edge_threshold
        
        has_border = top_edge or bottom_edge or left_edge or right_edge
        
        # 创建边框信息
        border_info = {
            'top': top_edge,
            'bottom': bottom_edge,
            'left': left_edge,
            'right': right_edge,
            'max_border_height': max_border_height,
            'max_border_width': max_border_width
        }
        
        return has_border, combined_mask, border_info
        
    def display_cropped_images(self, processed_images):
        """显示切分后的图片"""
        # 清除现有内容
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        # 创建现代化网格显示
        grid_container = tk.Frame(self.scrollable_frame, bg='white')
        grid_container.pack(padx=30, pady=30)
        
        for i, img_data in enumerate(processed_images):
            row = i // 3
            col = i % 3
            
            # 创建现代化图片卡片
            img_card = self.create_image_card(grid_container, img_data, i)
            img_card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
        # 配置网格权重
        for i in range(3):
            grid_container.columnconfigure(i, weight=1)
        for i in range((len(processed_images) + 2) // 3):
            grid_container.rowconfigure(i, weight=1)
            
    def create_image_card(self, parent, img_data, index):
        """创建现代化图片卡片"""
        # 卡片容器
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        
        # 卡片阴影效果（通过边框模拟）
        shadow = tk.Frame(card, bg='#d5dbdb', height=3)
        shadow.pack(fill=tk.X, side=tk.BOTTOM)
        
        # 图片容器
        img_container = tk.Frame(card, bg='white', relief=tk.SUNKEN, bd=2)
        img_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        # 显示图片
        display_img = img_data['image'].copy()
        
        # 如果有黑边且需要处理，添加黄色边框
        if img_data['has_border'] and img_data['should_process']:
            draw = ImageDraw.Draw(display_img)
            img_width, img_height = display_img.size
            draw.rectangle([0, 0, img_width-1, img_height-1], outline="#f1c40f", width=4)
        
        # 调整图片大小以适应显示
        display_img.thumbnail((160, 160), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(display_img)
        
        # 图片标签
        img_label = tk.Label(img_container, image=photo, bg='white')
        img_label.image = photo
        img_label.pack(expand=True)
        
        # 信息区域
        info_frame = tk.Frame(card, bg='white')
        info_frame.pack(fill=tk.X, padx=8, pady=(0, 8))
        
        # 图片ID
        id_label = tk.Label(info_frame, text=img_data['id'], 
                           font=("Microsoft YaHei UI", 10, "bold"), 
                           fg='#2c3e50', bg='white')
        id_label.pack()
        
        # 状态信息
        if img_data['has_border']:
            if img_data['should_process']:
                status_text = "⚠️ 将处理边框"
                status_color = '#e74c3c'
            else:
                status_text = "⏭️ 跳过处理"
                status_color = '#95a5a6'
                
            status_label = tk.Label(info_frame, text=status_text, 
                                  font=("Microsoft YaHei UI", 8), 
                                  fg=status_color, bg='white')
            status_label.pack()
            
            # 切换处理按钮
            toggle_btn = self.create_modern_button(info_frame, "🔄 切换", 
                                                 lambda idx=index: self.toggle_processing(idx), 
                                                 '#95a5a6')
            toggle_btn.pack(pady=(5, 0))
        else:
            status_text = "✅ 无边框"
            status_color = '#27ae60'
            status_label = tk.Label(info_frame, text=status_text, 
                                  font=("Microsoft YaHei UI", 8), 
                                  fg=status_color, bg='white')
            status_label.pack()
        
        return card
        
    def toggle_processing(self, index):
        """切换图片的处理状态"""
        if self.current_image_data:
            img_data = self.current_image_data['images'][index]
            img_data['should_process'] = not img_data['should_process']
            self.display_cropped_images(self.current_image_data['images'])
            
    def on_ratio_change(self, event=None):
        """处理比例选择变化"""
        selected_ratio = self.ratio_var.get()
        self.status_var.set(f"📐 已选择比例: {selected_ratio}")
        
    def get_target_ratio(self):
        """根据用户选择返回目标比例"""
        ratio_str = self.ratio_var.get()
        if ratio_str == "16:9":
            return (16, 9)
        elif ratio_str == "4:3":
            return (4, 3)
        elif ratio_str == "1:1":
            return (1, 1)
        else:
            return None
            
    def process_black_borders(self):
        """处理黑边"""
        if not self.current_image_data:
            return
            
        self.status_var.set("⚙️ 正在处理黑边...")
        processed_count = 0
        target_ratio = self.get_target_ratio()
        
        for img_data in self.current_image_data['images']:
            if img_data['should_process'] and img_data['has_border']:
                # 移除黑边/白边并调整比例
                if target_ratio:
                    cropped_img = self.remove_borders(img_data['image'], target_ratio)
                else:
                    cropped_img = self.remove_borders(img_data['image'], None)
                    
                img_data['image'] = cropped_img
                img_data['has_border'] = False
                processed_count += 1
                
        # 重新显示处理后的图片
        self.display_cropped_images(self.current_image_data['images'])
        
        ratio_text = f" ({self.ratio_var.get()})" if self.ratio_var.get() != "原始比例" else ""
        self.status_var.set(f"✅ 已处理 {processed_count} 张图片的黑边{ratio_text}")
        messagebox.showinfo("完成", f"已成功处理 {processed_count} 张图片的黑边{ratio_text}")
        
    def remove_borders(self, image, target_ratio=(16, 9)):
        """移除图片的黑边或白边，并调整到目标比例"""
        img_array = np.array(image)
        height, width = img_array.shape[:2]
        
        # 转换为灰度图
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
            
        # 检测边框信息
        has_border, _, border_info = self.detect_borders(image)
        
        if not has_border:
            if target_ratio:
                resized_img = self.resize_to_target_ratio(img_array, target_ratio)
                return Image.fromarray(resized_img)
            else:
                return image
        
        # 计算裁剪边界
        crop_top, crop_bottom, crop_left, crop_right = 0, height, 0, width
        
        # 检测上边框
        if border_info['top']:
            crop_top = self.find_border_end(gray, 'top', border_info['max_border_height'])
        
        # 检测下边框
        if border_info['bottom']:
            crop_bottom = self.find_border_end(gray, 'bottom', border_info['max_border_height'])
        
        # 检测左边框
        if border_info['left']:
            crop_left = self.find_border_end(gray, 'left', border_info['max_border_width'])
        
        # 检测右边框
        if border_info['right']:
            crop_right = self.find_border_end(gray, 'right', border_info['max_border_width'])
        
        # 确保裁剪区域有效
        crop_top = max(0, crop_top)
        crop_bottom = min(height, crop_bottom)
        crop_left = max(0, crop_left)
        crop_right = min(width, crop_right)
        
        # 裁剪图片
        if crop_bottom > crop_top and crop_right > crop_left:
            if len(img_array.shape) == 3:
                cropped = img_array[crop_top:crop_bottom, crop_left:crop_right]
            else:
                cropped = img_array[crop_top:crop_bottom, crop_left:crop_right]
            
            if target_ratio:
                resized_img = self.resize_to_target_ratio(cropped, target_ratio)
                return Image.fromarray(resized_img)
            else:
                return Image.fromarray(cropped)
        else:
            return image
            
    def find_border_end(self, gray_img, direction, max_distance):
        """找到边框的结束位置"""
        height, width = gray_img.shape
        
        if direction == 'top':
            for i in range(max_distance):
                row = gray_img[i, :]
                black_pixels = np.sum(row < 40)
                white_pixels = np.sum(row > 220)
                total_pixels = width
                if (black_pixels + white_pixels) / total_pixels < 0.8:
                    return i
            return max_distance
            
        elif direction == 'bottom':
            for i in range(max_distance):
                row = gray_img[height - 1 - i, :]
                black_pixels = np.sum(row < 40)
                white_pixels = np.sum(row > 220)
                total_pixels = width
                if (black_pixels + white_pixels) / total_pixels < 0.8:
                    return height - i
            return height - max_distance
            
        elif direction == 'left':
            for i in range(max_distance):
                col = gray_img[:, i]
                black_pixels = np.sum(col < 40)
                white_pixels = np.sum(col > 220)
                total_pixels = height
                if (black_pixels + white_pixels) / total_pixels < 0.8:
                    return i
            return max_distance
            
        elif direction == 'right':
            for i in range(max_distance):
                col = gray_img[:, width - 1 - i]
                black_pixels = np.sum(col < 40)
                white_pixels = np.sum(col > 220)
                total_pixels = height
                if (black_pixels + white_pixels) / total_pixels < 0.8:
                    return width - i
            return width - max_distance
            
    def resize_to_target_ratio(self, img_array, target_ratio=None):
        """将图片调整到目标比例，保持内容不变形"""
        if target_ratio is None:
            return img_array
            
        height, width = img_array.shape[:2]
        target_width, target_height = target_ratio
        
        current_ratio = width / height
        target_ratio_value = target_width / target_height
        
        if current_ratio > target_ratio_value:
            new_width = int(height * target_ratio_value)
            x_start = (width - new_width) // 2
            cropped = img_array[:, x_start:x_start + new_width]
        else:
            new_height = int(width / target_ratio_value)
            y_start = (height - new_height) // 2
            cropped = img_array[y_start:y_start + new_height, :]
        
        return cropped
        
    def save_cropped_images(self):
        """保存切分后的图片"""
        if not self.current_image_data:
            return
            
        self.status_var.set("💾 正在保存图片...")
        saved_count = 0
        
        for img_data in self.current_image_data['images']:
            filename = f"{img_data['id']}.png"
            filepath = os.path.join(self.cropped_folder, filename)
            img_data['image'].save(filepath)
            saved_count += 1
            
        self.status_var.set(f"✅ 已保存 {saved_count} 张图片到 {self.cropped_folder}")
        messagebox.showinfo("完成", f"已保存 {saved_count} 张图片\n保存位置: {self.cropped_folder}")
        
    def new_batch(self):
        """开始新批次"""
        self.current_batch += 1
        self.batch_label.config(text=f"批次 {self.current_batch}")
        self.status_var.set(f"🆕 开始新批次 {self.current_batch}")
        
        # 清空当前显示
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # 重新显示欢迎界面
        self.create_welcome_screen()
            
        # 重置按钮状态
        self.process_btn.config(state="disabled")
        self.save_btn.config(state="disabled")
        self.current_image_data = None


def main():
    root = TkinterDnD.Tk()
    # 设置为customtkinter样式
    root.option_add("*Font", "Microsoft YaHei UI 10")
    app = ModernImageCutterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()