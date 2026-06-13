"""
File cấu hình cho Lab Manager
"""
import os
from dotenv import load_dotenv

# Load biến từ .env file
load_dotenv()

# Server config
SERVER_HOST = os.getenv('SERVER_HOST', '0.0.0.0')
SERVER_PORT = int(os.getenv('SERVER_PORT', '5000'))
SERVER_DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# Client config
CLIENT_SERVER_URL = os.getenv('CLIENT_SERVER_URL', 'http://localhost:5000')
CLIENT_NAME = os.getenv('CLIENT_NAME', None)

# Database config (nếu muốn sử dụng)
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///lab_manager.db')

# Logging config
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'lab_manager.log')

# Security
SECRET_KEY = os.getenv('SECRET_KEY', 'lab-manager-secret-key-change-in-production')
