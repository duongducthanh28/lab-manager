# Lab Manager - Hướng Dẫn Bắt Đầu Nhanh

## 1. Cài Đặt

### Trên Windows:

```bash
cd d:\Code\python\lab-manager

# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
venv\Scripts\activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### Trên Linux/Mac:

```bash
cd ~/lab-manager

# Tạo virtual environment
python3 -m venv venv

# Kích hoạt virtual environment
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt
```

## 2. Chạy Server

### Windows:
```bash
python -m server.main
```

Hoặc sử dụng script:
```bash
start_server.bat
```

Server sẽ chạy trên `http://0.0.0.0:5000`

### Linux/Mac:
```bash
python -m server.main
```

Hoặc:
```bash
bash start_server.sh
```

## 3. Chạy Client Agent

Mở terminal khác (giữ server chạy) và chạy:

### Windows:
```bash
venv\Scripts\activate
python -m client.agent http://localhost:5000 "Lab-PC-01"
```

Hoặc:
```bash
start_client.bat http://localhost:5000 Lab-PC-01
```

### Linux/Mac:
```bash
source venv/bin/activate
python -m client.agent http://localhost:5000 "Lab-PC-01"
```

Hoặc:
```bash
bash start_client.sh http://localhost:5000 Lab-PC-01
```

## 4. Kiểm Tra Hệ Thống

```bash
python test.py
```

## 5. Sử Dụng CLI

### Liệt kê tất cả client:
```bash
python cli.py list
```

### Tắt tất cả máy:
```bash
python cli.py shutdown all
```

### Tắt máy sau 60 giây:
```bash
python cli.py shutdown all --delay 60
```

### Khởi động lại tất cả máy:
```bash
python cli.py reboot all
```

### Chạy ứng dụng trên tất cả máy:
```bash
python cli.py run all --app "C:\Program Files\App\app.exe"
```

### Gửi file:
```bash
python cli.py sendfile all --source "C:\file.txt" --dest "D:\file.txt"
```

### Gửi thư mục:
```bash
python cli.py sendfolder all --source "C:\source" --dest "D:\dest"
```

### Gửi WOL packet:
```bash
python cli.py wol "AA:BB:CC:DD:EE:FF"
```

## 6. Sử Dụng Python API

```python
from api_client import LabManagerAPIClient

# Khởi tạo client
client = LabManagerAPIClient("http://localhost:5000")

# Lấy danh sách client
clients = client.get_all_clients()
print(clients)

# Tắt tất cả máy
result = client.shutdown(['all'], delay=60)

# Chạy ứng dụng
result = client.run_application("notepad.exe", ['all'])

# Gửi file
result = client.send_file("C:\\file.txt", "D:\\file.txt")

# Lấy thông tin hệ thống
result = client.get_system_info()
```

## 7. Triển Khai Trên Nhiều Máy

### Bước 1: Cài đặt server trên một máy (máy quản lý)

```bash
# Cấu hình .env
SERVER_HOST=0.0.0.0  # Lắng nghe tất cả các interface
SERVER_PORT=5000

# Chạy server
python -m server.main
```

### Bước 2: Cài đặt client agent trên các máy khác

```bash
# Trên mỗi máy client
# Ví dụ: máy quản lý có IP 192.168.1.100

python -m client.agent http://192.168.1.100:5000 "Lab-PC-01"
python -m client.agent http://192.168.1.100:5000 "Lab-PC-02"
# ... cứ tiếp tục cho các máy khác
```

### Bước 3: Quản lý từ bất kỳ máy nào có CLI

```bash
# Từ bất kỳ máy nào trên mạng
python cli.py --server http://192.168.1.100:5000 list
python cli.py --server http://192.168.1.100:5000 shutdown all
```

## 8. Chạy Client Agent Tự Động (Windows)

Để client agent chạy tự động khi máy khởi động:

1. Tạo file `startup_agent.bat`:
```batch
@echo off
cd D:\Code\python\lab-manager
call venv\Scripts\activate.bat
python -m client.agent http://[SERVER_IP]:5000 "[CLIENT_NAME]"
```

2. Mở Task Scheduler:
   - Tạo task mới
   - Trigger: "At startup"
   - Action: Chạy file `startup_agent.bat`

## 9. Chạy Client Agent Tự Động (Linux)

Thêm vào crontab:

```bash
crontab -e
```

Thêm dòng:
```
@reboot cd /home/user/lab-manager && source venv/bin/activate && python -m client.agent http://[SERVER_IP]:5000 "[CLIENT_NAME]" &
```

## 10. Cấu Hình Nâng Cao

Sửa file `.env`:

```env
# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
DEBUG=False

# Client
CLIENT_SERVER_URL=http://localhost:5000

# Security
SECRET_KEY=change-this-to-something-secure
```

## Các Lệnh Thông Dụng

### Kiểm tra kết nối:
```bash
python cli.py list
```

### Tắt phòng máy:
```bash
python cli.py shutdown all --delay 300  # 5 phút
```

### Khởi động lại phòng máy:
```bash
python cli.py reboot all --delay 60
```

### Cập nhật phần mềm:
```bash
# Gửi installer
python cli.py sendfile all --source "C:\installer.exe" --dest "C:\Temp\installer.exe"

# Chạy installer
python cli.py run all --app "C:\Temp\installer.exe" --args "/silent"
```

### Lấy thông tin tất cả máy:
```bash
python cli.py sysinfo all
```

## Xử Lý Lỗi

### Lỗi: "Không thể kết nối đến server"

```bash
# Kiểm tra server có chạy không
# Kiểm tra firewall
# Kiểm tra URL server
```

### Lỗi: "Client không nhận lệnh"

```bash
# Kiểm tra client agent có chạy không
# Kiểm tra network connectivity
# Xem log của client
```

### Lỗi: "WOL không hoạt động"

```bash
# Kiểm tra MAC address có đúng
# Kiểm tra máy có bật Wake on LAN trong BIOS
# Kiểm tra broadcast address đúng với mạng
```

## Tiếp Theo

1. Đọc [README.md](README.md) để hiểu thêm chi tiết
2. Xem file [api_client.py](api_client.py) để tích hợp vào ứng dụng khác
3. Xem [server/main.py](server/main.py) để tùy chỉnh API

---

**Chúc bạn sử dụng Lab Manager thành công!**
