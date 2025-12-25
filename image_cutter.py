import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.font as tkFont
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


class ImageCutterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("9宫格图片拆分工具")
        self.root.geometry("1200x800")
        
        # 设置最小窗口尺寸
        self.root.minsize(800, 600)
        
        # 响应式布局变量
        self.window_width = 1200
        self.window_height = 800
        self.is_compact_mode = False
        
        # 会话管理
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_folder = os.path.abspath(f"session_{self.session_id}")
        self.original_folder = os.path.join(self.session_folder, "originals")
        self.cropped_folder = os.path.join(self.session_folder, "cropped")
        
        # 批次和编号管理
        self.current_batch = 1
        self.total_images = 0  # 总图片数，用于生成连续编号
        
        # 存储处理过的图片信息
        self.processed_images = []
        self.current_image_data = None
        
        # 绑定窗口大小变化事件
        self.root.bind("<Configure>", self.on_window_resize)
        
        # 创建UI
        self.setup_ui()
        self.create_session_folders()
        
    def on_window_resize(self, event):
        """处理窗口大小变化事件"""
        if event.widget == self.root:
            new_width = event.width
            new_height = event.height
            
            # 只有当尺寸显著变化时才更新
            if abs(new_width - self.window_width) > 50 or abs(new_height - self.window_height) > 50:
                self.window_width = new_width
                self.window_height = new_height
                
                # 判断是否为紧凑模式
                old_compact = self.is_compact_mode
                self.is_compact_mode = new_width < 1000
                
                # 如果模式改变，重新布局
                if old_compact != self.is_compact_mode:
                    self.update_responsive_layout()
                    
    def update_responsive_layout(self):
        """更新响应式布局"""
        # 调整工具栏
        self.update_toolbar_layout()
        
        # 更新图片网格
        if hasattr(self, 'current_image_data') and self.current_image_data:
            self.display_cropped_images(self.current_image_data['images'])
            
    def update_toolbar_layout(self):
        """更新工具栏的响应式布局"""
        if self.is_compact_mode:
            # 紧凑模式：隐藏副标题，调整间距和按钮
            if hasattr(self, 'subtitle_label'):
                self.subtitle_label.pack_forget()
            if hasattr(self, 'title_label'):
                self.title_label.configure(font=ctk.CTkFont(family="Arial", size=16))
            if hasattr(self, 'control_frame'):
                self.control_frame.pack(side=tk.LEFT, padx=20, pady=15)
            if hasattr(self, 'button_frame'):
                # 调整按钮大小和间距
                for btn in [self.process_btn, self.save_btn, self.new_batch_btn]:
                    btn.configure(width=80, font=ctk.CTkFont(family="Arial", size=9))
        else:
            # 正常模式
            if hasattr(self, 'subtitle_label'):
                self.subtitle_label.pack()
            if hasattr(self, 'title_label'):
                self.title_label.configure(font=ctk.CTkFont(family="Arial", size=18))
            if hasattr(self, 'control_frame'):
                self.control_frame.pack(side=tk.LEFT, padx=50, pady=15)
            if hasattr(self, 'button_frame'):
                # 恢复按钮大小
                for btn in [self.process_btn, self.save_btn, self.new_batch_btn]:
                    btn.configure(width=100, font=ctk.CTkFont(family="Arial", size=10, weight="bold"))
            
    def create_session_folders(self):
        """创建会话文件夹结构"""
        os.makedirs(self.session_folder, exist_ok=True)
        os.makedirs(self.original_folder, exist_ok=True)
        os.makedirs(self.cropped_folder, exist_ok=True)
        
    def setup_ui(self):
        """设置现代化的UI界面"""
        # 设置主窗口样式
        self.root.configure(bg='#f0f0f0')
        
        # 创建主框架
        main_container = ctk.CTkFrame(self.root, fg_color='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 创建顶部工具栏
        self.create_toolbar(main_container)
        
        # 创建主要内容区域
        content_frame = tk.Frame(main_container, bg='#f0f0f0')
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # 创建拖拽和预览合并区域
        self.create_drop_preview_area(content_frame)
        
        # 创建底部状态栏
        self.create_status_bar(main_container)
        
        # 设置拖拽事件
        self.setup_drag_drop()
        
    def create_toolbar(self, parent):
        """创建现代化响应式工具栏"""
        self.toolbar = tk.Frame(parent, bg='#2c3e50', height=80)
        self.toolbar.pack(fill=tk.X, pady=(0, 10))
        self.toolbar.pack_propagate(False)
        
        # 左侧标题区域
        self.title_frame = tk.Frame(self.toolbar, bg='#2c3e50')
        self.title_frame.pack(side=tk.LEFT, padx=20, pady=15)
        
        self.title_label = ctk.CTkLabel(self.title_frame, text="🎨 9宫格图片拆分工具", 
                                  font=ctk.CTkFont(family="Arial", size=18), 
                                  text_color='white', fg_color='#2c3e50')
        self.title_label.pack()
        
        self.subtitle_label = tk.Label(self.title_frame, text="智能边框检测 · 精确比例调整", 
                                     font=('Arial', 10), 
                                     fg='#ecf0f1', bg='#2c3e50')
        self.subtitle_label.pack()
        
        # 中间控制区域
        self.control_frame = tk.Frame(self.toolbar, bg='#2c3e50')
        self.control_frame.pack(side=tk.LEFT, padx=50, pady=15)
        
        # 批次信息
        batch_info_frame = tk.Frame(self.control_frame, bg='#34495e', relief=tk.RAISED, bd=1)
        batch_info_frame.pack(side=tk.LEFT, padx=10)
        
        self.batch_label = tk.Label(batch_info_frame, text=f"批次 {self.current_batch}", 
                                   font=('Arial', 11, 'bold'), 
                                   fg='white', bg='#34495e')
        self.batch_label.pack(padx=15, pady=5)
        
        self.total_label = tk.Label(batch_info_frame, text=f"已处理 {self.total_images} 张", 
                                   font=('Arial', 9), 
                                   fg='#bdc3c7', bg='#34495e')
        self.total_label.pack(padx=15, pady=(0, 5))
        
        # 比例选择
        ratio_frame = tk.Frame(self.control_frame, bg='#34495e', relief=tk.RAISED, bd=1)
        ratio_frame.pack(side=tk.LEFT, padx=10)
        
        ratio_label = tk.Label(ratio_frame, text="输出比例", 
                              font=('Arial', 9), 
                              fg='#bdc3c7', bg='#34495e')
        ratio_label.pack(padx=15, pady=(5, 2))
        
        ratio_options = ["16:9", "4:3", "1:1", "原始比例"]
        
        self.ratio_combo = ctk.CTkComboBox(ratio_frame, 
                                       values=ratio_options, 
                                       width=80, font=ctk.CTkFont(family="Arial", size=9))
        self.ratio_combo.set("16:9")  # 设置默认值
        self.ratio_combo.pack(padx=15, pady=(0, 5))
        self.ratio_combo.bind("<<ComboboxSelected>>", self.on_ratio_change)
        
        # 右侧操作按钮
        self.button_frame = tk.Frame(self.toolbar, bg='#2c3e50')
        self.button_frame.pack(side=tk.RIGHT, padx=20, pady=15)
        
        # 现代化按钮样式
        self.process_btn = self.create_modern_button(self.button_frame, "🔧 处理黑边", 
                                                    self.process_black_borders, '#3498db', 
                                                    state='disabled')
        self.process_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_btn = self.create_modern_button(self.button_frame, "💾 保存切图", 
                                                 self.save_cropped_images, '#27ae60', 
                                                 state='disabled')
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        self.new_batch_btn = self.create_modern_button(self.button_frame, "📁 新批次", 
                                                      self.new_batch, '#e67e22')
        self.new_batch_btn.pack(side=tk.LEFT, padx=5)
        
    def create_modern_button(self, parent, text, command, color, state='normal'):
        """创建现代化按钮"""
        btn = ctk.CTkButton(parent, text=text, command=command, 
                       font=ctk.CTkFont(family="Arial", size=10, weight="bold"),
                       text_color='white', fg_color=color, 
                       hover_color=self.lighten_color(color),
                       width=100, height=35,
                       cursor='hand2', state=state)
        
        return btn
        
    def lighten_color(self, color):
        """使颜色变亮"""
        color_map = {
            '#3498db': '#5dade2',
            '#27ae60': '#52be80',
            '#e67e22': '#f39c12'
        }
        return color_map.get(color, color)
        
    def darken_color(self, color):
        """使颜色变暗"""
        color_map = {
            '#3498db': '#2980b9',
            '#27ae60': '#229954',
            '#e67e22': '#d35400'
        }
        return color_map.get(color, color)
        
    def create_drop_preview_area(self, parent):
        """创建拖拽和预览合并区域"""
        # 主容器
        main_frame = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建拖拽区域
        self.drop_frame = tk.Frame(main_frame, bg='#ecf0f1', relief=tk.SUNKEN, bd=2)
        self.drop_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 拖拽提示
        self.drop_label = tk.Label(self.drop_frame, 
                                  text="📁 拖拽图片到这里开始处理\n支持 JPG、PNG 格式\n\n或点击选择文件", 
                                  font=('Arial', 14), 
                                  fg='#7f8c8d', bg='#ecf0f1',
                                  justify=tk.CENTER)
        self.drop_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # 添加点击选择文件功能
        self.drop_label.bind("<Button-1>", self.select_file)
        
        # 创建滚动区域用于显示切图
        self.canvas_frame = tk.Frame(self.drop_frame, bg='white')
        self.canvas = ctk.CTkCanvas(self.canvas_frame, bg='white', highlightthickness=0)
        self.scrollbar = ctk.CTkScrollbar(self.canvas_frame, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg='white')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # 初始隐藏滚动区域
        self.canvas_visible = False
        
    def select_file(self, event=None):
        """点击选择文件"""
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png"), ("所有文件", "*.*")]
        )
        if file_path:
            self.load_image(file_path)
            
    def create_status_bar(self, parent):
        """创建现代化状态栏"""
        status_frame = tk.Frame(parent, bg='#34495e', height=40)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        # 状态信息
        self.status_var = tk.StringVar()
        self.status_var.set("✨ 准备就绪 - 拖拽图片开始处理")
        
        status_label = tk.Label(status_frame, textvariable=self.status_var, 
                               font=('Arial', 10), 
                               fg='white', bg='#34495e')
        status_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        # 版本信息
        version_label = tk.Label(status_frame, text="v2.0 - 2025", 
                                font=('Arial', 9), 
                                fg='#95a5a6', bg='#34495e')
        version_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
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
            self.status_var.set("正在加载图片...")
            
            # 确保会话文件夹存在
            self.create_session_folders()
            
            # 验证源文件存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"源文件不存在: {file_path}")
            
            # 打开图片
            image = Image.open(file_path)
            
            # 生成编号
            self.total_images += 1
            image_id = f"{self.current_batch}_{self.total_images}"
            
            # 确保目标文件夹存在
            if not os.path.exists(self.original_folder):
                os.makedirs(self.original_folder, exist_ok=True)
                print(f"创建文件夹: {self.original_folder}")
            
            # 复制原图到会话文件夹
            original_filename = f"{image_id}_original{os.path.splitext(file_path)[1]}"
            original_path = os.path.join(self.original_folder, original_filename)
            
            print(f"复制文件: {file_path} -> {original_path}")
            shutil.copy2(file_path, original_path)
            
            # 验证文件复制成功
            if not os.path.exists(original_path):
                raise FileNotFoundError(f"文件复制失败: {original_path}")
            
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
                    'should_process': has_border,  # 默认处理有黑边的图片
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
            self.process_btn.configure(state="normal")
            self.save_btn.configure(state="normal")
            
            # 更新状态
            self.total_label.configure(text=f"已处理 {self.total_images} 张")
            self.status_var.set(f"📷 已加载图片 {image_id}")
            
        except FileNotFoundError as e:
            error_msg = f"文件未找到: {str(e)}\n\n请检查:\n1. 源文件是否存在\n2. 会话文件夹是否有写入权限\n3. 磁盘空间是否充足"
            messagebox.showerror("文件未找到", error_msg)
            self.status_var.set("文件未找到")
            print(f"详细错误信息: {e}")
        except PermissionError as e:
            error_msg = f"权限错误: {str(e)}\n\n请检查:\n1. 文件夹是否有写入权限\n2. 文件是否被其他程序占用"
            messagebox.showerror("权限错误", error_msg)
            self.status_var.set("权限错误")
        except Exception as e:
            error_msg = f"加载图片失败: {str(e)}\n\n错误类型: {type(e).__name__}"
            messagebox.showerror("错误", error_msg)
            self.status_var.set("加载失败")
            print(f"详细错误信息: {e}")
            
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
        max_border_height = max(2, int(height * 0.05))  # 最多5%高度，但至少2像素
        max_border_width = max(2, int(width * 0.05))    # 最多5%宽度，但至少2像素
        
        # 检查四个边缘，降低阈值以适应细边框
        edge_threshold = 0.8  # 80%的像素必须是黑边或白边
        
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
        
        # 创建边框信息用于后续处理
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
        """显示切分后的图片（响应式布局）"""
        # 隐藏拖拽提示
        self.drop_label.pack_forget()
        
        # 显示滚动区域
        if not self.canvas_visible:
            self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            self.canvas_visible = True
        
        # 清除现有内容
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        # 根据窗口大小确定列数
        if self.is_compact_mode:
            columns = 2  # 紧凑模式使用2列
            card_size = (200, 200)
        else:
            columns = 3  # 正常模式使用3列
            card_size = (180, 180)
            
        # 创建现代化网格显示
        grid_container = tk.Frame(self.scrollable_frame, bg='white')
        grid_container.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        for i, img_data in enumerate(processed_images):
            row = i // columns
            col = i % columns
            
            # 创建现代化图片卡片
            img_card = self.create_image_card(grid_container, img_data, i, card_size)
            img_card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
        # 配置网格权重
        for i in range(columns):
            grid_container.columnconfigure(i, weight=1)
        for i in range((len(processed_images) + columns - 1) // columns):
            grid_container.rowconfigure(i, weight=1)
            
    def create_image_card(self, parent, img_data, index, card_size=(180, 180)):
        """创建现代化图片卡片（支持响应式尺寸）"""
        # 卡片容器
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        
        # 卡片阴影效果
        shadow_frame = tk.Frame(card, bg='#d5dbdb', height=5)
        shadow_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # 图片容器
        img_container = tk.Frame(card, bg='white', relief=tk.SUNKEN, bd=2)
        img_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 显示图片
        display_img = img_data['image'].copy()
        
        # 如果有黑边且需要处理，添加黄色边框
        if img_data['has_border'] and img_data['should_process']:
            draw = ImageDraw.Draw(display_img)
            img_width, img_height = display_img.size
            draw.rectangle([0, 0, img_width-1, img_height-1], outline="#f1c40f", width=4)
        
        # 调整图片大小以适应显示（使用响应式尺寸）
        display_img.thumbnail(card_size, Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(display_img)
        
        # 图片标签
        img_label = tk.Label(img_container, image=photo, bg='white')
        img_label.image = photo  # 保持引用
        img_label.pack(expand=True)
        
        # 信息区域
        info_frame = tk.Frame(card, bg='white')
        info_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # 图片ID
        id_label = tk.Label(info_frame, text=img_data['id'], 
                           font=('Arial', 10, 'bold'), 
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
                                  font=('Arial', 8), 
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
                                  font=('Arial', 8), 
                                  fg=status_color, bg='white')
            status_label.pack()
        
        return card
                
    def toggle_processing(self, index):
        """切换图片的处理状态"""
        if self.current_image_data:
            img_data = self.current_image_data['images'][index]
            img_data['should_process'] = not img_data['should_process']
            self.display_cropped_images(self.current_image_data['images'])
            
    def process_black_borders(self):
        """处理黑边"""
        if not self.current_image_data:
            return
            
        self.status_var.set("正在处理黑边...")
        processed_count = 0
        target_ratio = self.get_target_ratio()
        
        for img_data in self.current_image_data['images']:
            if img_data['should_process'] and img_data['has_border']:
                # 移除黑边/白边并调整比例
                if target_ratio:
                    cropped_img = self.remove_borders(img_data['image'], target_ratio)
                else:
                    # 原始比例，只去除黑边
                    cropped_img = self.remove_borders(img_data['image'], None)
                    
                img_data['image'] = cropped_img
                img_data['has_border'] = False  # 处理后标记为无边框
                processed_count += 1
                
        # 重新显示处理后的图片
        self.display_cropped_images(self.current_image_data['images'])
        
        ratio_text = f" ({self.ratio_combo.get()})" if self.ratio_combo.get() != "原始比例" else ""
        self.status_var.set(f"已处理 {processed_count} 张图片的黑边{ratio_text}")
        messagebox.showinfo("完成", f"已处理 {processed_count} 张图片的黑边{ratio_text}")
        
    def remove_borders(self, image, target_ratio=(16, 9)):
        """移除图片的黑边或白边，并调整到目标比例"""
        # 转换为numpy数组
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
            # 没有边框，直接调整比例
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
            
            # 调整到目标比例
            if target_ratio:
                resized_img = self.resize_to_target_ratio(cropped, target_ratio)
                return Image.fromarray(resized_img)
            else:
                return Image.fromarray(cropped)
        else:
            # 裁剪区域无效，返回原图
            return image
            
    def find_border_end(self, gray_img, direction, max_distance):
        """找到边框的结束位置"""
        height, width = gray_img.shape
        
        if direction == 'top':
            for i in range(max_distance):
                row = gray_img[i, :]
                # 检查这一行是否主要是边框颜色
                black_pixels = np.sum(row < 40)
                white_pixels = np.sum(row > 220)
                total_pixels = width
                if (black_pixels + white_pixels) / total_pixels < 0.8:  # 边框比例低于80%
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
            # 原始比例，不做调整
            return img_array
            
        height, width = img_array.shape[:2]
        target_width, target_height = target_ratio
        
        # 计算当前比例
        current_ratio = width / height
        target_ratio_value = target_width / target_height
        
        if current_ratio > target_ratio_value:
            # 图片比目标比例更宽，需要裁剪左右
            new_width = int(height * target_ratio_value)
            x_start = (width - new_width) // 2
            cropped = img_array[:, x_start:x_start + new_width]
        else:
            # 图片比目标比例更高，需要裁剪上下
            new_height = int(width / target_ratio_value)
            y_start = (height - new_height) // 2
            cropped = img_array[y_start:y_start + new_height, :]
        
        return cropped
        
    def save_cropped_images(self):
        """保存切分后的图片"""
        if not self.current_image_data:
            return
            
        self.status_var.set("正在保存图片...")
        saved_count = 0
        
        for img_data in self.current_image_data['images']:
            filename = f"{img_data['id']}.png"
            filepath = os.path.join(self.cropped_folder, filename)
            img_data['image'].save(filepath)
            saved_count += 1
            
        self.status_var.set(f"已保存 {saved_count} 张图片到 {self.cropped_folder}")
        messagebox.showinfo("完成", f"已保存 {saved_count} 张图片\n保存位置: {self.cropped_folder}")
        
    def on_ratio_change(self, event=None):
        """处理比例选择变化"""
        selected_ratio = self.ratio_combo.get()
        self.status_var.set(f"📐 已选择比例: {selected_ratio}")
        
    def get_target_ratio(self):
        """根据用户选择返回目标比例"""
        ratio_str = self.ratio_combo.get()
        if ratio_str == "16:9":
            return (16, 9)
        elif ratio_str == "4:3":
            return (4, 3)
        elif ratio_str == "1:1":
            return (1, 1)
        else:  # 原始比例
            return None
            
    def new_batch(self):
        """开始新批次"""
        self.current_batch += 1
        self.batch_label.configure(text=f"批次 {self.current_batch}")
        self.status_var.set(f"🆕 开始新批次 {self.current_batch}")
        
        # 清空当前显示
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # 隐藏滚动区域，显示拖拽提示
        if self.canvas_visible:
            self.canvas_frame.pack_forget()
            self.canvas.pack_forget()
            self.scrollbar.pack_forget()
            self.canvas_visible = False
            
        self.drop_label.pack(expand=True)
            
        # 重置按钮状态
        self.process_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        self.current_image_data = None


def main():
    root = TkinterDnD.Tk()
    app = ImageCutterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()