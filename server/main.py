"""
Server chính - Quản lý toàn bộ phòng máy lab
"""
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit, disconnect
import json
import os
from datetime import datetime
from shared.utils import get_logger, generate_id, get_timestamp, write_json_file, read_json_file
from shared.protocol import Command, CommandType, PayloadExamples
from server.client_manager import ClientManager
from client.wol import WOL

logger = get_logger('server')

# Lấy đường dẫn root của project
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Khởi tạo Flask app
app = Flask(__name__, 
    template_folder=os.path.join(root_dir, 'templates'),
    static_folder=os.path.join(root_dir, 'static'))
app.config['SECRET_KEY'] = 'lab-manager-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Khởi tạo client manager
client_manager = ClientManager()

# Lưu trữ socket id -> client id mapping
socket_to_client = {}

@app.route('/')
def index():
    """Trang chủ - Dashboard"""
    return render_template('index.html')

@app.route('/api/clients')
def get_clients():
    """Lấy danh sách tất cả client"""
    return jsonify(client_manager.get_clients_summary())

@app.route('/api/clients/<client_id>')
def get_client(client_id):
    """Lấy thông tin chi tiết một client"""
    client = client_manager.get_client(client_id)
    if client:
        return jsonify(client.to_dict())
    return jsonify({'error': 'Client not found'}), 404

@app.route('/api/clients/<client_id>/history')
def get_client_history(client_id):
    """Lấy lịch sử lệnh của client"""
    limit = request.args.get('limit', 100, type=int)
    history = client_manager.get_command_history(client_id, limit)
    return jsonify({'client_id': client_id, 'history': history})

@app.route('/api/command/shutdown', methods=['POST'])
def command_shutdown():
    """Gửi lệnh tắt máy"""
    data = request.json
    targets = data.get('targets', [])
    delay = data.get('delay', 0)
    
    return _send_command_to_clients(
        targets,
        CommandType.SHUTDOWN.value,
        PayloadExamples.shutdown(delay)
    )

@app.route('/api/command/reboot', methods=['POST'])
def command_reboot():
    """Gửi lệnh khởi động lại"""
    data = request.json
    targets = data.get('targets', [])
    delay = data.get('delay', 0)
    
    return _send_command_to_clients(
        targets,
        CommandType.REBOOT.value,
        PayloadExamples.shutdown(delay)
    )

@app.route('/api/command/run-app', methods=['POST'])
def command_run_app():
    """Gửi lệnh chạy ứng dụng"""
    data = request.json
    targets = data.get('targets', [])
    app_path = data.get('app_path')
    args = data.get('args', '')
    
    if not app_path:
        return jsonify({'error': 'app_path is required'}), 400
    
    return _send_command_to_clients(
        targets,
        CommandType.RUN_APPLICATION.value,
        PayloadExamples.run_application(app_path, args)
    )

@app.route('/api/command/send-file', methods=['POST'])
def command_send_file():
    """Gửi file đến client"""
    data = request.json
    targets = data.get('targets', [])
    source_path = data.get('source_path')
    dest_path = data.get('dest_path')
    
    if not source_path or not dest_path:
        return jsonify({'error': 'source_path and dest_path are required'}), 400
    
    return _send_command_to_clients(
        targets,
        CommandType.SEND_FILE.value,
        PayloadExamples.send_file(source_path, dest_path)
    )

@app.route('/api/command/send-folder', methods=['POST'])
def command_send_folder():
    """Gửi folder đến client"""
    data = request.json
    targets = data.get('targets', [])
    source_path = data.get('source_path')
    dest_path = data.get('dest_path')
    
    if not source_path or not dest_path:
        return jsonify({'error': 'source_path and dest_path are required'}), 400
    
    return _send_command_to_clients(
        targets,
        CommandType.SEND_FOLDER.value,
        PayloadExamples.send_folder(source_path, dest_path)
    )

@app.route('/api/command/wol', methods=['POST'])
def command_wol():
    """Gửi WOL magic packet"""
    data = request.json
    mac_address = data.get('mac_address')
    broadcast = data.get('broadcast_address', '255.255.255.255')
    port = data.get('port', 9)
    
    if not mac_address:
        return jsonify({'error': 'mac_address is required'}), 400
    
    success, message = WOL.send_magic_packet(mac_address, broadcast, port)
    
    return jsonify({
        'success': success,
        'message': message,
        'mac_address': mac_address
    })

@app.route('/api/command/list-processes', methods=['POST'])
def command_list_processes():
    """Lấy danh sách tiến trình từ client"""
    data = request.json
    targets = data.get('targets', [])
    
    return _send_command_to_clients(
        targets,
        CommandType.LIST_PROCESSES.value,
        {}
    )

