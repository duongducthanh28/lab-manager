"""
Các hàm tiện ích chung
"""
import os
import hashlib
import json
from datetime import datetime
from typing import Dict, Any
import logging

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def get_logger(name):
    """Lấy logger"""
    return logging.getLogger(name)

def generate_id(length: int = 8) -> str:
    """Tạo ID ngẫu nhiên"""
    import random
    import string
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def get_timestamp() -> str:
    """Lấy timestamp hiện tại"""
    return datetime.now().isoformat()

# def get_mac_address(ip_address: str = None) -> str:
#     """Lấy MAC address của máy"""
#     import subprocess
#     try:
#         if os.name == 'nt':  # Windows
#             result = subprocess.run(['getmac'], capture_output=True, text=True)
#             mac = result.stdout.split()[0]
#             return mac.replace('-', ':').lower()
#         else:  # Linux/Mac
#             import uuid
#             mac = uuid.UUID(int=uuid.getnode()).hex[-12:]
#             return ':'.join([mac[i:i+2] for i in range(0, 12, 2)])
#     except Exception as e:
#         get_logger('utils').error(f"Lỗi lấy MAC address: {e}")
#         return "00:00:00:00:00:00"

def get_mac_address() -> str:
    """Lấy MAC address của máy"""
#   import os
    import psutil
    import socket
    
    ipv4 = get_ip_address()

    for iface, addrs in psutil.net_if_addrs().items():
        mac = None
        ip = None

        for addr in addrs:
            if addr.family == socket.AF_INET:
                ip = addr.address
            elif addr.family == psutil.AF_LINK:
                mac = addr.address

        # Card đang UP + có IPv4 thật
        if ip == ipv4 and mac:
            # return mac.lower()
            return mac.replace('-', ':').lower()
    return "00:00:00:00:00:00"

def get_hostname() -> str:
    """Lấy hostname của máy"""
    import socket
    try:
        return socket.gethostname()
    except Exception as e:
        get_logger('utils').error(f"Lỗi lấy hostname: {e}")
        return "unknown"

# def get_ip_address() -> str:
#     """Lấy IP address của máy"""
#     import socket
#     try:
#         hostname = socket.gethostname()
#         ip = socket.gethostbyname(hostname)
#         return ip
#     except Exception as e:
#         get_logger('utils').error(f"Lỗi lấy IP: {e}")
#         return "0.0.0.0"




def get_ip_address() -> str:
    """Lấy IP address của máy"""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Không gửi data, chỉ hỏi OS: "mày dùng NIC nào?"
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()


def hash_file(file_path: str, algorithm: str = 'sha256') -> str:
    """Hash một file"""
    hasher = hashlib.new(algorithm)
    try:
        with open(file_path, 'rb') as f:
            while True:
                data = f.read(65536)  # 64kb chunks
                if not data:
                    break
                hasher.update(data)
        return hasher.hexdigest()
    except Exception as e:
        get_logger('utils').error(f"Lỗi hash file: {e}")
        return ""

def format_bytes(bytes_size: int) -> str:
    """Chuyển đổi bytes thành định dạng dễ đọc"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"

def ensure_directory(path: str) -> bool:
    """Tạo thư mục nếu không tồn tại"""
    try:
        if not os.path.exists(path):
            os.makedirs(path)
        return True
    except Exception as e:
        get_logger('utils').error(f"Lỗi tạo thư mục: {e}")
        return False

def read_json_file(file_path: str) -> Dict:
    """Đọc file JSON"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        get_logger('utils').error(f"Lỗi đọc JSON: {e}")
        return {}

def write_json_file(file_path: str, data: Dict) -> bool:
    """Ghi file JSON"""
    try:
        ensure_directory(os.path.dirname(file_path))
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        get_logger('utils').error(f"Lỗi ghi JSON: {e}")
        return False
