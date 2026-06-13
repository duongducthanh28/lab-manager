"""
Advanced Use Cases - Các ví dụ sử dụng nâng cao của Lab Manager
"""

from api_client import LabManagerAPIClient
import time
from datetime import datetime

class LabManagementScripts:
    """Các script quản lý phòng máy"""
    
    def __init__(self, server_url: str = "http://localhost:5000"):
        self.client = LabManagerAPIClient(server_url)
    
    # ========== Quản lý phòng máy ==========
    
    def safe_shutdown_lab(self, warning_delay: int = 60, shutdown_delay: int = 300):
        """
        Tắt phòng máy an toàn với cảnh báo
        
        Args:
            warning_delay: Thời gian trước khi cảnh báo (giây)
            shutdown_delay: Thời gian trước khi tắt (giây)
        """
        print("[*] Gửi cảnh báo đến tất cả máy...")
        # Chạy cảnh báo
        self.client.execute_command(
            f'powershell "msg * /server:localhost Your computer will shutdown in {shutdown_delay} seconds!"',
            ['all']
        )
        
        print(f"[*] Chờ {warning_delay} giây...")
        time.sleep(warning_delay)
        
        print("[*] Tắt tất cả máy...")
        result = self.client.shutdown(['all'], shutdown_delay)
        print(f"[+] Sent to {result['sent_count']} machines")
        
        return result
    
    def morning_startup_procedure(self):
        """
        Quy trình khởi động sáng - bật máy bằng WOL
        """
        # Các MAC address của máy trong phòng
        mac_addresses = [
            "AA:BB:CC:DD:EE:01",
            "AA:BB:CC:DD:EE:02",
            "AA:BB:CC:DD:EE:03",
        ]
        
        print("[*] Bắt đầu quy trình khởi động sáng...")
        
        for mac in mac_addresses:
            print(f"[*] Bật máy {mac}...")
            self.client.wake_on_lan(mac)
            time.sleep(5)  # Chờ 5 giây giữa các máy
        
        print("[+] Tất cả máy đã bật")
        
        # Chờ máy khởi động
        print("[*] Chờ 30 giây để máy khởi động...")
        time.sleep(30)
        
        print("[*] Lấy thông tin hệ thống...")
        self.client.get_system_info(['all'])
    
    def update_all_machines(self, installer_path: str, dest_path: str = "C:\\Temp"):
        """
        Cập nhật phần mềm trên tất cả máy
        """
        print(f"[*] Gửi installer đến tất cả máy...")
        result = self.client.send_file(installer_path, f"{dest_path}\\installer.exe")
        print(f"[+] Sent to {result['sent_count']} machines")
        
        print("[*] Chạy installer trên tất cả máy...")
        result = self.client.run_application(
            f"{dest_path}\\installer.exe",
            ['all'],
            "/silent /norestart"
        )
        print(f"[+] Installer chạy trên {result['sent_count']} machines")
        
        print("[*] Khởi động lại máy sau 5 phút...")
        self.client.reboot(['all'], 300)
    
    def backup_lab_config(self):
        """
        Sao lưu cấu hình từ tất cả máy
        """
        print("[*] Lấy thông tin từ tất cả máy...")
        clients = self.client.get_all_clients()
        
        backup_data = {
            'timestamp': datetime.now().isoformat(),
            'clients': clients['clients']
        }
        
        import json
        with open(f"lab_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        print("[+] Sao lưu hoàn tất")
        return backup_data
    
    # ========== Kiểm tra sức khỏe hệ thống ==========
    
    def check_lab_health(self):
        """
        Kiểm tra sức khỏe của phòng máy
        """
        print("[*] Kiểm tra sức khỏe phòng máy...")
        
        clients = self.client.get_all_clients()
        
        print(f"\n[TỔNG QUAN]")
        print(f"  Tổng máy: {clients['total_clients']}")
        print(f"  Online: {clients['online_clients']}")
        print(f"  Offline: {clients['offline_clients']}")
        
        print(f"\n[CHI TIẾT MÁY]")
        for client in clients['clients']:
            status = "🟢" if client['is_online'] else "🔴"
            print(f"  {status} {client['hostname']:20} {client['ip_address']:15} {client['status']}")
        
        # Lấy thông tin hệ thống
        print(f"\n[THÔNG TIN HỆ THỐNG]")
        result = self.client.get_system_info(['all'])
        
        return clients
    
    def get_lab_resource_usage(self):
        """
        Lấy thông tin sử dụng tài nguyên của phòng
        """
        print("[*] Lấy thông tin sử dụng tài nguyên...")
        
        clients = self.client.get_all_clients()
        
        total_cpu_usage = 0
        total_memory = 0
        total_memory_usage = 0
        
        for client in clients['clients']:
            if client['is_online'] and client['system_info']:
                info = client['system_info']
                print(f"\n{client['hostname']}:")
                print(f"  CPU: {info.get('cpu_percent', 'N/A')}%")
                print(f"  Memory: {info.get('memory', {}).get('percent', 'N/A')}%")
                print(f"  Disk: {info.get('disk', {}).get('percent', 'N/A')}%")
    
    # ========== Quản lý ứng dụng ==========
    
    def deploy_application(self, app_folder: str, target_path: str = "C:\\Apps"):
        """
        Triển khai ứng dụng đến tất cả máy
        """
        print(f"[*] Triển khai ứng dụng từ {app_folder}...")
        
        # Gửi thư mục
        result = self.client.send_folder(app_folder, target_path)
        print(f"[+] Gửi đến {result['sent_count']} máy")
        
        return result
    
    def kill_application_everywhere(self, app_name: str):
        """
        Kết thúc ứng dụng trên tất cả máy
        """
        print(f"[*] Kết thúc {app_name} trên tất cả máy...")
        
        result = self.client.execute_command(
            f"taskkill /IM {app_name} /F",
            ['all']
        )
        
        print(f"[+] Hoàn tất")
        return result
    
    # ========== Quản lý lặp lại ==========
    
    def scheduled_reboot(self, target_time: str = "22:00"):
        """
        Lên lịch khởi động lại vào thời gian cụ thể
        Cách sử dụng: scheduled_reboot("22:00")
        """
        print(f"[*] Lên lịch khởi động lại vào {target_time}...")
        
        # Sử dụng taskscheduler trên Windows
        command = f'schtasks /create /tn "LabReboot" /tr "shutdown /r /t 0" /sc once /st {target_time}'
        
        self.client.execute_command(command, ['all'])
        print(f"[+] Lên lịch thành công")
    
    def cancel_scheduled_shutdown(self):
        """
        Hủy shutdown đã lên lịch
        """
        print("[*] Hủy shutdown trên tất cả máy...")
        
        if self.client.execute_command("shutdown /a", ['all']):
            print("[+] Shutdown đã hủy")
    
    # ========== Monitoring ==========
    
    def monitor_lab_continuously(self, interval: int = 60, duration: int = 3600):
        """
        Giám sát phòng máy liên tục
        
        Args:
            interval: Khoảng thời gian giữa các lần kiểm tra (giây)
            duration: Thời gian giám sát (giây)
        """
        start_time = time.time()
        check_count = 0
        
        while time.time() - start_time < duration:
            check_count += 1
            print(f"\n[CHECK #{check_count}] {datetime.now().strftime('%H:%M:%S')}")
            
            self.check_lab_health()
            
            print(f"[*] Chờ {interval} giây...")
            time.sleep(interval)
        
        print("[+] Giám sát kết thúc")


# ========== EXAMPLES ==========

if __name__ == '__main__':
    lab = LabManagementScripts("http://localhost:5000")
    
    print("""
    Lab Manager - Advanced Use Cases
    
    1. safe_shutdown_lab()           - Tắt phòng máy an toàn
    2. morning_startup_procedure()   - Quy trình khởi động sáng
    3. update_all_machines()         - Cập nhật phần mềm trên tất cả máy
    4. backup_lab_config()           - Sao lưu cấu hình
    5. check_lab_health()            - Kiểm tra sức khỏe phòng máy
    6. get_lab_resource_usage()      - Lấy thông tin sử dụng tài nguyên
    7. deploy_application()          - Triển khai ứng dụng
    8. kill_application_everywhere() - Kết thúc ứng dụng trên tất cả máy
    9. monitor_lab_continuously()    - Giám sát phòng máy liên tục
    
    EXAMPLES:
    """)
    
    # Ví dụ 1: Kiểm tra sức khỏe
    # lab.check_lab_health()
    
    # Ví dụ 2: Tắt máy an toàn
    # lab.safe_shutdown_lab(warning_delay=10, shutdown_delay=30)
    
    # Ví dụ 3: Cập nhật phần mềm
    # lab.update_all_machines("C:\\installer.exe")
    
    # Ví dụ 4: Triển khai ứng dụng
    # lab.deploy_application("C:\\MyApp", "C:\\Apps\\MyApp")
    
    # Ví dụ 5: Giám sát liên tục
    # lab.monitor_lab_continuously(interval=30, duration=600)
