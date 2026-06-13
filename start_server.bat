@echo off
REM Script chạy Lab Manager Server

setlocal enabledelayedexpansion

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

REM Chạy server
echo Khởi động server...
python -m server.main

pause
