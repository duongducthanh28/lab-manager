// Lab Manager Dashboard JavaScript

let allClients = [];
let socket = null;
let selectedClientId = null;

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initializeSocket();
    loadClients();
    setInterval(loadClients, 5000); // Refresh every 5 seconds
});

// Initialize SocketIO connection
function initializeSocket() {
    socket = io();
    
    socket.on('connect', function() {
        console.log('Connected to server');
        updateTime();
    });

    socket.on('disconnect', function() {
        console.log('Disconnected from server');
    });

    socket.on('response', function(data) {
        console.log('Response:', data);
        loadClients();
    });
}

// Load clients from API
function loadClients() {
    fetch('/api/clients')
        .then(response => response.json())
        .then(data => {
            allClients = data.clients;
            document.getElementById('total-clients').textContent = data.total_clients;
            document.getElementById('online-clients').textContent = data.online_clients;
            document.getElementById('offline-clients').textContent = data.offline_clients;
            renderClients(allClients);
            updateTime();
        })
        .catch(error => {
            console.error('Error loading clients:', error);
            document.getElementById('clients-container').innerHTML = '<div class="loading">❌ Lỗi tải dữ liệu</div>';
        });
}

// Render clients
function renderClients(clients) {
    const container = document.getElementById('clients-container');
    
    if (clients.length === 0) {
        container.innerHTML = '<div class="loading">Không có client nào kết nối</div>';
        return;
    }

    container.innerHTML = clients.map(client => `
        <div class="client-card ${client.is_online ? 'online' : 'offline'}" onclick="showClientDetail('${client.client_id}')">
            <div class="client-name">
                <span class="client-status ${client.is_online ? 'online' : 'offline'}"></span>
                ${client.hostname}
            </div>
            <div class="client-info">
                <label>IP:</label>
                <span>${client.ip_address}</span>
            </div>
            <div class="client-info">
                <label>MAC:</label>
                <span>${client.mac_address}</span>
            </div>
            <div class="client-info">
                <label>Trạng thái:</label>
                <span>${client.is_online ? '🟢 Online' : '🔴 Offline'}</span>
            </div>
            <div class="client-info">
                <label>Cập nhật:</label>
                <span>${formatTime(client.last_seen)}</span>
            </div>
            <div class="client-actions">
                <button class="btn btn-success btn-small" onclick="event.stopPropagation(); getClientSystemInfo('${client.client_id}')">Thông tin hệ thống</button>
                <button class="btn btn-primary btn-small" onclick="event.stopPropagation(); showClientDetail('${client.client_id}')">Chi tiết</button>
            </div>
        </div>
    `).join('');
}

// Show client detail modal
function showClientDetail(clientId) {
    selectedClientId = clientId;
    const client = allClients.find(c => c.client_id === clientId);
    
    if (!client) return;

    const modal = document.getElementById('detail-modal');
    const modalBody = document.getElementById('modal-body');
    
    document.getElementById('modal-title').textContent = `Chi tiết: ${client.hostname}`;
    
    let systemInfo = '';
    if (client.system_info && Object.keys(client.system_info).length > 0) {
        const info = client.system_info;
        systemInfo = `
            <div><label>CPU:</label> <span>${info.cpu_percent || 'N/A'}%</span></div>
            <div><label>RAM:</label> <span>${info.memory ? info.memory.percent + '%' : 'N/A'}</span></div>
            <div><label>Disk:</label> <span>${info.disk ? info.disk.percent + '%' : 'N/A'}</span></div>
            <div><label>OS:</label> <span>${info.platform || 'N/A'}</span></div>
        `;
    }
    
    modalBody.innerHTML = `
        <div><label>ID:</label> <span>${client.client_id}</span></div>
        <div><label>Hostname:</label> <span>${client.hostname}</span></div>
        <div><label>IP:</label> <span>${client.ip_address}</span></div>
        <div><label>MAC:</label> <span>${client.mac_address}</span></div>
        <div><label>Trạng thái:</label> <span>${client.is_online ? '🟢 Online' : '🔴 Offline'}</span></div>
        <div><label>Cập nhật:</label> <span>${formatTime(client.last_seen)}</span></div>
        ${systemInfo}
    `;
    
    modal.classList.add('show');
}

