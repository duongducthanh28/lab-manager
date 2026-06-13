# Lab Manager - Hệ thống quản lý phòng máy Lab

## Giới thiệu

Lab Manager là một phần mềm quản lý phòng máy lab với các tính năng:

- **Bật/Tắt máy từ xa** (Wake On LAN - WOL)
- **Quản lý ứng dụng**: Chạy, dừng ứng dụng trên client
- **Quản lý file**: Gửi file hoặc folder đến một hoặc nhiều client
- **Quản lý tiến trình**: Xem danh sách tiến trình, kết thúc tiến trình
- **Quản lý hệ thống**: Lấy thông tin hệ thống, thực thi lệnh shell

## Kiến trúc

```
Server (Flask + SocketIO)
   ├── Quản lý client
   ├── Gửi lệnh
   └── Nhận phản hồi

Client Agent (SocketIO Client)
   ├── Kết nối đến server
   ├── Nhận lệnh
   └── Thực thi lệnh
```

## Cài đặt

### 1. Clone hoặc tải mã nguồn

```bash
cd d:\Code\python\lab-manager
```

### 2. Tạo virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 4. Cấu hình

Sao chép `.env.example` thành `.env` và sửa các giá trị:

```bash
cp .env.example .env
```

## Sử dụng

### Chạy Server

```bash
python -m server.main
```

Server sẽ chạy trên `http://localhost:5000`

### Chạy Client Agent

```bash
python -m client.agent http://localhost:5000 "ClientName"
```

Ví dụ:
```bash
python -m client.agent http://192.168.1.100:5000 "Lab-PC-01"
```

### Sử dụng CLI

```bash
# Liệt kê tất cả client
python cli.py --server http://localhost:5000 list

# Tắt máy
python cli.py --server http://localhost:5000 shutdown all

# Khởi động lại
python cli.py --server http://localhost:5000 reboot all --delay 30

# Chạy ứng dụng
python cli.py --server http://localhost:5000 run all --app "C:\Program Files\App\app.exe" --args "arg1 arg2"

# Gửi file
python cli.py --server http://localhost:5000 sendfile all --source "C:\file.txt" --dest "C:\Destination\file.txt"

# Gửi thư mục
python cli.py --server http://localhost:5000 sendfolder all --source "C:\source_folder" --dest "C:\destination_folder"

# Gửi WOL
python cli.py --server http://localhost:5000 wol "AA:BB:CC:DD:EE:FF"

# Lấy thông tin hệ thống
python cli.py --server http://localhost:5000 sysinfo all
```

## API Endpoints

### REST API

- `GET /api/clients` - Lấy danh sách tất cả client
- `GET /api/clients/<client_id>` - Lấy thông tin chi tiết client
- `GET /api/clients/<client_id>/history` - Lấy lịch sử lệnh
- `POST /api/command/shutdown` - Tắt máy
- `POST /api/command/reboot` - Khởi động lại
- `POST /api/command/run-app` - Chạy ứng dụng
- `POST /api/command/send-file` - Gửi file
- `POST /api/command/send-folder` - Gửi thư mục
- `POST /api/command/wol` - Gửi WOL packet
- `POST /api/command/list-processes` - Liệt kê tiến trình
- `POST /api/command/system-info` - Lấy thông tin hệ thống
- `POST /api/command/execute` - Thực thi lệnh

### SocketIO Events

**Client -> Server:**
- `register` - Đăng ký client
- `response` - Gửi phản hồi về lệnh
- `ping` - Ping server
- `disconnect` - Ngắt kết nối

**Server -> Client:**
- `command` - Gửi lệnh đến client
- `ping` - Ping client
- `acknowledge` - Xác nhận đăng ký

## Cấu trúc thư mục

```
lab-manager/
├── server/
│   ├── main.py           # Server chính
│   ├── client_manager.py # Quản lý client
│   └── __init__.py
├── client/
│   ├── agent.py          # Client agent
│   ├── command_executor.py # Thực thi lệnh
│   ├── file_handler.py   # Xử lý file
│   ├── wol.py            # WOL
│   └── __init__.py
├── shared/
│   ├── protocol.py       # Giao thức
│   ├── utils.py          # Hàm tiện ích
│   └── __init__.py
├── config/
│   ├── config.py
│   └── __init__.py
├── cli.py                # Command-line interface
├── requirements.txt
├── .env.example
└── README.md
```

## Ví dụ sử dụng

### Quản lý toàn bộ phòng máy

```bash
# 1. Tắt tất cả máy
python cli.py shutdown all --delay 60

# 2. Chạy update script trên tất cả máy
python cli.py run all --app "C:\Scripts\update.exe"

# 3. Gửi dữ liệu đến tất cả máy
python cli.py sendfolder all --source "D:\NewData" --dest "C:\Data"

# 4. Khởi động lại tất cả máy
python cli.py reboot all --delay 30
```

### Quản lý máy cụ thể

```bash
# Lấy danh sách client
python cli.py list

# Tắt máy cụ thể
python cli.py shutdown "client-id-here"

# Lấy thông tin hệ thống máy cụ thể
python cli.py sysinfo "client-id-here"
```

## Tính năng nâng cao (cần phát triển thêm)

- [ ] Web UI để quản lý client
- [ ] Lưu trữ dữ liệu vào database
- [ ] Xác thực và phân quyền
- [ ] Lịch sử lệnh chi tiết
- [ ] Thông báo khi máy offline/online
- [ ] Remote desktop
- [ ] Cài đặt phần mềm tự động
- [ ] Backup dữ liệu

## Lỗi thường gặp

### Không kết nối được đến server

- Kiểm tra server có đang chạy không
- Kiểm tra firewall
- Kiểm tra URL server có đúng không

### WOL không hoạt động

- Kiểm tra MAC address có đúng không
- Kiểm tra máy có hỗ trợ WOL không (BIOS)
- Kiểm tra broadcast address có đúng không

### Lệnh không thực thi được trên client

- Kiểm tra path có đúng không
- Kiểm tra quyền hạn
- Xem log client để chi tiết lỗi

## Bảo mật

- Thay đổi `SECRET_KEY` trong file `.env` trước khi deploy
- Sử dụng SSL/TLS để bảo vệ giao tiếp
- Thêm xác thực và phân quyền
- Giới hạn các lệnh có thể thực thi

## Đóng góp

Vui lòng tạo issue hoặc pull request để đóng góp

## License

MIT
