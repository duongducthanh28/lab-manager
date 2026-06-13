"""
CLI để quản lý Lab Manager Server
"""
import click
import requests
import json
from tabulate import tabulate
from shared.utils import get_logger

logger = get_logger('cli')

class LabManagerCLI:
    """CLI cho Lab Manager"""
    
    def __init__(self, server_url: str = "http://localhost:5000"):
        self.server_url = server_url
    
    def list_clients(self):
        """Liệt kê tất cả client"""
        try:
            response = requests.get(f"{self.server_url}/api/clients")
            data = response.json()
            
            clients = data.get('clients', [])
            if not clients:
                print("Không có client nào")
                return
            
            headers = ['Client ID', 'Hostname', 'IP Address', 'MAC Address', 'Status', 'Last Seen']
            rows = []
            
            for client in clients:
                rows.append([
                    client['client_id'][:12],
                    client['hostname'],
                    client['ip_address'],
                    client['mac_address'],
                    client['status'],
                    client['last_seen'][:19]
                ])
            
            print(tabulate(rows, headers=headers, tablefmt='grid'))
            print(f"\nTổng: {data['total_clients']} | Online: {data['online_clients']} | Offline: {data['offline_clients']}")
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def shutdown_client(self, targets, delay=0):
        """Tắt máy client"""
        try:
            data = {
                'targets': targets if isinstance(targets, list) else [targets],
                'delay': delay
            }
            response = requests.post(f"{self.server_url}/api/command/shutdown", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def reboot_client(self, targets, delay=0):
        """Khởi động lại client"""
        try:
            data = {
                'targets': targets if isinstance(targets, list) else [targets],
                'delay': delay
            }
            response = requests.post(f"{self.server_url}/api/command/reboot", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def run_app(self, targets, app_path, args=""):
        """Chạy ứng dụng trên client"""
        try:
            data = {
                'targets': targets if isinstance(targets, list) else [targets],
                'app_path': app_path,
                'args': args
            }
            response = requests.post(f"{self.server_url}/api/command/run-app", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def send_file(self, targets, source, dest):
        """Gửi file tới client"""
        try:
            data = {
                'targets': targets if isinstance(targets, list) else [targets],
                'source_path': source,
                'dest_path': dest
            }
            response = requests.post(f"{self.server_url}/api/command/send-file", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def send_folder(self, targets, source, dest):
        """Gửi thư mục tới client"""
        try:
            data = {
                'targets': targets if isinstance(targets, list) else [targets],
                'source_path': source,
                'dest_path': dest
            }
            response = requests.post(f"{self.server_url}/api/command/send-folder", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def wol(self, mac_address, broadcast="255.255.255.255", port=9):
        """Gửi WOL magic packet"""
        try:
            data = {
                'mac_address': mac_address,
                'broadcast_address': broadcast,
                'port': port
            }
            response = requests.post(f"{self.server_url}/api/command/wol", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")
    
    def get_system_info(self, targets):
        """Lấy thông tin hệ thống từ client"""
        try:
            data = {
                'targets': targets if isinstance(targets, list) else [targets]
            }
            response = requests.post(f"{self.server_url}/api/command/system-info", json=data)
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"Lỗi: {e}")

# Click CLI
@click.group()
@click.option('--server', default='http://localhost:5000', help='Server URL')
@click.pass_context
def cli(ctx, server):
    """Lab Manager CLI"""
    ctx.ensure_object(dict)
    ctx.obj['cli'] = LabManagerCLI(server)

@cli.command()
@click.pass_context
def list(ctx):
    """Liệt kê tất cả client"""
    ctx.obj['cli'].list_clients()

@cli.command()
@click.argument('targets', nargs=-1, required=True)
@click.option('--delay', default=0, type=int, help='Độ trễ tính bằng giây')
@click.pass_context
def shutdown(ctx, targets, delay):
    """Tắt máy client"""
    target_list = list(targets) if targets != ('all',) else ['all']
    ctx.obj['cli'].shutdown_client(target_list, delay)

@cli.command()
@click.argument('targets', nargs=-1, required=True)
@click.option('--delay', default=0, type=int, help='Độ trễ tính bằng giây')
@click.pass_context
def reboot(ctx, targets, delay):
    """Khởi động lại client"""
    target_list = list(targets) if targets != ('all',) else ['all']
    ctx.obj['cli'].reboot_client(target_list, delay)

@cli.command()
@click.argument('targets', nargs=-1, required=True)
@click.option('--app', required=True, help='Đường dẫn ứng dụng')
@click.option('--args', default='', help='Đối số ứng dụng')
@click.pass_context
def run(ctx, targets, app, args):
    """Chạy ứng dụng trên client"""
    target_list = list(targets) if targets != ('all',) else ['all']
    ctx.obj['cli'].run_app(target_list, app, args)

@cli.command()
@click.argument('targets', nargs=-1, required=True)
@click.option('--source', required=True, help='Đường dẫn file nguồn')
@click.option('--dest', required=True, help='Đường dẫn file đích')
@click.pass_context
def sendfile(ctx, targets, source, dest):
    """Gửi file tới client"""
    target_list = list(targets) if targets != ('all',) else ['all']
    ctx.obj['cli'].send_file(target_list, source, dest)

@cli.command()
@click.argument('targets', nargs=-1, required=True)
@click.option('--source', required=True, help='Đường dẫn thư mục nguồn')
@click.option('--dest', required=True, help='Đường dẫn thư mục đích')
@click.pass_context
def sendfolder(ctx, targets, source, dest):
    """Gửi thư mục tới client"""
    target_list = list(targets) if targets != ('all',) else ['all']
    ctx.obj['cli'].send_folder(target_list, source, dest)

@cli.command()
@click.argument('mac_address')
@click.option('--broadcast', default='255.255.255.255', help='Broadcast address')
@click.option('--port', default=9, type=int, help='WOL port')
@click.pass_context
def wol(ctx, mac_address, broadcast, port):
    """Gửi WOL magic packet"""
    ctx.obj['cli'].wol(mac_address, broadcast, port)

@cli.command()
@click.argument('targets', nargs=-1, required=True)
@click.pass_context
def sysinfo(ctx, targets, ):
    """Lấy thông tin hệ thống từ client"""
    target_list = list(targets) if targets != ('all',) else ['all']
    ctx.obj['cli'].get_system_info(target_list)

if __name__ == '__main__':
    cli(obj={})