// Close modal
function closeModal() {
    document.getElementById('detail-modal').classList.remove('show');
    selectedClientId = null;
}

// Filter clients
function filterClients() {
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    const filtered = allClients.filter(client => 
        client.hostname.toLowerCase().includes(searchTerm) ||
        client.ip_address.includes(searchTerm) ||
        client.mac_address.includes(searchTerm)
    );
    renderClients(filtered);
}

// Get client system info
function getClientSystemInfo(clientId) {
    fetch('/api/command/system-info', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: [clientId] })
    })
    .then(response => response.json())
    .then(data => {
        console.log('System info:', data);
        setTimeout(loadClients, 1000);
    })
    .catch(error => console.error('Error:', error));
}

// Shutdown all
function shutdownAll() {
    if (!confirm('Bạn có chắc muốn tắt tất cả máy không?')) return;
    
    const delay = prompt('Nhập độ trễ (giây):', '60');
    if (delay === null) return;
    
    fetch('/api/command/shutdown', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: ['all'], delay: parseInt(delay) })
    })
    .then(response => response.json())
    .then(data => {
        alert(`Lệnh tắt đã gửi đến ${data.sent_count} máy`);
        loadClients();
    })
    .catch(error => console.error('Error:', error));
}

// Reboot all
function rebootAll() {
    if (!confirm('Bạn có chắc muốn khởi động lại tất cả máy không?')) return;
    
    const delay = prompt('Nhập độ trễ (giây):', '30');
    if (delay === null) return;
    
    fetch('/api/command/reboot', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: ['all'], delay: parseInt(delay) })
    })
    .then(response => response.json())
    .then(data => {
        alert(`Lệnh khởi động lại đã gửi đến ${data.sent_count} máy`);
        loadClients();
    })
    .catch(error => console.error('Error:', error));
}

// Shutdown selected client
function shutdownClient() {
    if (!selectedClientId) return;
    
    if (!confirm('Tắt máy này?')) return;
    
    fetch('/api/command/shutdown', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: [selectedClientId], delay: 0 })
    })
    .then(response => response.json())
    .then(data => {
        alert('Lệnh tắt đã gửi');
        closeModal();
        loadClients();
    })
    .catch(error => console.error('Error:', error));
}

// Reboot selected client
function rebootClient() {
    if (!selectedClientId) return;
    
    if (!confirm('Khởi động lại máy này?')) return;
    
    fetch('/api/command/reboot', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: [selectedClientId], delay: 0 })
    })
    .then(response => response.json())
    .then(data => {
        alert('Lệnh khởi động lại đã gửi');
        closeModal();
        loadClients();
    })
    .catch(error => console.error('Error:', error));
}

// Run application
function runApp() {
    if (!selectedClientId) return;
    
    const appPath = prompt('Nhập đường dẫn ứng dụng:');
    if (!appPath) return;
    
    const args = prompt('Nhập đối số (nếu có):');
    
    fetch('/api/command/run-app', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: [selectedClientId], app_path: appPath, args: args || '' })
    })
    .then(response => response.json())
    .then(data => {
        alert('Lệnh chạy ứng dụng đã gửi');
        closeModal();
    })
    .catch(error => console.error('Error:', error));
}

// Get system info for all
function getSystemInfo() {
    fetch('/api/command/system-info', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ targets: ['all'] })
    })
    .then(response => response.json())
    .then(data => {
        alert(`Yêu cầu thông tin hệ thống đã gửi đến ${data.sent_count} máy`);
        setTimeout(loadClients, 2000);
    })
    .catch(error => console.error('Error:', error));
}

// Format time
function formatTime(timeString) {
    const date = new Date(timeString);
    return date.toLocaleString('vi-VN');
}

// Update time
function updateTime() {
    const now = new Date();
    document.getElementById('update-time').textContent = now.toLocaleTimeString('vi-VN');
}
