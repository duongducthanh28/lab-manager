@echo off
REM Script chạy Lab Manager Client Agent

setlocal enabledelayedexpansion

REM Kiểm tra tham số
if "%1"=="" (
    echo Cách sử dụng: start_client.bat [server_url] [client_name]
    echo Ví dụ: start_client.bat http://192.168.1.100:5000 "Lab-PC-01"
    pause
    exit /b
)

REM Kiểm tra venv
if not exist "venv" (
    echo Tạo virtual environment...
    python -m venv venv
)

REM Kích hoạt venv
call venv\Scripts\activate.bat

REM Cài đặt dependencies
echo Cài đặt dependencies...
pip install -q -r requirements.txt

REM Chạy client
echo Khởi động client agent...
if "%2"=="" (
    python -m client.agent %1
) else (
    python -m client.agent %1 %2
)

pause
