from PIL import Image, ImageDraw, ImageFont
import numpy as np

def create_realistic_grid_image():
    """创建模拟真实9宫格切分效果的测试图片"""
    
    # 创建基础图片 (900x600，16:9比例)
    img = Image.new('RGB', (900, 600), 'white')
    draw = ImageDraw.Draw(img)
    
    # 定义每个格子的大小和间隔
    cell_width = 298  # 略小于300，模拟间隔
    cell_height = 198  # 略小于200，模拟间隔
    grid_spacing = 2   # 网格线宽度
    
    # 绘制网格线（模拟切分不齐的效果）
    # 垂直线
    for i in range(1, 3):
        x = i * cell_width + i * grid_spacing
        # 绘制不规则的网格线
        for y in range(0, 600, 5):
            offset = np.random.randint(-1, 2)  # 随机偏移-1到1像素
            draw.line([(x + offset, y), (x + offset, min(y + 3, 600))], fill='black', width=grid_spacing)
    
    # 水平线
    for i in range(1, 3):
        y = i * cell_height + i * grid_spacing
        for x in range(0, 900, 5):
            offset = np.random.randint(-1, 2)
            draw.line([(x, y + offset), (min(x + 3, 900), y + offset)], fill='black', width=grid_spacing)
    
    # 在每个格子中添加内容
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()
    
    positions = [
        (149, 99), (449, 99), (749, 99),
        (149, 299), (449, 299), (749, 299),
        (149, 499), (449, 499), (749, 499)
    ]
    
    colors = ['lightblue', 'lightgreen', 'lightyellow', 'lightcoral', 'lightpink']
    
    for i, (x, y) in enumerate(positions, 1):
        # 绘制圆形背景
        color = colors[i % len(colors)]
        draw.ellipse([x-25, y-25, x+25, y+25], fill=color, outline='black')
        # 添加数字
        draw.text((x-8, y-8), str(i), fill='black', font=font)
    
    # 添加一些细边框效果（模拟切分不齐）
    # 第1个格子右边有细黑边
    for y in range(50, 150):
        if y % 3 == 0:  # 每隔3像素画一点
            draw.line([(298, y), (299, y)], fill='black', width=1)
    
    # 第4个格子上边有细白边
    for x in range(100, 200):
        if x % 2 == 0:
            draw.line([(x, 198), (x, 199)], fill='white', width=1)
    
    # 第7个格子右边和下边有细黑边
    for y in range(450, 550):
        if y % 4 == 0:
            draw.line([(298, y), (299, y)], fill='black', width=1)
    for x in range(150, 250):
        if x % 3 == 0:
            draw.line([(x, 398), (x, 399)], fill='black', width=1)
    
    # 第9个格子周围有混合细边框
    for y in range(500, 600, 2):
        draw.line([(598, y), (599, y)], fill='black', width=1)
    for x in range(700, 900, 3):
        draw.line([(x, 398), (x, 399)], fill='white', width=1)
    
    return img

def create_square_grid_with_fine_borders():
    """创建带有细边框的正方形网格图片"""
    
    # 创建基础图片 (600x600)
    img = Image.new('RGB', (600, 600), 'white')
    draw = ImageDraw.Draw(img)
    
    # 格子大小和间隔
    cell_size = 198  # 略小于200
    spacing = 2
    
    # 绘制网格
    for i in range(1, 3):
        # 垂直线
        x = i * cell_size + i * spacing
        draw.line([(x, 0), (x, 600)], fill='black', width=spacing)
        # 水平线
        y = i * cell_size + i * spacing
        draw.line([(0, y), (600, y)], fill='black', width=spacing)
    
    # 添加内容
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except:
        font = ImageFont.load_default()
    
    positions = [
        (99, 99), (299, 99), (499, 99),
        (99, 299), (299, 299), (499, 299),
        (99, 499), (299, 499), (499, 499)
    ]
    
    for i, (x, y) in enumerate(positions, 1):
        # 绘制方形背景
        draw.rectangle([x-20, y-20, x+20, y+20], fill='lightgreen', outline='black')
        # 添加数字
        draw.text((x-8, y-8), str(i), fill='black', font=font)
    
    # 添加细边框效果（1-2像素宽）
    # 第2个格子左边细黑边
    for y in range(50, 150, 2):
        draw.line([(198, y), (199, y)], fill='black', width=1)
    
    # 第5个格子右边细白边
    for y in range(250, 350, 3):
        draw.line([(398, y), (399, y)], fill='white', width=1)
    
    # 第8个格子上边细黑边
    for x in range(250, 350, 2):
        draw.line([(x, 398), (x, 399)], fill='black', width=1)
    
    # 第9个格子左边和上边细边框
    for y in range(450, 550):
        if y % 4 == 0:
            draw.line([(398, y), (399, y)], fill='black', width=1)
    for x in range(450, 550):
        if x % 5 == 0:
            draw.line([(x, 398), (x, 399)], fill='white', width=1)
    
    return img

# 创建测试图片
print("创建真实9宫格效果测试图片...")

img1 = create_realistic_grid_image()
img1.save('test_realistic_16_9.png')
print("真实16:9测试图片已创建: test_realistic_16_9.png")

img2 = create_square_grid_with_fine_borders()
img2.save('test_realistic_1_1.png')
print("真实1:1测试图片已创建: test_realistic_1_1.png")

print("\n这些测试图片模拟了真实的9宫格切分效果，包含:")
print("- 1-2像素宽的细黑边/白边")
print("- 不规则的网格线")
print("- 各种边框组合")
print("- 适合测试精确边框检测功能")