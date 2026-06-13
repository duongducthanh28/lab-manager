"""
Module WOL (Wake On LAN)
"""
import socket
from typing import Tuple
from shared.utils import get_logger

logger = get_logger('wol')

class WOL:
    """Wake On LAN - Bật máy tính từ xa"""
    
    @staticmethod
    def send_magic_packet(mac_address: str, broadcast_address: str = "255.255.255.255", port: int = 9) -> Tuple[bool, str]:
        """
        Gửi magic packet để bật máy tính
        
        Args:
            mac_address: Địa chỉ MAC của máy cần bật (định dạng: "00:11:22:33:44:55")
            broadcast_address: Địa chỉ broadcast (mặc định: 255.255.255.255)
            port: Port gửi (mặc định: 9)
        
        Returns:
            Tuple(success, message)
        """
        try:
            # Validate MAC address
            if not WOL._is_valid_mac(mac_address):
                return False, f"Địa chỉ MAC không hợp lệ: {mac_address}"
            
            # Tạo magic packet
            magic_packet = WOL._create_magic_packet(mac_address)
            
            # Gửi packet
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.sendto(magic_packet, (broadcast_address, port))
            sock.close()
            
            logger.info(f"Magic packet gửi đến {mac_address}")
            return True, f"Magic packet gửi thành công đến {mac_address}"
        except Exception as e:
            logger.error(f"Lỗi gửi magic packet: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def _is_valid_mac(mac_address: str) -> bool:
        """Kiểm tra MAC address có hợp lệ không"""
        import re
        pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
        return re.match(pattern, mac_address) is not None
    
    @staticmethod
    def _create_magic_packet(mac_address: str) -> bytes:
        """Tạo magic packet"""
        # Convert MAC address to bytes
        mac_bytes = bytes.fromhex(mac_address.replace(':', '').replace('-', ''))
        
        # Magic packet: FF FF FF FF FF FF + MAC address repeated 16 times
        magic_packet = b'\xff' * 6 + mac_bytes * 16
        
        return magic_packet