@app.route('/api/command/system-info', methods=['POST'])
def command_system_info():
    """Lấy thông tin hệ thống từ client"""
    data = request.json
    targets = data.get('targets', [])
    
    return _send_command_to_clients(
        targets,
        CommandType.GET_SYSTEM_INFO.value,
        {}
    )

@app.route('/api/command/execute', methods=['POST'])
def command_execute():
    """Thực thi lệnh hệ thống trên client"""
    data = request.json
    targets = data.get('targets', [])
    command = data.get('command')
    
    if not command:
        return jsonify({'error': 'command is required'}), 400
    
    return _send_command_to_clients(
        targets,
        CommandType.EXECUTE_COMMAND.value,
        PayloadExamples.execute_command(command)
    )

def _send_command_to_clients(targets, command_type, payload):
    """Gửi lệnh đến các client"""
    command_id = generate_id(16)
    
    # Nếu targets là 'all', gửi đến tất cả client online
    if targets == ['all']:
        targets = [client.client_id for client in client_manager.get_online_clients().values()]
    
    command = Command(
        command_id=command_id,
        command_type=command_type,
        target_clients=targets,
        payload=payload,
        timestamp=get_timestamp()
    )
    
    sent_count = 0
    failed_targets = []
    
    for client_id in targets:
        client = client_manager.get_client(client_id)
        if client:
            # Gửi lệnh qua socketio
            socketio.emit('command', command.to_dict(), room=socket_to_client.get(client_id))
            client_manager.add_command_to_history(client_id, command.to_dict())
            sent_count += 1
        else:
            failed_targets.append(client_id)
    
    return jsonify({
        'command_id': command_id,
        'command_type': command_type,
        'sent_count': sent_count,
        'failed_targets': failed_targets,
        'timestamp': get_timestamp()
    })

# SocketIO Events

@socketio.on('connect')
def on_connect():
    """Client kết nối"""
    logger.info(f"Client kết nối: {request.sid}")
    emit('connected', {'data': 'Connected to server'})

@socketio.on('disconnect')
def on_disconnect():
    """Client ngắt kết nối"""
    logger.info(f"Client ngắt kết nối: {request.sid}")

@socketio.on('register')
def on_client_register(data):
    """Client đăng ký"""
    logger.info(f"Nhận register event từ {request.sid}: {data}")
    client_id = data.get('client_id')
    hostname = data.get('hostname')
    ip_address = data.get('ip_address')
    mac_address = data.get('mac_address')
    system_info = data.get('system_info', {})
    
    # Lưu mapping socket -> client
    socket_to_client[client_id] = request.sid
    
    # Đăng ký client
    client = client_manager.register_client(client_id, hostname, ip_address, mac_address)
    client_manager.update_client_system_info(client_id, system_info)
    
    logger.info(f"Client đã đăng ký: {hostname} ({client_id})")
    
    emit('acknowledge', {
        'status': 'registered',
        'client_id': client_id,
        'message': 'Client registered successfully'
    })

@socketio.on_error()
def socket_error_handler(e):
    """Handle SocketIO errors"""
    logger.error(f"Socket error: {str(e)}")

@socketio.on('message')
def handle_message(msg):
    """Catch all messages"""
    logger.info(f"Message from {request.sid}: {msg}")

@socketio.on('*')
def catch_all(event, *args):
    """Catch all events"""
    logger.info(f"Event from {request.sid}: {event} -> {args}")

@socketio.on('response')
def on_client_response(data):
    """Nhận phản hồi từ client"""
    command_id = data.get('command_id')
    client_id = data.get('client_id')
    status = data.get('status')
    message = data.get('message')
    
    logger.info(f"Phản hồi từ {client_id}: {command_id} - {status}: {message}")
    
    # Cập nhật status client
    client_manager.update_client_status(client_id, status)
    
    # Có thể lưu response vào database nếu cần
    # Ở đây chỉ log lại

@socketio.on('ping')
def on_ping(data):
    """Nhận ping từ client"""
    emit('pong', {'timestamp': get_timestamp()})

@socketio.on('disconnect')
def on_disconnect():
    """Client disconnect"""
    # Tìm client_id từ socket_id
    client_id = None
    for cid, sid in socket_to_client.items():
        if sid == request.sid:
            client_id = cid
            break
    
    if client_id:
        client_manager.update_client_status(client_id, "offline", False)
        del socket_to_client[client_id]
        logger.info(f"Client disconnect: {client_id}")

def main():
    """Hàm main"""
    host = os.environ.get('SERVER_HOST', '0.0.0.0')
    port = int(os.environ.get('SERVER_PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Khởi động server trên {host}:{port}")
    socketio.run(app, host=host, port=port, debug=debug)

if __name__ == '__main__':
    main()
