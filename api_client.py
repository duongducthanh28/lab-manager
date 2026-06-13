#!/usr/bin/env python3
"""
API Client để tương tác với Lab Manager Server
Dễ dàng tích hợp vào các ứng dụng khác
"""
import requests
import json
from typing import List, Dict, Any, Optional

class LabManagerAPIClient:
    """Client để tương tác với Lab Manager API"""
    
    def __init__(self, server_url: str = "http://localhost:5000"):
        self.server_url = server_url.rstrip('/')
        self.session = requests.Session()
    
    # ============ Quản lý Client ============
    
    def get_all_clients(self) -> Dict[str, Any]:
        """Lấy danh sách tất cả client"""
        response = self.session.get(f"{self.server_url}/api/clients")
        return response.json()
    
    def get_client(self, client_id: str) -> Dict[str, Any]:
        """Lấy thông tin chi tiết một client"""
        response = self.session.get(f"{self.server_url}/api/clients/{client_id}")
        return response.json()
    
    def get_client_history(self, client_id: str, limit: int = 100) -> Dict[str, Any]:
        """Lấy lịch sử lệnh của client"""
        response = self.session.get(
            f"{self.server_url}/api/clients/{client_id}/history",
            params={'limit': limit}
        )
        return response.json()
    
    # ============ Lệnh điều khiển máy ============
    
    def shutdown(self, targets: List[str] = None, delay: int = 0) -> Dict[str, Any]:
        """Tắt máy"""
        if targets is None:
            targets = ['all']
        
        data = {
            'targets': targets if targets else ['all'],
            'delay': delay
        }
        response = self.session.post(f"{self.server_url}/api/command/shutdown", json=data)
        return response.json()
    
    def reboot(self, targets: List[str] = None, delay: int = 0) -> Dict[str, Any]:
        """Khởi động lại máy"""
        if targets is None:
            targets = ['all']
        
        data = {
            'targets': targets if targets else ['all'],
            'delay': delay
        }
        response = self.session.post(f"{self.server_url}/api/command/reboot", json=data)
        return response.json()
    
    # ============ Lệnh ứng dụng ============
    
    def run_application(self, app_path: str, targets: List[str] = None, 
                       args: str = "") -> Dict[str, Any]:
        """Chạy ứng dụng trên client"""
        if targets is None:
            targets = ['all']
        
        data = {
            'targets': targets,
            'app_path': app_path,
            'args': args
        }
        response = self.session.post(f"{self.server_url}/api/command/run-app", json=data)
        return response.json()
    
    # ============ Lệnh file ============
    
    def send_file(self, source_path: str, dest_path: str, 
                 targets: List[str] = None) -> Dict[str, Any]:
        """Gửi file đến client"""
        if targets is None:
            targets = ['all']
        
        data = {
            'targets': targets,
            'source_path': source_path,
            'dest_path': dest_path
        }
        response = self.session.post(f"{self.server_url}/api/command/send-file", json=data)
        return response.json()
    
    def send_folder(self, source_path: str, dest_path: str, 
                   targets: List[str] = None) -> Dict[str, Any]:
        """Gửi thư mục đến client"""
        if targets is None:
            targets = ['all']
        
        data = {
            'targets': targets,
            'source_path': source_path,
            'dest_path': dest_path
        }
        response = self.session.post(f"{self.server_url}/api/command/send-folder", json=data)
        return response.json()
    
    # ============ Lệnh WOL ============
    
    def wake_on_lan(self, mac_address: str, 
                   broadcast_address: str = "255.255.255.255", 
                   port: int = 9) -> Dict[str, Any]:
        """Gửi WOL magic packet"""
        data = {
            'mac_address': mac_address,
            'broadcast_address': broadcast_address,
            'port': port
        }
        response = self.session.post(f"{self.server_url}/api/command/wol", json=data)
        return response.json()
    
    # ============ Lệnh hệ thống ============
    
    def list_processes(self, targets: List[str] = None) -> Dict[str, Any]:
        """Lấy danh sách tiến trình"""
        if targets is None:
            targets = ['all']
        
        data = {'targets': targets}
        response = self.session.post(f"{self.server_url}/api/command/list-processes", json=data)
        return response.json()
    
    def get_system_info(self, targets: List[str] = None) -> Dict[str, Any]:
        """Lấy thông tin hệ thống"""
        if targets is None:
            targets = ['all']
        
        data = {'targets': targets}
        response = self.session.post(f"{self.server_url}/api/command/system-info", json=data)
        return response.json()
    
    def execute_command(self, command: str, targets: List[str] = None) -> Dict[str, Any]:
        """Thực thi lệnh shell"""
        if targets is None:
            targets = ['all']
        
        data = {
            'targets': targets,
            'command': command
        }
        response = self.session.post(f"{self.server_url}/api/command/execute", json=data)
        return response.json()


# Ví dụ sử dụng
if __name__ == '__main__':
    # Khởi tạo client API
    client = LabManagerAPIClient("http://localhost:5000")
    
    # Ví dụ 1: Lấy danh sách client
    print("=== Danh sách Client ===")
    clients = client.get_all_clients()
    print(f"Tổng client: {clients['total_clients']}")
    print(f"Online: {clients['online_clients']}")
    print(f"Offline: {clients['offline_clients']}")
    
    # Ví dụ 2: Lấy thông tin hệ thống của tất cả client
    print("\n=== Lệnh System Info ===")
    result = client.get_system_info(['all'])
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # Ví dụ 3: Gửi file đến client cụ thể
    # result = client.send_file("C:\\file.txt", "D:\\file.txt", ["client-id-1"])
    
    # Ví dụ 4: Chạy ứng dụng trên tất cả client
    # result = client.run_application("notepad.exe", ['all'])
    
    # Ví dụ 5: Tắt tất cả máy với delay 60 giây
    # result = client.shutdown(['all'], 60)
