from PIL import Image, ImageDraw, ImageFont
import numpy as np

def create_test_image_with_borders():
    # 创建一个测试图片（900x600像素，16:9比例）
    img = Image.new('RGB', (900, 600), 'white')
    draw = ImageDraw.Draw(img)

    # 绘制3x3网格
    cell_width, cell_height = 300, 200
    for i in range(1, 3):
        # 垂直线
        draw.line([(i * cell_width, 0), (i * cell_width, 600)], fill='black', width=2)
        # 水平线
        draw.line([(0, i * cell_height), (900, i * cell_height)], fill='black', width=2)

    # 在每个格子中添加内容和数字
    positions = [
        (150, 100), (450, 100), (750, 100),
        (150, 300), (450, 300), (750, 300),
        (150, 500), (450, 500), (750, 500)
    ]

    try:
        # 尝试使用系统字体
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        # 如果找不到字体，使用默认字体
        font = ImageFont.load_default()

    for i, (x, y) in enumerate(positions, 1):
        # 绘制圆形背景
        draw.ellipse([x-30, y-30, x+30, y+30], fill='lightblue', outline='black')
        # 添加数字
        draw.text((x-8, y-10), str(i), fill='black', font=font)

    # 在一些格子周围添加黑边来测试检测功能
    # 第2个格子添加黑边（较厚的边框）
    draw.rectangle([(300, 0), (600, 200)], outline='black', width=30)
    
    # 第5个格子添加白边（中等厚度）
    draw.rectangle([(300, 200), (600, 400)], outline='white', width=20)
    
    # 第8个格子添加混合边框（左边黑边，右边白边）
    draw.rectangle([(300, 400), (450, 600)], outline='black', width=25)
    draw.rectangle([(450, 400), (600, 600)], outline='white', width=25)
    
    # 在第3个格子周围添加薄黑边
    draw.rectangle([(600, 0), (900, 200)], outline='black', width=10)

    return img

def create_square_test_image():
    # 创建一个方形测试图片（600x600像素，1:1比例）
    img = Image.new('RGB', (600, 600), 'white')
    draw = ImageDraw.Draw(img)

    # 绘制3x3网格
    cell_size = 200
    for i in range(1, 3):
        # 垂直线
        draw.line([(i * cell_size, 0), (i * cell_size, 600)], fill='black', width=2)
        # 水平线
        draw.line([(0, i * cell_size), (600, i * cell_size)], fill='black', width=2)

    # 在每个格子中添加内容
    positions = [
        (100, 100), (300, 100), (500, 100),
        (100, 300), (300, 300), (500, 300),
        (100, 500), (300, 500), (500, 500)
    ]

    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except:
        font = ImageFont.load_default()

    for i, (x, y) in enumerate(positions, 1):
        # 绘制方形背景
        draw.rectangle([x-25, y-25, x+25, y+25], fill='lightgreen', outline='black')
        # 添加数字
        draw.text((x-8, y-10), str(i), fill='black', font=font)

    # 添加不同类型的边框
    # 第4个格子添加厚黑边
    draw.rectangle([(0, 200), (200, 400)], outline='black', width=40)
    
    # 第9个格子添加白边
    draw.rectangle([(400, 400), (600, 600)], outline='white', width=35)

    return img

# 创建测试图片
img1 = create_test_image_with_borders()
img1.save('test_image_16_9.png')
print("16:9测试图片已创建: test_image_16_9.png")

img2 = create_square_test_image()
img2.save('test_image_1_1.png')
print("1:1测试图片已创建: test_image_1_1.png")

# 也创建一个原来的测试图片作为备用
img1.save('test_image.png')
print("默认测试图片已创建: test_image.png")