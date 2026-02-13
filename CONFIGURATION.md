# Pi-hole StreamDeck Plugin Configuration Guide

## Quick Start

### 1. Installation
```bash
# Navigate to your StreamController plugins directory
cd ~/.var/app/com.core447.StreamController/data/StreamController/plugins/

# Clone or copy the plugin
cp -r /var/projects/streamdeck-pihole ./com.pihole.StreamDeck

# Install dependencies (if not already installed system-wide)
pip install -r com.pihole.StreamDeck/requirements.txt
```

### 2. Get Your Pi-hole Credentials

The plugin requires authentication to access Pi-hole statistics and controls.

**For Pi-hole v6.x (like yours):**
- **Password**: Simply use your Pi-hole admin password (the one you use to log into the web UI)
- Enter this in the "API Token" field in the plugin configuration
- The plugin will automatically detect v6 and use the new authentication API

**For Pi-hole v5.x:**
- Navigate to Settings → API in your Pi-hole web interface
- Click "Show API token"
- Copy the displayed token

### 3. Add Actions to StreamDeck

**Pi-hole Stats Action:**
- Shows live statistics
- Configuration:
  - Pi-hole Host: `192.168.2.142`
  - Port: `7778` (or your custom port)
  - API Token: Your Pi-hole password (for v6) or API token (for v5)

**Pi-hole Toggle Action:**
- Enable/disable Pi-hole blocking
- Configuration:
  - Pi-hole Host: `192.168.2.142`
  - Port: `7778` (or your custom port)
  - API Token: (required - your Pi-hole password for v6)
  - Disable Duration: `0` (permanent) or `300` (5 minutes), etc.

### 4. Testing

After configuration:
1. The Stats action should immediately show Pi-hole data
2. The Toggle action should display current status (green/red)
3. Press the Toggle button to enable/disable blocking
4. Stats should update every 5 seconds automatically

##**Pi-hole v6.x** (Core v6.3, FTL v6.4.1, Web interface v6.4)  
  - Uses new `/api/*` endpoints
  - Requires password authentication
  - Automatically detected

✅ **Pi-hole v5.x**  
  - Uses legacy `/admin/api.php` endpoints
  - Uses API token authentication
  - Falls back automatically
✅ Web interface v6.4  
✅ Should work with Pi-hole v5.x and v6.x

## Troubleshooting
you entered your **password** (for v6) not an API token
- For v5, ensure you copied the full API token (no spaces)
- Check that you have the correct admin
- Check network connectivity: `ping 192.168.2.142`
- Ensure Pi-hole web interface is accessible in browser

### Toggle Not Working
- Verify API token is correct
- Check that you copied the full token (no spaces)
- Token may have changed if you reset Pi-hole password

### Stats Not Updating
- Check StreamController logs for errors
- Ensure Pyautomatically detects your Pi-hole version and uses the appropriate API:

**Pi-hole v6 API:**
- `POST /api/auth` - Authentication (get session token)
- `GET /api/stats/summary` - Get statistics
- `GET /api/dns/status` - Get blocking status
- `POST /api/dns/blocking` - Enable blocking
- `DELETE /api/dns/blocking` - Disable blocking
For Pi-hole v6: Your password is used to obtain a session token
- Session tokens are temporary and automatically refreshed
- For Pi-hole v5: API tokens are stored in StreamController's settings
- Ensure your Pi-hole is not exposed to the internet
- Use firewall rules to restrict Pi-hole admin access to local network
- Consider using HTTPS if accessing Pi-hole remotely (requires additional setup)
## API Endpoints Used

The plugin uses these Pi-hole API endpoints:
- `?summary` - Get statistics (public)
- `?status` - Get enable/disable status (public)
- `?enable&auth=TOKEN` - Enable blocking (requires auth)
- `?disable=DURATION&auth=TOKEN` - Disable blocking (requires auth)

## Security Notes

- API tokens are stored in StreamController's settings (encrypted)
- Ensure your Pi-hole is not exposed to the internet
- Use firewall rules to restrict Pi-hole admin access to local network
- Consider using HTTPS if accessing Pi-hole remotely

## Advanced Configuration

### Custom Update Interval
Edit `actions/PiHoleStats/PiHoleStats.py` line ~40:
```python
time.sleep(5)  # Change to desired seconds
```

### Custom Colors/Layout
Modify the `update_display()` method in each action file to customize
the appearance of buttons.

## Support

For issues or questions:
- Check the logs in StreamController
- Verify Pi-hole API accessibility
- Review the README.md for common solutions
