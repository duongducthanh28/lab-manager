"""
Định nghĩa giao thức giao tiếp server-client
"""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, Optional

class CommandType(Enum):
    """Các loại lệnh từ server"""
    # Quản lý máy
    WAKE_ON_LAN = "wake_on_lan"
    SHUTDOWN = "shutdown"
    REBOOT = "reboot"
    
    # Quản lý ứng dụng
    RUN_APPLICATION = "run_application"
    KILL_APPLICATION = "kill_application"
    LIST_PROCESSES = "list_processes"
    
    # Quản lý file
    SEND_FILE = "send_file"
    SEND_FOLDER = "send_folder"
    DELETE_FILE = "delete_file"
    
    # Quản lý hệ thống
    GET_SYSTEM_INFO = "get_system_info"
    PING = "ping"
    EXECUTE_COMMAND = "execute_command"

class ResponseStatus(Enum):
    """Trạng thái phản hồi"""
    SUCCESS = "success"
    ERROR = "error"
    IN_PROGRESS = "in_progress"

@dataclass
class Command:
    """Cấu trúc một lệnh"""
    command_id: str
    command_type: str
    target_clients: list  # danh sách MAC hoặc hostname
    payload: Dict[str, Any]
    timestamp: str
    
    def to_dict(self):
        return {
            'command_id': self.command_id,
            'command_type': self.command_type,
            'target_clients': self.target_clients,
            'payload': self.payload,
            'timestamp': self.timestamp
        }

@dataclass
class Response:
    """Cấu trúc phản hồi từ client"""
    command_id: str
    client_id: str
    status: str
    message: str
    data: Optional[Dict[str, Any]] = None
    timestamp: str = None
    
    def to_dict(self):
        return {
            'command_id': self.command_id,
            'client_id': self.client_id,
            'status': self.status,
            'message': self.message,
            'data': self.data,
            'timestamp': self.timestamp
        }

# Payload examples
class PayloadExamples:
    """Ví dụ các payload cho lệnh khác nhau"""
    
    @staticmethod
    def run_application(app_path: str, args: str = "") -> Dict:
        return {
            'app_path': app_path,
            'args': args
        }
    
    @staticmethod
    def send_file(source_path: str, dest_path: str) -> Dict:
        return {
            'source_path': source_path,
            'dest_path': dest_path
        }
    
    @staticmethod
    def send_folder(source_path: str, dest_path: str) -> Dict:
        return {
            'source_path': source_path,
            'dest_path': dest_path
        }
    
    @staticmethod
    def wake_on_lan(mac_address: str) -> Dict:
        return {
            'mac_address': mac_address
        }
    
    @staticmethod
    def shutdown(delay: int = 0) -> Dict:
        return {
            'delay': delay
        }
    
    @staticmethod
    def execute_command(command: str) -> Dict:
        return {
            'command': command
        }
