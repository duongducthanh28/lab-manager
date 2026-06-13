"""
Tạo tệp thống kê cấu trúc dự án
"""
import os
import json

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

def create_project_structure_doc():
    """Tạo document mô tả cấu trúc dự án"""
    
    structure = {
        "project_name": "Lab Manager",
        "description": "Hệ thống quản lý phòng máy lab từ xa",
        "structure": {
            "server/": {
                "description": "Phía server - Quản lý client và gửi lệnh",
                "files": {
                    "main.py": "Server chính (Flask + SocketIO)",
                    "client_manager.py": "Quản lý thông tin và trạng thái client",
                    "__init__.py": "Package init"
                }
            },
            "client/": {
                "description": "Phía client - Agent chạy trên máy client",
                "files": {
                    "agent.py": "Client agent - kết nối và nhận lệnh từ server",
                    "command_executor.py": "Thực thi các lệnh hệ thống",
                    "file_handler.py": "Xử lý transfer file và folder",
                    "wol.py": "Hỗ trợ Wake On LAN",
                    "__init__.py": "Package init"
                }
            },
            "shared/": {
                "description": "Các module dùng chung",
                "files": {
                    "protocol.py": "Định nghĩa giao thức và lệnh",
                    "utils.py": "Các hàm tiện ích chung",
                    "__init__.py": "Package init"
                }
            },
            "config/": {
                "description": "Cấu hình của ứng dụng",
                "files": {
                    "config.py": "Các biến cấu hình",
                    "__init__.py": "Package init"
                }
            },
            "root": {
                "description": "Các file ở root folder",
                "files": {
                    "cli.py": "Command-line interface để quản lý từ terminal",
                    "api_client.py": "Python API client để tích hợp vào ứng dụng khác",
                    "test.py": "Script kiểm tra hệ thống",
                    "start_server.bat": "Script chạy server (Windows)",
                    "start_client.bat": "Script chạy client (Windows)",
                    "start_server.sh": "Script chạy server (Linux/Mac)",
                    "start_client.sh": "Script chạy client (Linux/Mac)",
                    "requirements.txt": "Danh sách dependencies",
                    ".env.example": "Ví dụ file cấu hình",
                    "README.md": "Tài liệu hướng dẫn chi tiết",
                    "QUICKSTART.md": "Hướng dẫn bắt đầu nhanh"
                }
            }
        },
        "technologies": [
            "Python 3.7+",
            "Flask - Web framework",
            "Flask-SocketIO - WebSocket communication",
            "psutil - Quản lý tiến trình",
            "paramiko - SSH support (tùy chọn)"
        ],
        "features": [
            "Wake On LAN (WOL) - Bật máy từ xa",
            "Shutdown/Reboot - Tắt/khởi động lại từ xa",
            "Quản lý ứng dụng - Chạy/dừng ứng dụng",
            "Quản lý file - Gửi file hoặc folder",
            "Quản lý tiến trình - Liệt kê, kết thúc tiến trình",
            "Thông tin hệ thống - Lấy thông tin CPU, RAM, Disk",
            "Lệnh shell - Thực thi lệnh tùy ý",
            "CLI - Giao diện dòng lệnh",
            "REST API - API để tích hợp",
            "SocketIO - Real-time communication"
        ],
        "usage_examples": {
            "cli": [
                "python cli.py list - Liệt kê client",
                "python cli.py shutdown all - Tắt tất cả máy",
                "python cli.py run all --app 'notepad.exe' - Chạy ứng dụng",
                "python cli.py sendfile all --source 'file.txt' --dest 'D:\\file.txt' - Gửi file"
            ],
            "api": [
                "from api_client import LabManagerAPIClient",
                "client = LabManagerAPIClient('http://localhost:5000')",
                "client.shutdown(['all'], 60)",
                "client.send_file('C:\\file.txt', 'D:\\file.txt')"
            ],
            "server": [
                "python -m server.main - Chạy server"
            ],
            "client": [
                "python -m client.agent http://localhost:5000 'ClientName' - Chạy client agent"
            ]
        }
    }
    
    return structure

def print_structure():
    """In ra cấu trúc dự án"""
    structure = create_project_structure_doc()
    
    print("=" * 80)
    print(f"PROJECT: {structure['project_name']}")
    print(f"DESCRIPTION: {structure['description']}")
    print("=" * 80)
    
    print("\n📁 DIRECTORY STRUCTURE:\n")
    for dir_name, info in structure['structure'].items():
        if dir_name != 'root':
            print(f"  📂 {dir_name}")
            print(f"     {info['description']}")
            for file_name, desc in info['files'].items():
                print(f"       📄 {file_name}: {desc}")
        else:
            print(f"\n  📋 ROOT FILES:")
            for file_name, desc in info['files'].items():
                print(f"       📄 {file_name}: {desc}")
    
    print("\n\n🔧 TECHNOLOGIES:")
    for tech in structure['technologies']:
        print(f"   • {tech}")
    
    print("\n\n✨ FEATURES:")
    for feature in structure['features']:
        print(f"   ✓ {feature}")
    
    print("\n\n💻 USAGE EXAMPLES:\n")
    
    print("  CLI:")
    for example in structure['usage_examples']['cli']:
        print(f"    $ {example}")
    
    print("\n  Python API:")
    for example in structure['usage_examples']['api']:
        print(f"    >>> {example}")
    
    print("\n  Server:")
    for example in structure['usage_examples']['server']:
        print(f"    $ {example}")
    
    print("\n  Client Agent:")
    for example in structure['usage_examples']['client']:
        print(f"    $ {example}")
    
    print("\n" + "=" * 80)
    print("For more information, see README.md and QUICKSTART.md")
    print("=" * 80)

if __name__ == '__main__':
    print_structure()
