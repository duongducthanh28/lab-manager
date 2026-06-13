"""
Module xử lý các lệnh và tương tác với hệ thống
"""
import os
import subprocess
import platform
from typing import Dict, Any, Tuple
from shared.utils import get_logger
import psutil

logger = get_logger('command_executor')

class CommandExecutor:
    """Thực thi các lệnh trên client"""
    
    @staticmethod
    def shutdown(delay: int = 0) -> Tuple[bool, str]:
        """Tắt máy tính"""
        try:
            if platform.system() == 'Windows':
                if delay > 0:
                    cmd = f'shutdown /s /t {delay}'
                else:
                    cmd = 'shutdown /s /t 0'
            else:  # Linux/Mac
                if delay > 0:
                    cmd = f'shutdown -h +{delay//60}'
                else:
                    cmd = 'shutdown -h now'
            
            subprocess.Popen(cmd, shell=True)
            return True, f"Lệnh tắt máy được gửi (trễ: {delay}s)"
        except Exception as e:
            logger.error(f"Lỗi tắt máy: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def reboot(delay: int = 0) -> Tuple[bool, str]:
        """Khởi động lại máy"""
        try:
            if platform.system() == 'Windows':
                if delay > 0:
                    cmd = f'shutdown /r /t {delay}'
                else:
                    cmd = 'shutdown /r /t 0'
            else:  # Linux/Mac
                if delay > 0:
                    cmd = f'shutdown -r +{delay//60}'
                else:
                    cmd = 'shutdown -r now'
            
            subprocess.Popen(cmd, shell=True)
            return True, f"Lệnh khởi động lại được gửi (trễ: {delay}s)"
        except Exception as e:
            logger.error(f"Lỗi khởi động lại: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def run_application(app_path: str, args: str = "") -> Tuple[bool, str]:
        """Chạy một ứng dụng"""
        try:
            if not os.path.exists(app_path):
                return False, f"Không tìm thấy ứng dụng: {app_path}"
            
            if platform.system() == 'Windows':
                cmd = f'"{app_path}" {args}'
                subprocess.Popen(cmd, shell=True)
            else:
                cmd = f'"{app_path}" {args}'
                subprocess.Popen(cmd, shell=True)
            
            return True, f"Ứng dụng {app_path} đang chạy"
        except Exception as e:
            logger.error(f"Lỗi chạy ứng dụng: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def kill_process(process_name: str) -> Tuple[bool, str]:
        """Kết thúc một tiến trình"""
        try:
            killed = False
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if process_name.lower() in proc.info['name'].lower():
                        proc.kill()
                        killed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            if killed:
                return True, f"Tiến trình {process_name} đã được kết thúc"
            else:
                return False, f"Không tìm thấy tiến trình {process_name}"
        except Exception as e:
            logger.error(f"Lỗi kết thúc tiến trình: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def list_processes() -> Tuple[bool, Dict[str, Any]]:
        """Liệt kê tất cả tiến trình"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
                try:
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'memory': f"{proc.info['memory_percent']:.2f}%"
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return True, {'processes': processes, 'count': len(processes)}
        except Exception as e:
            logger.error(f"Lỗi liệt kê tiến trình: {e}")
            return False, {'error': str(e)}
    
    @staticmethod
    def get_system_info() -> Tuple[bool, Dict[str, Any]]:
        """Lấy thông tin hệ thống"""
        try:
            import socket
            hostname = socket.gethostname()
            
            info = {
                'hostname': hostname,
                'platform': platform.system(),
                'platform_version': platform.version(),
                'processor': platform.processor(),
                'cpu_count': psutil.cpu_count(),
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory': {
                    'total': psutil.virtual_memory().total,
                    'available': psutil.virtual_memory().available,
                    'percent': psutil.virtual_memory().percent
                },
                'disk': {
                    'total': psutil.disk_usage('/').total if platform.system() != 'Windows' else psutil.disk_usage('C:').total,
                    'used': psutil.disk_usage('/').used if platform.system() != 'Windows' else psutil.disk_usage('C:').used,
                    'percent': psutil.disk_usage('/').percent if platform.system() != 'Windows' else psutil.disk_usage('C:').percent
                }
            }
            return True, info
        except Exception as e:
            logger.error(f"Lỗi lấy thông tin hệ thống: {e}")
            return False, {'error': str(e)}
    
    @staticmethod
    def execute_command(command: str) -> Tuple[bool, str]:
        """Thực thi một lệnh hệ thống"""
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, result.stderr
        except subprocess.TimeoutExpired:
            return False, "Lệnh hết thời gian chờ"
        except Exception as e:
            logger.error(f"Lỗi thực thi lệnh: {e}")
            return False, f"Lỗi: {str(e)}"
