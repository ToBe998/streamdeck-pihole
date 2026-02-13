# Pi-hole StreamDeck Plugin

A StreamDeck plugin for monitoring and controlling your Pi-hole instance.

## Features

### Pi-hole Stats Action
- Displays current Pi-hole statistics on your StreamDeck
- Shows:
  - Pi-hole status (enabled/disabled)
  - Number of queries blocked today
  - Percentage of queries blocked
  - Total queries today
- Auto-updates every 5 seconds
- Click to manually refresh

### Pi-hole Toggle Action
- Toggle Pi-hole blocking on/off with a button press
- Visual indicator showing current status (green = enabled, red = disabled)
- Configurable disable duration (temporary or permanent)
- Requires API token for authentication

## Configuration

### Pi-hole Information
- **Pi-hole Host**: The IP address or hostname of your Pi-hole (e.g., `192.168.2.142`)
- **Port**: The port your Pi-hole web interface runs on (default: 80, custom: e.g., 7778)
- **API Token/Password**: 
  - **Pi-hole v6**: Use your Pi-hole admin **password** (not an API token)
  - **Pi-hole v5**: Use your API token from Settings → API
  
### Getting Your Credentials

**For Pi-hole v6:**
1. Use your Pi-hole admin password (the one you use to log into the web interface)
2. Enter it in the "API Token" field in the plugin configuration

**For Pi-hole v5:**
1. Open your Pi-hole web interface (http://your-pihole-ip/admin)
2. Navigate to Settings → API
3. Click "Show API token" or "Show QR code"
4. Copy the token and paste it into the plugin configuration

## Installation

1. Clone this repository into your StreamController plugins directory
2. Install required Python packages:
   ```bash
   pip install requests pillow
   ```
3. (Optional) Test your Pi-hole connection:
   ```bash
   # Edit test_v6_api.py and add your password, then run:
   python3 test_v6_api.py
   ```
4. Restart StreamController
5. The Pi-hole actions should now appear in your action list

## Compatibility

- **Pi-hole v6.x** (tested with Core v6.3, FTL v6.4.1, Web interface v6.4)
  - Uses new `/api/*` endpoints
  - Requires password authentication
  - Auto-detected by the plugin
  
- **Pi-hole v5.x**  
  - Uses legacy `/admin/api.php` endpoints
  - Uses API token authentication
  - Auto-detected as fallback

- Requires Python 3.x with `requests` and `pillow` libraries
- StreamController with plugin support
each action:
   - Enter your Pi-hole host (e.g., `192.168.2.142`)
   - Enter the port if not using default 80 (e.g., `7778`)
   - For v6: Enter your admin password in the "API Token" field
   - For v5: Enter your API token from Settings → API
## Usage
and port are correct
- Ensure Pi-hole is accessible from your StreamDeck device
- Verify Pi-hole web interface is running
- For v6: Ensure you've entered your admin password

### Toggle not working
- For v6: Verify you're using your admin **password**, not an API token
- For v5: Ensure you have entered a valid API token
- Check network connectivity to Pi-hole
- Verify the password/token hasn't changed
### Stats not updating
- Check that your Pi-hole host is correct
- Ensure Pi-hole is accessible from your StreamDeck device
- Verify Pi-hole web interface is running

### Toggle not working
- Ensure you have entered a valid API token
- Check that the API token has not been regenerated in Pi-hole
- Verify network connectivity to Pi-hole

## License

MIT License - See LICENSE file for details

## Credits

Based on the [StreamController PluginTemplate](https://github.com/StreamController/PluginTemplate)
