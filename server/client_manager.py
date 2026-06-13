"""
Module quản lý các client kết nối đến server
"""
from datetime import datetime
from typing import Dict, List, Optional
import json
from shared.utils import get_logger

logger = get_logger('client_manager')

class ClientInfo:
    """Thông tin về một client"""
    def __init__(self, client_id: str, hostname: str, ip_address: str, mac_address: str):
        self.client_id = client_id
        self.hostname = hostname
        self.ip_address = ip_address
        self.mac_address = mac_address
        self.last_seen = datetime.now()
        self.is_online = True
        self.status = "online"
        self.system_info = {}
        
    def update_last_seen(self):
        """Cập nhật thời gian nhìn thấy client cuối cùng"""
        self.last_seen = datetime.now()
        
    def to_dict(self):
        """Chuyển đổi thành dict"""
        return {
            'client_id': self.client_id,
            'hostname': self.hostname,
            'ip_address': self.ip_address,
            'mac_address': self.mac_address,
            'last_seen': self.last_seen.isoformat(),
            'is_online': self.is_online,
            'status': self.status,
            'system_info': self.system_info
        }

class ClientManager:
    """Quản lý các client"""
    def __init__(self):
        self.clients: Dict[str, ClientInfo] = {}
        self.commands_history: Dict[str, List] = {}  # lịch sử lệnh
        
    def register_client(self, client_id: str, hostname: str, ip_address: str, 
                       mac_address: str) -> ClientInfo:
        """Đăng ký một client mới"""
        if client_id not in self.clients:
            client = ClientInfo(client_id, hostname, ip_address, mac_address)
            self.clients[client_id] = client
            logger.info(f"Đăng ký client mới: {client_id} ({hostname})")
            return client
        else:
            # Cập nhật thông tin nếu client đã tồn tại
            self.clients[client_id].update_last_seen()
            return self.clients[client_id]
    
    def get_client(self, client_id: str) -> Optional[ClientInfo]:
        """Lấy thông tin client"""
        return self.clients.get(client_id)
    
    def get_all_clients(self) -> Dict[str, ClientInfo]:
        """Lấy tất cả client"""
        return self.clients
    
    def get_online_clients(self) -> Dict[str, ClientInfo]:
        """Lấy tất cả client đang online"""
        return {cid: client for cid, client in self.clients.items() if client.is_online}
    
    def update_client_status(self, client_id: str, status: str, is_online: bool = True):
        """Cập nhật trạng thái client"""
        if client_id in self.clients:
            self.clients[client_id].status = status
            self.clients[client_id].is_online = is_online
            self.clients[client_id].update_last_seen()
            
    def update_client_system_info(self, client_id: str, system_info: dict):
        """Cập nhật thông tin hệ thống của client"""
        if client_id in self.clients:
            self.clients[client_id].system_info = system_info
    
    def remove_client(self, client_id: str) -> bool:
        """Xóa client"""
        if client_id in self.clients:
            del self.clients[client_id]
            logger.info(f"Xóa client: {client_id}")
            return True
        return False
    
    def add_command_to_history(self, client_id: str, command_data: dict):
        """Thêm lệnh vào lịch sử"""
        if client_id not in self.commands_history:
            self.commands_history[client_id] = []
        self.commands_history[client_id].append({
            'timestamp': datetime.now().isoformat(),
            'command': command_data
        })
    
    def get_command_history(self, client_id: str, limit: int = 100) -> List:
        """Lấy lịch sử lệnh của client"""
        if client_id in self.commands_history:
            return self.commands_history[client_id][-limit:]
        return []
    
    def get_client_by_hostname(self, hostname: str) -> Optional[ClientInfo]:
        """Lấy client theo hostname"""
        for client in self.clients.values():
            if client.hostname.lower() == hostname.lower():
                return client
        return None
    
    def get_client_by_mac(self, mac_address: str) -> Optional[ClientInfo]:
        """Lấy client theo MAC address"""
        for client in self.clients.values():
            if client.mac_address.lower() == mac_address.lower():
                return client
        return None
    
    def get_clients_summary(self) -> dict:
        """Lấy tóm tắt thông tin tất cả client"""
        total = len(self.clients)
        online = len(self.get_online_clients())
        offline = total - online
        
        return {
            'total_clients': total,
            'online_clients': online,
            'offline_clients': offline,
            'clients': [client.to_dict() for client in self.clients.values()]
        }
