@echo off
echo ========================================
echo       9宫格图片切割工具 v2.0
echo ========================================
echo.
echo 功能特性:
echo - 智能边框检测与处理
echo - 支持16:9、4:3、1:1等多种比例
echo - 批量处理与会话管理
echo - 拖拽上传支持
echo.
echo 正在启动程序...
echo.

python image_cutter.py

if errorlevel 1 (
    echo.
    echo 程序启动失败，请检查:
    echo 1. Python环境是否正确安装
    echo 2. 依赖包是否安装完整: pip install -r requirements.txt
    echo 3. 是否有足够的系统权限
    echo.
    pause
)