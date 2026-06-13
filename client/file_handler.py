"""
Module xử lý file transfer
"""
import os
import shutil
from typing import Tuple
from shared.utils import get_logger, ensure_directory, hash_file

logger = get_logger('file_handler')

class FileHandler:
    """Xử lý transfer file và folder"""
    
    @staticmethod
    def send_file(source_path: str, dest_path: str) -> Tuple[bool, str]:
        """Gửi file từ server đến client"""
        try:
            if not os.path.isfile(source_path):
                return False, f"Không tìm thấy file: {source_path}"
            
            # Đảm bảo thư mục đích tồn tại
            dest_dir = os.path.dirname(dest_path)
            ensure_directory(dest_dir)
            
            # Copy file
            shutil.copy2(source_path, dest_path)
            
            # Verify bằng hash
            source_hash = hash_file(source_path)
            dest_hash = hash_file(dest_path)
            
            if source_hash == dest_hash:
                logger.info(f"File transferred: {source_path} -> {dest_path}")
                return True, f"File được gửi thành công: {dest_path}"
            else:
                os.remove(dest_path)
                return False, "File transfer không hợp lệ (hash không khớp)"
        except Exception as e:
            logger.error(f"Lỗi gửi file: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def send_folder(source_path: str, dest_path: str) -> Tuple[bool, str]:
        """Gửi thư mục từ server đến client"""
        try:
            if not os.path.isdir(source_path):
                return False, f"Không tìm thấy thư mục: {source_path}"
            
            # Đảm bảo thư mục đích tồn tại
            ensure_directory(dest_path)
            
            # Copy thư mục
            if os.path.exists(dest_path):
                shutil.rmtree(dest_path)
            
            shutil.copytree(source_path, dest_path)
            
            logger.info(f"Folder transferred: {source_path} -> {dest_path}")
            return True, f"Thư mục được gửi thành công: {dest_path}"
        except Exception as e:
            logger.error(f"Lỗi gửi thư mục: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def delete_file(file_path: str) -> Tuple[bool, str]:
        """Xóa file"""
        try:
            if not os.path.exists(file_path):
                return False, f"Không tìm thấy file: {file_path}"
            
            if os.path.isfile(file_path):
                os.remove(file_path)
                return True, f"File đã được xóa: {file_path}"
            else:
                return False, f"Đây không phải file: {file_path}"
        except Exception as e:
            logger.error(f"Lỗi xóa file: {e}")
            return False, f"Lỗi: {str(e)}"
    
    @staticmethod
    def delete_folder(folder_path: str) -> Tuple[bool, str]:
        """Xóa thư mục"""
        try:
            if not os.path.exists(folder_path):
                return False, f"Không tìm thấy thư mục: {folder_path}"
            
            if os.path.isdir(folder_path):
                shutil.rmtree(folder_path)
                return True, f"Thư mục đã được xóa: {folder_path}"
            else:
                return False, f"Đây không phải thư mục: {folder_path}"
        except Exception as e:
            logger.error(f"Lỗi xóa thư mục: {e}")
            return False, f"Lỗi: {str(e)}"
