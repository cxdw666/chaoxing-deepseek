@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在创建虚拟环境并安装依赖（首次约 1-3 分钟，走清华源）...
where py >nul 2>nul && (py -3 -m venv .venv) || (python -m venv .venv)
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo [错误] 创建虚拟环境失败，请先安装 Python 3.11+ 并加入 PATH
  pause & exit /b 1
)
"%~dp0.venv\Scripts\python.exe" -m pip install -U pip -i https://pypi.tuna.tsinghua.edu.cn/simple
"%~dp0.venv\Scripts\python.exe" -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.
echo 安装完成。接下来：复制 学习通刷课.ini.example 为 学习通刷课.ini 并填 key，然后双击 启动刷课.bat
pause
