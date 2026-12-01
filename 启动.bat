@echo off
chcp 65001 >nul
cd /d %~dp0

if not exist "venv\Scripts\pythonw.exe" (
    echo 首次运行，正在创建虚拟环境并安装依赖，请稍候...
    py -3.13 -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    echo 依赖安装完成。
)

rem 用 base 解释器的 pythonw + venv 的 site-packages，避免 venv 启动器产生双进程
set "PYTHONPATH=%~dp0venv\Lib\site-packages"
set "PYW=%~dp0venv\Scripts\pythonw.exe"

set "PYHOME="
for /f "tokens=1* delims==" %%a in ('findstr /b /c:"home" venv\pyvenv.cfg') do (
    for /f "tokens=*" %%c in ("%%b") do set "PYHOME=%%c"
)
if defined PYHOME if exist "%PYHOME%\pythonw.exe" set "PYW=%PYHOME%\pythonw.exe%"

start "" "%PYW%" "%~dp0main.py"
exit
