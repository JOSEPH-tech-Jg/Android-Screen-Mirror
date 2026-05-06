import flask
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import secrets
from datetime import datetime
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
DEVICES = {}  # device_id -> Device object
VIEWERS = {}  # viewer_id -> device_id

class Device:
    def __init__(self, device_id, device_name):
        self.device_id = device_id
        self.device_name = device_name
        self.socket_id = None
        self.connected = False
        self.last_frame = None
        self.connected_at = datetime.now().isoformat()
        self.viewers = set()

def generate_device_link(device_id):
    """Generate a link for the device"""
    return f"http://localhost:5000/view/{device_id}"

# Routes
@app.route('/')
def index():
    """Main page - device registration"""
    return render_template('device.html')

@app.route('/viewer')
def viewer():
    """Viewer page - computer sees Android screen"""
    return render_template('viewer.html')

@app.route('/view/<device_id>')
def view_device(device_id):
    """Direct link to view a specific device"""
    if device_id not in DEVICES:
        return "Device not found or disconnected", 404
    return render_template('viewer.html', device_id=device_id)

@app.route('/api/devices')
def get_devices():
    """Get list of available devices"""
    devices_list = []
    for device_id, device in DEVICES.items():
        if device.connected:
            devices_list.append({
                'device_id': device_id,
                'device_name': device.device_name,
                'connected_at': device.connected_at,
                'viewers': len(device.viewers),
                'link': generate_device_link(device_id)
            })
    return jsonify(devices_list)

@app.route('/api/device/<device_id>/status')
def get_device_status(device_id):
    """Get device status"""
    if device_id not in DEVICES:
        return jsonify({'error': 'Device not found'}), 404
    
    device = DEVICES[device_id]
    return jsonify({
        'device_id': device.device_id,
        'device_name': device.device_name,
        'connected': device.connected,
        'viewers': len(device.viewers),
        'connected_at': device.connected_at
    })

# WebSocket Events - Device Side (Android)
@socketio.on('connect_device')
def handle_device_connect(data):
    """Handle Android device connection"""
    device_name = data.get('device_name', 'Unknown Device')
    device_id = secrets.token_hex(6)
    
    socket_id = flask.request.sid
    device = Device(device_id, device_name)
    device.socket_id = socket_id
    device.connected = True
    
    DEVICES[device_id] = device
    
    device_link = generate_device_link(device_id)
    
    print(f"[DEVICE CONNECTED] {device_name} ({device_id})")
    
    emit('device_registered', {
        'device_id': device_id,
        'device_link': device_link,
        'message': 'Device registered successfully! Share this link with viewers.'
    })
    
    print(f"[LINK GENERATED] {device_link}")

@socketio.on('screen_frame')
def handle_screen_frame(data):
    """Receive screen frame from Android device"""
    socket_id = flask.request.sid
    
    device_id = None
    for dev_id, device in DEVICES.items():
        if device.socket_id == socket_id:
            device_id = dev_id
            break
    
    if not device_id:
        emit('error', {'message': 'Device not found'})
        return
    
    device = DEVICES[device_id]
    device.last_frame = data.get('image')
    
    # Broadcast frame to all viewers of this device
    socketio.emit('new_frame', {
        'device_id': device_id,
        'image': device.last_frame,
        'timestamp': datetime.now().isoformat()
    }, room=f"device_{device_id}")

@socketio.on('device_disconnect')
def handle_device_disconnect():
    """Handle device disconnection"""
    socket_id = flask.request.sid
    
    for device_id, device in list(DEVICES.items()):
        if device.socket_id == socket_id:
            device.connected = False
            print(f"[DEVICE DISCONNECTED] {device.device_name} ({device_id})")
            
            # Notify all viewers
            socketio.emit('device_offline', {
                'device_id': device_id,
                'message': 'Device went offline'
            }, room=f"device_{device_id}")
            break

# WebSocket Events - Viewer Side (Computer)
@socketio.on('join_device')
def handle_viewer_join(data):
    """Handle viewer joining to watch a device"""
    device_id = data.get('device_id')
    viewer_name = data.get('viewer_name', 'Anonymous Viewer')
    viewer_id = flask.request.sid
    
    if device_id not in DEVICES:
        emit('error', {'message': 'Device not found or offline'})
        return
    
    device = DEVICES[device_id]
    if not device.connected:
        emit('error', {'message': 'Device is offline'})
        return
    
    # Add viewer to device
    device.viewers.add(viewer_id)
    VIEWERS[viewer_id] = device_id
    
    # Join a room for this device
    socketio.server.enter_room(viewer_id, f"device_{device_id}")
    
    print(f"[VIEWER CONNECTED] {viewer_name} watching {device.device_name}")
    
    emit('viewer_registered', {
        'device_id': device_id,
        'device_name': device.device_name,
        'message': f'Connected to {device.device_name}. Waiting for screen...'
    })

@socketio.on('viewer_disconnect')
def handle_viewer_disconnect():
    """Handle viewer disconnection"""
    viewer_id = flask.request.sid
    
    if viewer_id in VIEWERS:
        device_id = VIEWERS[viewer_id]
        if device_id in DEVICES:
            DEVICES[device_id].viewers.discard(viewer_id)
        del VIEWERS[viewer_id]
        print(f"[VIEWER DISCONNECTED] {viewer_id}")

@socketio.on('disconnect')
def handle_disconnect():
    """Generic disconnect handler"""
    socket_id = flask.request.sid
    
    if socket_id in [dev.socket_id for dev in DEVICES.values()]:
        handle_device_disconnect()
    elif socket_id in VIEWERS:
        handle_viewer_disconnect()

if __name__ == '__main__':
    print("=" * 70)
    print(" " * 15 + "ANDROID SCREEN MIRROR SERVER")
    print("=" * 70)
    print("\n📱 For Android Device:")
    print("   1. Run the Android app on your phone")
    print("   2. Connect to this server")
    print("   3. You will get a link to share\n")
    print("💻 For Computer Viewer:")
    print(f"   Open: http://localhost:5000/viewer")
    print(f"   Or use the link from your phone\n")
    print("=" * 70)
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
