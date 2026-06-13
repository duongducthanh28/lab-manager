#!/bin/bash
# Script chạy Lab Manager Server

# Kiểm tra venv
if [ ! -d "venv" ]; then
    echo "Tạo virtual environment..."
    python3 -m venv venv
fi

# Kích hoạt venv
source venv/bin/activate

# Cài đặt dependencies
echo "Cài đặt dependencies..."
pip install -q -r requirements.txt

# Chạy server
echo "Khởi động server..."
python -m server.main
