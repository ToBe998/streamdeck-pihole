# Pi-hole StreamDeck Plugin

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Pi-hole](https://img.shields.io/badge/Pi--hole-v5%20%7C%20v6-96060C)](https://pi-hole.net/)

A StreamDeck plugin for monitoring and controlling your Pi-hole DNS ad-blocker directly from your StreamDeck.

## ✨ Features

### 📊 Pi-hole Stats Action
- **Real-time Statistics**: Display live Pi-hole metrics on your StreamDeck
- **Auto-updating**: Refreshes every 5 seconds automatically
- **Key Metrics Displayed**:
  - Queries per minute
  - Percentage of queries blocked
  - Current blocking status (enabled/disabled)
- **Manual Refresh**: Click to force an immediate update
- **Visual Indicators**: Color-coded status (green = enabled, red = disabled)

### 🎚️ Pi-hole Toggle Action
- **One-Touch Control**: Enable or disable Pi-hole blocking with a single button press
- **Visual Feedback**: Clear status indication (green background = enabled, red = disabled)
- **Flexible Disable Duration**: 
  - Permanent (until manually re-enabled)
  - Temporary (30 seconds to 1 hour, configurable)
- **Instant Response**: Real-time status updates after toggle

### 🔧 Additional Features
- **Dual API Support**: Works with both Pi-hole v5 and v6
- **Auto-Detection**: Automatically detects your Pi-hole version
- **Secure**: Supports password (v6) and API token (v5) authentication
- **Error Handling**: Clear visual feedback when Pi-hole is unreachable

## 📋 Requirements

- **StreamController** with plugin support
- **Pi-hole** v5.x or v6.x
- **Python** 3.8 or higher
- **Network Access** to your Pi-hole instance

## 🚀 Installation

### 1. Install the Plugin

```bash
# Navigate to StreamController plugins directory
cd ~/.var/app/com.core447.StreamController/data/StreamController/plugins/

# Clone the repository (or copy the folder)
git clone <repository-url> com.pihole.StreamDeck
# OR
cp -r /path/to/streamdeck-pihole ./com.pihole.StreamDeck
```

### 2. Install Python Dependencies

```bash
# Navigate to plugin directory
cd com.pihole.StreamDeck

# Install required packages
pip install -r requirements.txt
```

**Required packages:**
- `requests>=2.28.0` - HTTP library for API calls
- `pillow>=9.0.0` - Image processing for button graphics

### 3. Test Your Connection (Optional but Recommended)

Before configuring the plugin in StreamController, test your Pi-hole connection:

```bash
# Copy the test file (to avoid committing credentials)
cp test_v6_api.py test_v6_api_local.py

# Edit with your settings
nano test_v6_api_local.py

# Run the test
python3 test_v6_api_local.py
```

### 4. Restart StreamController

After installation, restart StreamController to load the plugin.

## ⚙️ Configuration

### Getting Your Credentials

**For Pi-hole v6:**
1. Use your **Pi-hole admin password** (the same one you use to log into the web interface)
2. This is NOT an API token - it's your regular login password
3. The plugin will exchange it for a temporary session token automatically

**For Pi-hole v5:**
1. Open your Pi-hole web interface (`http://your-pihole-ip/admin`)
2. Navigate to **Settings → API**
3. Click "Show API token" or "Show QR code"
4. Copy the token (long hexadecimal string)

### Adding Actions to StreamDeck

**Pi-hole Stats:**
1. Drag the "Pi-hole Stats" action to a button
2. Configure in the action settings:
   - **Pi-hole Host**: Your Pi-hole IP (e.g., `192.168.1.100`)
   - **Port**: Your Pi-hole port (default: `80`, common custom: `8080`, `7778`)
   - **API Token**: Your password (v6) or API token (v5) - optional for stats only

**Pi-hole Toggle:**
1. Drag the "Pi-hole Toggle" action to a button
2. Configure in the action settings:
   - **Pi-hole Host**: Your Pi-hole IP (e.g., `192.168.1.100`)
   - **Port**: Your Pi-hole port (default: `80`)
   - **API Token**: Your password (v6) or API token (v5) - **REQUIRED** for toggle
   - **Disable Duration**: `0` (permanent) or seconds (e.g., `300` = 5 minutes)

## 🔒 Security

**⚠️ Important Security Notes:**

- This plugin communicates with Pi-hole over **HTTP** (unencrypted) by default
- Your password/API token is sent over the network unencrypted
- **Recommended for use on trusted local networks only**
- **Never expose your Pi-hole admin interface to the internet**

**Security Best Practices:**
1. Keep Pi-hole on your local network only
2. Use firewall rules to restrict access
3. Use a strong admin password
4. Regularly update Pi-hole and this plugin
5. For detailed security information, see [SECURITY.md](SECURITY.md)

**Git Security:**
- Never commit your actual credentials to version control
- Test files use placeholder IPs and blank passwords
- Copy test files to `*_local.py` for personal use (git-ignored)

For comprehensive security information, see [SECURITY.md](SECURITY.md).

## 🔧 Troubleshooting

### Stats Not Displaying

**Symptoms:** Button shows "Pi-hole Offline" or doesn't update

**Solutions:**
1. Verify Pi-hole host and port are correct in settings
2. Check network connectivity: `ping <your-pihole-ip>`
3. Ensure Pi-hole web interface is accessible in browser: `http://<your-pihole-ip>:<port>/admin`
4. Check StreamController logs for specific errors
5. Try the test script: `python3 test_v6_api_local.py`

### Toggle Not Working

**Symptoms:** Button doesn't change state when pressed

**Solutions:**
1. **For v6:** Ensure you're using your admin **password**, not an API token
2. **For v5:** Verify you have the correct API token from Settings → API
3. Confirm the password/token hasn't changed (regenerated)
4. Check that the **API Token** field is not empty (required for toggle)
5. Verify network connectivity to Pi-hole
6. Check StreamController logs for authentication errors

### Connection Timeout

**Symptoms:** Slow response or timeout errors

**Solutions:**
1. Check network latency to Pi-hole: `ping -c 5 <your-pihole-ip>`
2. Ensure no firewall is blocking the connection
3. Verify Pi-hole isn't overloaded (high CPU/memory usage)
4. Try increasing timeout in `services/pihole_api.py` (line ~48, ~76)

### Wrong API Version Detected

**Symptoms:** Plugin uses wrong API endpoints

**Solutions:**
1. Check Pi-hole version: `pihole -v`
2. Manually verify API endpoints:
   - v6: `curl http://<your-pihole-ip>:<port>/api/info/version`
   - v5: `curl http://<your-pihole-ip>:<port>/admin/api.php?version`
3. Check StreamController logs for version detection messages

### Visual/Display Issues

**Symptoms:** Button text is cut off or unreadable

**Solutions:**
1. Ensure DejaVu fonts are installed: `sudo apt install fonts-dejavu` (Linux)
2. Check StreamController logs for font loading errors
3. Plugin falls back to default font if DejaVu is unavailable

## 🆘 Getting Help

1. **Check the logs**: StreamController usually provides detailed error logs
2. **Run test scripts**: Use the included test scripts to verify connectivity
3. **Review documentation**: See [CONFIGURATION.md](CONFIGURATION.md) for detailed setup
4. **Check Pi-hole**: Ensure Pi-hole itself is working properly
5. **Report issues**: If you find a bug, please report it with:
   - StreamController version
   - Pi-hole version
   - Plugin version
   - Error logs (with credentials removed)

## 🔄 Compatibility Matrix

| Pi-hole Version | API Type | Authentication | Status |
|----------------|----------|----------------|--------|
| v6.3+ | `/api/*` endpoints | Password (session-based) | ✅ Fully Supported |
| v6.0-v6.2 | `/api/*` endpoints | Password (session-based) | ✅ Supported (not tested) |
| v5.x | `/admin/api.php` | API Token | ✅ Fully Supported |
| v4.x | `/admin/api.php` | API Token | ⚠️ Should work (not tested) |

## 📚 Documentation

- **[README.md](README.md)** - This file (overview and quick start)
- **[CONFIGURATION.md](CONFIGURATION.md)** - Detailed configuration guide
- **[SECURITY.md](SECURITY.md)** - Security considerations and best practices
- **[LICENSE](LICENSE)** - MIT License details

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

**Before contributing:**
- Review [SECURITY.md](SECURITY.md) for security considerations
- Ensure no credentials are committed
- Test with both Pi-hole v5 and v6 if possible

## 📜 License

MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## 🙏 Credits

- **StreamController**: Plugin framework from [StreamController Project](https://github.com/StreamController)
- **Pi-hole**: Network-wide ad blocker from [Pi-hole.net](https://pi-hole.net/)
- **Community**: Thanks to all contributors and testers

## 🔗 Links

- **Pi-hole Documentation**: https://docs.pi-hole.net/
- **StreamController**: https://github.com/StreamController
- **Issue Tracker**: <your-repository-url>/issues

---

**⚠️ Disclaimer**: This plugin is not officially affiliated with or endorsed by Pi-hole LLC or the StreamController project. Use at your own risk.

## 🔧 Troubleshooting
