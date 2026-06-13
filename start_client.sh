#!/bin/bash
# Script chạy Lab Manager Client Agent

# Kiểm tra tham số
if [ -z "$1" ]; then
    echo "Cách sử dụng: ./start_client.sh [server_url] [client_name]"
    echo "Ví dụ: ./start_client.sh http://192.168.1.100:5000 Lab-PC-01"
    exit 1
fi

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

# Chạy client
echo "Khởi động client agent..."
if [ -z "$2" ]; then
    python -m client.agent "$1"
else
    python -m client.agent "$1" "$2"
fi
