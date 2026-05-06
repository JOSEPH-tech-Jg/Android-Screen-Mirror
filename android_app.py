#!/usr/bin/env python3
"""
Android Screen Mirror App
Captures Android screen and streams to the server
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
from kivy.uix.image import Image as KivyImage
from kivy.clock import Clock
from kivy.core.window import Window
import socketio
import base64
import io
import threading
import time
from datetime import datetime
import platform

# Try to import Android-specific screen capture
try:
    from PIL import ImageGrab
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

Window.size = (900, 700)

class AndroidMirrorApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.sio = socketio.Client(reconnection=True, reconnection_delay=1)
        self.device_id = None
        self.server_url = "http://localhost:5000"
        self.streaming = False
        self.capture_thread = None
        
        # Setup WebSocket events
        self.setup_socketio()
    
    def setup_socketio(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        def connect():
            self.update_status("✓ Connected to server!")
            self.connect_device()
        
        @self.sio.on('device_registered')
        def on_device_registered(data):
            self.device_id = data.get('device_id')
            device_link = data.get('device_link')
            message = data.get('message')
            
            self.update_status(f"Device ID: {self.device_id}\n\n"
                             f"📱 SHARE THIS LINK:\n"
                             f"{device_link}\n\n"
                             f"{message}")
            
            # Auto-start streaming
            self.start_streaming()
        
        @self.sio.on('error')
        def on_error(data):
            error_msg = data.get('message', 'Unknown error')
            self.update_status(f"❌ Error: {error_msg}")
        
        @self.sio.event
        def disconnect():
            self.update_status("❌ Disconnected from server")
            self.stop_streaming()
    
    def connect_device(self):
        """Connect device to server"""
        device_name = f"Android Phone ({platform.node()})"
        try:
            self.sio.emit('connect_device', {'device_name': device_name})
        except Exception as e:
            self.update_status(f"❌ Connection failed: {e}")
    
    def start_streaming(self):
        """Start capturing and sending screen"""
        if not self.streaming:
            self.streaming = True
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            self.update_status(f"Streaming active... Screen updates being sent to server")
    
    def stop_streaming(self):
        """Stop capturing and sending screen"""
        self.streaming = False
    
    def _capture_loop(self):
        """Main loop for capturing screen"""
        frame_interval = 0.5  # Send frame every 500ms
        last_capture = 0
        
        while self.streaming:
            try:
                current_time = time.time()
                
                # Only capture/send every frame_interval seconds
                if current_time - last_capture >= frame_interval:
                    # Capture screen
                    # Note: PIL ImageGrab may not work on all Android devices
                    # For real Android implementation, use native Android APIs
                    if HAVE_PIL:
                        screenshot = ImageGrab.grab()
                    else:
                        # Fallback: create a dummy image for testing
                        from PIL import Image
                        screenshot = Image.new('RGB', (1080, 1920), color='blue')
                    
                    # Convert to JPEG
                    buffer = io.BytesIO()
                    screenshot.save(buffer, format='JPEG', quality=70)
                    frame_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
                    
                    # Send to server
                    if self.sio.connected:
                        self.sio.emit('screen_frame', {'image': frame_data})
                    
                    last_capture = current_time
                
                time.sleep(0.1)
            
            except Exception as e:
                print(f"[ERROR] Capture error: {e}")
                time.sleep(0.5)
    
    def update_status(self, message):
        """Update status label in UI"""
        Clock.schedule_once(lambda dt: self._update_ui(message), 0)
    
    def _update_ui(self, message):
        """Update UI with new message"""
        if hasattr(self, 'status_label'):
            self.status_label.text = message
    
    def build(self):
        """Build the UI"""
        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Title
        title = Label(text='[b]Android Screen Mirror[/b]',
                     markup=True,
                     size_hint_y=0.1,
                     font_size='20sp')
        main_layout.add_widget(title)
        
        # Server input
        server_layout = BoxLayout(size_hint_y=0.08, spacing=5)
        server_layout.add_widget(Label(text='Server URL:', size_hint_x=0.3))
        server_input = TextInput(text=self.server_url, multiline=False,
                               size_hint_x=0.7)
        server_layout.add_widget(server_input)
        main_layout.add_widget(server_layout)
        
        # Connect button
        connect_btn = Button(text='Connect to Server', size_hint_y=0.08)
        connect_btn.bind(on_press=self.on_connect_pressed)
        main_layout.add_widget(connect_btn)
        
        # Status area
        scroll = ScrollView(size_hint_y=0.7)
        self.status_label = Label(text='Ready to connect...',
                                 markup=True,
                                 size_hint_y=None,
                                 text_size=(400, None))
        self.status_label.bind(texture_size=self.status_label.setter('size'))
        scroll.add_widget(self.status_label)
        main_layout.add_widget(scroll)
        
        # Control buttons
        button_layout = BoxLayout(size_hint_y=0.1, spacing=5)
        
        start_btn = Button(text='Start Streaming')
        start_btn.bind(on_press=lambda x: self.start_streaming())
        button_layout.add_widget(start_btn)
        
        stop_btn = Button(text='Stop Streaming')
        stop_btn.bind(on_press=lambda x: self.stop_streaming())
        button_layout.add_widget(stop_btn)
        
        disconnect_btn = Button(text='Disconnect')
        disconnect_btn.bind(on_press=self.on_disconnect_pressed)
        button_layout.add_widget(disconnect_btn)
        
        main_layout.add_widget(button_layout)
        
        return main_layout
    
    def on_connect_pressed(self, instance):
        """Handle connect button press"""
        try:
            self.sio.connect(self.server_url)
            self.update_status("Connecting to server...")
        except Exception as e:
            self.update_status(f"❌ Connection error: {e}")
    
    def on_disconnect_pressed(self, instance):
        """Handle disconnect button press"""
        try:
            self.sio.emit('device_disconnect')
            self.sio.disconnect()
            self.stop_streaming()
            self.update_status("Disconnected from server")
        except Exception as e:
            self.update_status(f"❌ Disconnect error: {e}")

if __name__ == '__main__':
    app = AndroidMirrorApp()
    app.run()
