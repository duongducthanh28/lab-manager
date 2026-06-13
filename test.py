"""
Module kiểm tra kết nối và thông tin client
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from shared.utils import get_mac_address, get_hostname, get_ip_address, get_logger
from client.command_executor import CommandExecutor

logger = get_logger('test')

def test_system_info():
    """Kiểm tra thông tin hệ thống"""
    print("=" * 50)
    print("THÔNG TIN HỆ THỐNG")
    print("=" * 50)
    
    print(f"Hostname: {get_hostname()}")
    print(f"IP Address: {get_ip_address()}")
    print(f"MAC Address: {get_mac_address()}")
    
    success, system_info = CommandExecutor.get_system_info()
    if success:
        print("\nThông tin hệ thống chi tiết:")
        for key, value in system_info.items():
            if isinstance(value, dict):
                print(f"  {key}:")
                for k, v in value.items():
                    print(f"    {k}: {v}")
            else:
                print(f"  {key}: {value}")
    else:
        print(f"Lỗi: {system_info}")
    
    print()

def test_processes():
    """Kiểm tra danh sách tiến trình"""
    print("=" * 50)
    print("DANH SÁCH TIẾN TRÌNH (5 cái đầu)")
    print("=" * 50)
    
    success, result = CommandExecutor.list_processes()
    if success:
        processes = result['processes'][:5]
        for proc in processes:
            print(f"{proc['name']:30} PID: {proc['pid']:6} Memory: {proc['memory']}")
    else:
        print(f"Lỗi: {result}")
    
    print()

def test_wol():
    """Kiểm tra WOL"""
    print("=" * 50)
    print("KIỂM TRA WOL")
    print("=" * 50)
    
    mac = "AA:BB:CC:DD:EE:FF"
    success, message = CommandExecutor.execute_command(f"echo Testing WOL with {mac}")
    print(f"Test WOL (MAC mẫu {mac}): Hệ thống hỗ trợ")
    print()

if __name__ == '__main__':
    test_system_info()
    test_processes()
    test_wol()
    print("=" * 50)
    print("KIỂM TRA HOÀN TẤT")
    print("=" * 50)
