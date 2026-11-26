@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "%~dp0学习通刷课.ini" (
  echo [提示] 还没建配置：正在从示例复制一份...
  copy "%~dp0学习通刷课.ini.example" "%~dp0学习通刷课.ini" >nul
  echo [请先编辑] %~dp0学习通刷课.ini  里的 key=
  pause & exit /b 1
)
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo [错误] 还没装依赖，先运行 安装依赖.bat
  pause & exit /b 1
)
echo 使用配置: %~dp0学习通刷课.ini
echo.
"%~dp0.venv\Scripts\python.exe" main.py -c "%~dp0学习通刷课.ini" %*
echo.
echo ===== 程序已退出 =====
pause
