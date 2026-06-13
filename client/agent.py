"""
Client Agent - Chạy trên mỗi máy client để kết nối với server
"""
import socketio
import json
import os
import sys
from typing import Dict, Any
from shared.utils import get_logger, get_mac_address, get_hostname, get_ip_address, get_timestamp, generate_id
from shared.protocol import CommandType, ResponseStatus
from client.command_executor import CommandExecutor
from client.file_handler import FileHandler
from client.wol import WOL

logger = get_logger('client_agent')

class ClientAgent:
    """Agent chạy trên client để kết nối với server"""
    
    def __init__(self, server_url: str = "http://localhost:5000", client_name: str = None):
        """
        Khởi tạo client agent
        
        Args:
            server_url: URL của server
            client_name: Tên của client (nếu None sẽ dùng hostname)
        """
        self.server_url = server_url
        self.client_id = generate_id(12)
        self.client_name = client_name or get_hostname()
        self.hostname = get_hostname()
        self.ip_address = get_ip_address()
        self.mac_address = get_mac_address()
        
        # Khởi tạo socketio client
        self.sio = socketio.Client(
            reconnection=True,
            reconnection_attempts=15,
            reconnection_delay=5,
            reconnection_delay_max=60,
            http_session=None
        )
        
        # Đăng ký các event handler
        self._register_event_handlers()
        
        logger.info(f"Client Agent khởi tạo: {self.client_name} ({self.client_id})")
        logger.info(f"MAC: {self.mac_address}, IP: {self.ip_address}")
    
    def _register_event_handlers(self):
        """Đăng ký các event handler"""
        
        @self.sio.event
        def connect():
            logger.info("Kết nối đến server thành công")
            self._send_registration()
        
        @self.sio.on('disconnect')
        def on_disconnect():
            logger.warning("Mất kết nối với server")
        
        @self.sio.on('command')
        def on_command(data):
            logger.info(f"Nhận lệnh: {data}")
            self._execute_command(data)
        
        @self.sio.on('ping')
        def on_ping(data):
            logger.debug("Nhận ping từ server")
            self.sio.emit('pong', {'timestamp': get_timestamp()})
        
        @self.sio.on('error')
        def on_error(data):
            logger.error(f"Lỗi từ server: {data}")
    
    def _send_registration(self):
        """Gửi thông tin đăng ký đến server"""
        try:
            from client.command_executor import CommandExecutor
            success, system_info = CommandExecutor.get_system_info()
            
            registration_data = {
                'client_id': self.client_id,
                'hostname': self.hostname,
                'client_name': self.client_name,
                'ip_address': self.ip_address,
                'mac_address': self.mac_address,
                'system_info': system_info if success else {}
            }
            
            self.sio.emit('register', registration_data)
            logger.info(f"Đăng ký với server: {registration_data}")
        except Exception as e:
            logger.error(f"Lỗi đăng ký: {e}")
    
    def _execute_command(self, command_data: Dict[str, Any]):
        """Thực thi lệnh từ server"""
        try:
            command_id = command_data.get('command_id')
            command_type = command_data.get('command_type')
            payload = command_data.get('payload', {})
            
            logger.info(f"Thực thi lệnh {command_id}: {command_type}")
            
            success = False
            message = ""
            response_data = {}
            
            # Xử lý các loại lệnh khác nhau
            if command_type == CommandType.SHUTDOWN.value:
                delay = payload.get('delay', 0)
                success, message = CommandExecutor.shutdown(delay)
            
            elif command_type == CommandType.REBOOT.value:
                delay = payload.get('delay', 0)
                success, message = CommandExecutor.reboot(delay)
            
            elif command_type == CommandType.RUN_APPLICATION.value:
                app_path = payload.get('app_path')
                args = payload.get('args', '')
                success, message = CommandExecutor.run_application(app_path, args)
            
            elif command_type == CommandType.KILL_APPLICATION.value:
                process_name = payload.get('process_name')
                success, message = CommandExecutor.kill_process(process_name)
            
            elif command_type == CommandType.LIST_PROCESSES.value:
                success, response_data = CommandExecutor.list_processes()
                message = "Danh sách tiến trình" if success else response_data.get('error', 'Lỗi')
            
            elif command_type == CommandType.GET_SYSTEM_INFO.value:
                success, response_data = CommandExecutor.get_system_info()
                message = "Thông tin hệ thống" if success else response_data.get('error', 'Lỗi')
            
            elif command_type == CommandType.SEND_FILE.value:
                source_path = payload.get('source_path')
                dest_path = payload.get('dest_path')
                success, message = FileHandler.send_file(source_path, dest_path)
            
            elif command_type == CommandType.SEND_FOLDER.value:
                source_path = payload.get('source_path')
                dest_path = payload.get('dest_path')
                success, message = FileHandler.send_folder(source_path, dest_path)
            
            elif command_type == CommandType.DELETE_FILE.value:
                file_path = payload.get('file_path')
                success, message = FileHandler.delete_file(file_path)
            
            elif command_type == CommandType.EXECUTE_COMMAND.value:
                cmd = payload.get('command')
                success, output = CommandExecutor.execute_command(cmd)
                message = "Lệnh thực thi" if success else "Lỗi thực thi lệnh"
                response_data = {'output': output}
            
            elif command_type == CommandType.WAKE_ON_LAN.value:
                mac_address = payload.get('mac_address')
                success, message = WOL.send_magic_packet(mac_address)
            
            elif command_type == CommandType.PING.value:
                success = True
                message = "Pong"
            
            else:
                success = False
                message = f"Loại lệnh không xác định: {command_type}"
            
            # Gửi phản hồi
            self._send_response(command_id, success, message, response_data)
            
        except Exception as e:
            logger.error(f"Lỗi thực thi lệnh: {e}")
            self._send_response(command_data.get('command_id'), False, f"Lỗi: {str(e)}", {})
    
    def _send_response(self, command_id: str, success: bool, message: str, data: Dict = None):
        """Gửi phản hồi về server"""
        try:
            response = {
                'command_id': command_id,
                'client_id': self.client_id,
                'status': ResponseStatus.SUCCESS.value if success else ResponseStatus.ERROR.value,
                'message': message,
                'data': data or {},
                'timestamp': get_timestamp()
            }
            
            self.sio.emit('response', response)
            logger.info(f"Gửi phản hồi: {response}")
        except Exception as e:
            logger.error(f"Lỗi gửi phản hồi: {e}")
    
    def connect(self):
        """Kết nối đến server"""
        try:
            logger.info(f"Kết nối đến server: {self.server_url}")
            self.sio.connect(self.server_url)
            self.sio.wait()
        except Exception as e:
            logger.error(f"Lỗi kết nối: {e}")
            # Thử kết nối lại sau 5 giây
            import time
            time.sleep(5)
            self.connect()
    
    def disconnect(self):
        """Ngắt kết nối"""
        try:
            self.sio.disconnect()
            logger.info("Ngắt kết nối")
        except Exception as e:
            logger.error(f"Lỗi ngắt kết nối: {e}")

if __name__ == '__main__':
    # Đọc URL server từ argument hoặc config
    server_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"
    client_name = sys.argv[2] if len(sys.argv) > 2 else None
    
    agent = ClientAgent(server_url, client_name)
    agent.connect()
