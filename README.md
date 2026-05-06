# 📱 Android Screen Mirror - Real-Time Screen Streaming

A complete solution to mirror your Android phone's screen to your computer in real-time via a web link. Share a generated link with others to allow them to monitor your device's screen live.

## Features

✅ **Real-Time Screen Streaming** - Live view of Android screen with minimal latency
✅ **Web-Based Viewer** - No additional software needed on computer, just open a link in browser
✅ **Device Link Sharing** - Generate secure links to share with viewers
✅ **Multi-Viewer Support** - Multiple people can watch the same device simultaneously
✅ **Automatic Server Management** - Server handles device connections and viewer management
✅ **Cross-Platform** - Server runs on Windows, Mac, Linux

---

## System Requirements

**For Server (Computer):**
- Python 3.8+
- 100MB free disk space
- Open port 5000

**For Device (Android Phone):**
- Android 7.0 or higher
- Internet connection (same network or internet)
- Kivy installed on device

---

## Installation

### 1. Install Python Dependencies

```bash
cd "c:\Users\josep\Desktop\tool 002"
pip install -r requirements.txt
```

### 2. Run the Server

```bash
python server.py
```

You should see:
```
======================================================================
                ANDROID SCREEN MIRROR SERVER
======================================================================

📱 For Android Device:
   1. Run the Android app on your phone
   2. Connect to this server
   3. You will get a link to share

💻 For Computer Viewer:
   Open: http://localhost:5000/viewer
   Or use the link from your phone

======================================================================
```

---

## Usage

### Setup on Android Phone

1. **Install the Android App:**
   ```bash
   kivy android_app.py
   # Or use buildozer to create APK
   ```

2. **Open the App:**
   - The app will appear on your home screen
   - Click to open it

3. **Connect to Server:**
   - Enter server URL: `http://YOUR_COMPUTER_IP:5000`
   - Click "Connect to Server"
   - You will receive a shareable link

4. **Share the Link:**
   - Copy the generated link
   - Share it with anyone who should view your screen

### View on Computer

**Option 1 - Using Direct Link from Phone:**
- Receive the link from your Android phone
- Open the link in any browser
- Watch the live screen stream

**Option 2 - View All Devices:**
- Open: `http://localhost:5000/viewer`
- Click on any available device to view
- Watch in real-time

---

## API Endpoints

### HTTP Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Device registration page |
| `/viewer` | GET | Main viewer with device list |
| `/view/<device_id>` | GET | Direct view for specific device |
| `/api/devices` | GET | Get all connected devices (JSON) |
| `/api/device/<device_id>/status` | GET | Get device status (JSON) |

### WebSocket Events

**Device → Server:**
- `connect_device` - Register device
- `screen_frame` - Send screenshot frame
- `device_disconnect` - Disconnect device

**Viewer → Server:**
- `join_device` - Join viewing session
- `request_frame` - Request frame update
- `viewer_disconnect` - Leave session

**Server → Both:**
- `new_frame` - New screenshot frame
- `device_offline` - Device disconnected
- `error` - Error message

---

## Configuration

### Adjust Quality & Performance

Edit `server.py` and modify these variables:

```python
STREAM_FPS = 5          # Frames per second (1-30, higher = more bandwidth)
STREAM_QUALITY = 80     # JPEG quality (1-100, higher = larger files)
```

---

## Network Setup

### Local Network Only:
```
Phone & Computer on same WiFi
- Phone connects to: http://192.168.1.100:5000 (your computer's local IP)
- Computer opens: http://localhost:5000
```

### Over Internet:
```
1. Find your computer's public IP: https://whatismyip.com
2. Configure port forwarding on router (port 5000 → your computer)
3. Phone connects to: http://YOUR_PUBLIC_IP:5000
4. Use generated link to share
```

---

## File Structure

```
tool 002/
├── server.py              # Main Flask server
├── android_app.py         # Kivy Android app
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── templates/
    ├── device.html       # Device registration page
    └── viewer.html       # Screen viewer interface
```

---

## Troubleshooting

### "Connection refused" on Android
- Ensure server is running on computer
- Check if phone and computer are on same network
- Use correct IP address (not localhost)

### Black/blank screen on viewer
- Check if Android app is actually streaming
- Try clicking "Refresh" button
- Restart the connection

### Slow streaming
- Reduce FPS in server.py (lower = less bandwidth)
- Reduce STREAM_QUALITY (lower = faster)
- Check internet connection speed

### Port 5000 already in use
- Change port in `server.py`: `socketio.run(app, port=5001)`

---

## Security Notes

⚠️ **Warning:** This tool streams your screen unencrypted. Only use on trusted networks.

For production use:
- Add HTTPS/SSL certificates
- Implement authentication tokens
- Add user authentication
- Use VPN for remote access

---

## Example Scenarios

### Scenario 1: Live Demo
```
1. Run server: python server.py
2. Open Android app, connect to server
3. Share generated link with audience
4. Everyone opens link to see live demo
```

### Scenario 2: Remote Support
```
1. User installs Android app
2. Gets support link from you
3. Shares link with your team
4. Your team monitors their phone
```

### Scenario 3: Screen Recording
```
1. Connect device to server
2. Open viewer and record browser window
3. Device screen is captured in recording
```

---

## Performance Tips

1. **Reduce FPS for slower connections:** `STREAM_FPS = 2`
2. **Lower quality for bandwidth:** `STREAM_QUALITY = 50`
3. **Use local network:** WiFi is faster than internet
4. **Close background apps:** Free up phone resources
5. **Use USB tethering:** More stable than WiFi

---

## Advanced Usage

### Custom Port:
```bash
# In server.py, change:
socketio.run(app, host='0.0.0.0', port=8080)
```

### Enable Debug Mode:
```bash
# In server.py, change:
socketio.run(app, debug=True)
```

### Verify Connection:
```bash
curl http://localhost:5000/api/devices
```

---

## License

This project is provided as-is for educational and personal use.

---

## Support & Questions

For issues or questions:
1. Check the troubleshooting section
2. Review server console logs
3. Verify network connectivity
4. Check firewall settings

---

## Version History

**v1.0** (January 2026)
- Initial release
- Web-based viewer
- Real-time streaming
- Multi-viewer support

---

**Created with ❤️ for real-time device monitoring**
