@echo off
chcp 65001 >nul
echo ========================================
echo 系统监控工具打包脚本
echo ========================================
echo.

echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 并添加到 PATH
    pause
    exit /b 1
)
echo [OK] Python 环境正常

echo.
echo [2/4] 检查依赖包...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 PyInstaller，正在安装...
    pip install pyinstaller
)

pip show pyqt6 >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 PyQt6，正在安装...
    pip install pyqt6
)

pip show psutil >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 psutil，正在安装...
    pip install psutil
)

pip show pyqtgraph >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 pyqtgraph，正在安装...
    pip install pyqtgraph
)
echo [OK] 依赖包检查完成

echo.
echo [3/4] 开始打包...
echo 正在使用 PyInstaller 打包，请稍候...

pyinstaller --onefile --windowed --name "SystemMonitor" --icon=NONE main.py

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [4/4] 整理输出文件...
if exist "dist\SystemMonitor.exe" (
    echo.
    echo ========================================
    echo 打包成功！
    echo ========================================
    echo.
    echo 输出文件: dist\SystemMonitor.exe
    echo.
    echo 使用说明:
    echo   1. 双击 SystemMonitor.exe 运行
    echo   2. 悬浮窗会显示在屏幕上
    echo   3. 拖拽悬浮窗可以移动位置
    echo   4. 双击悬浮窗展开详细面板
    echo   5. 右键悬浮窗或托盘图标可以退出
    echo.
) else (
    echo [错误] 未找到生成的 exe 文件
    pause
    exit /b 1
)

pause
