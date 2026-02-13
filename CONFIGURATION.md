# Pi-hole StreamDeck Plugin - Configuration Guide

Complete configuration guide for the Pi-hole StreamDeck plugin.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Detailed Installation](#detailed-installation)
3. [Getting Credentials](#getting-credentials)
4. [Action Configuration](#action-configuration)
5. [API Compatibility](#api-compatibility)
6. [Advanced Configuration](#advanced-configuration)
7. [Troubleshooting](#troubleshooting)
8. [Security Notes](#security-notes)

## Quick Start

### Minimum Requirements

- StreamController installed and running
- Pi-hole v5.x or v6.x installed and accessible
- Python 3.8+ with pip
- Network connectivity between StreamDeck device and Pi-hole

### 1. Installation

#### Option A: From Git Repository

```bash
# Navigate to StreamController plugins directory
cd ~/.var/app/com.core447.StreamController/data/StreamController/plugins/

# Clone the repository
git clone <repository-url> com.pihole.StreamDeck

# Navigate to plugin directory
cd com.pihole.StreamDeck

# Install dependencies
pip install -r requirements.txt
```

#### Option B: Manual Installation

```bash
# Create plugin directory
mkdir -p ~/.var/app/com.core447.StreamController/data/StreamController/plugins/com.pihole.StreamDeck

# Copy all plugin files to the directory
cp -r /path/to/streamdeck-pihole/* ~/.var/app/com.core447.StreamController/data/StreamController/plugins/com.pihole.StreamDeck/

# Install dependencies
cd ~/.var/app/com.core447.StreamController/data/StreamController/plugins/com.pihole.StreamDeck
pip install -r requirements.txt
```

### 2. Restart StreamController

After installation, completely restart StreamController to load the new plugin.

### 3. Verify Installation

1. Open StreamController
2. In the action list, you should see:
   - **Pi-hole Stats** - Displays statistics
   - **Pi-hole Toggle** - Enables/disables blocking

## Getting Credentials

The plugin requires different credentials depending on your Pi-hole version.

### For Pi-hole v6.x (Current Version)

**What you need:** Your Pi-hole admin password

1. This is the **same password** you use to log into the Pi-hole web interface
2. You do NOT need to generate a special API token
3. Enter this password in the "API Token" field in the plugin (naming is historical)

**How the plugin uses it:**
- Sends password to \`/api/auth\` endpoint
- Receives temporary session token (SID) and CSRF token
- Uses these tokens for subsequent API calls
- Automatically re-authenticates when session expires

**Example:**
```
Password: MySecurePassword123!
Enter in plugin: MySecurePassword123!
```

### For Pi-hole v5.x (Legacy Version)

**What you need:** API Token from Pi-hole Settings

1. Open Pi-hole web interface: \`http://your-pi-hole-ip/admin\`
2. Log in with your admin credentials
3. Navigate to **Settings** → **API**
4. Click **"Show API token"** button
5. Copy the displayed token (long hexadecimal string)
6. Paste into plugin's "API Token" field

**Example token format:**
```
a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2
```

## Action Configuration

### Pi-hole Stats Action

Displays real-time statistics from your Pi-hole.

#### Configuration Fields:

| Field | Description | Example | Required |
|-------|-------------|---------|----------|
| **Pi-hole Host** | IP address or hostname of Pi-hole | \`192.168.1.100\` | Yes |
| **Port** | Web interface port | \`80\` (default) or \`8080\`, \`7778\` | Yes |
| **API Token** | Password (v6) or API token (v5) | Your password/token | Optional* |

*Optional for viewing stats only, required for full functionality

#### What it displays:

- **Top line**: Queries per minute (large number)
- **Bottom section**: Percentage of queries blocked
- **Background**: Subtle Pi-hole logo
- **Updates**: Every 5 seconds automatically
- **Click**: Manual refresh

#### Example Configuration:

```
Host: 192.168.1.100
Port: 80
API Token: MySecurePassword123!
```

### Pi-hole Toggle Action

Enables or disables Pi-hole blocking with one click.

#### Configuration Fields:

| Field | Description | Example | Required |
|-------|-------------|---------|----------|
| **Pi-hole Host** | IP address or hostname | \`192.168.1.100\` | Yes |
| **Port** | Web interface port | \`80\` | Yes |
| **API Token** | Password (v6) or API token (v5) | Your password/token | **Yes** |
| **Disable Duration** | Seconds to disable (0 = permanent) | \`0\`, \`300\`, \`600\` | No |

**Required:** API Token is **mandatory** for toggle action (authentication required)

#### Visual Indicators:

- **Green background**: Pi-hole blocking is ENABLED
- **Red background**: Pi-hole blocking is DISABLED
- **Button text**: Shows "ENABLED" or "DISABLED"
- **Updates**: Immediately after toggle, then every 5 seconds

#### Disable Duration Options:

| Value (seconds) | Description | Use Case |
|----------------|-------------|----------|
| \`0\` | Permanent | Disable until manually re-enabled |
| \`30\` | 30 seconds | Quick temporary disable |
| \`60\` | 1 minute | Very brief disable |
| \`300\` | 5 minutes | Standard temporary disable |
| \`600\` | 10 minutes | Extended temporary disable |
| \`3600\` | 1 hour | Long temporary disable |

#### Example Configuration:

```
Host: 192.168.1.100
Port: 80
API Token: MySecurePassword123!
Disable Duration: 300 (5 minutes)
```

## API Compatibility

The plugin automatically detects which Pi-hole API version you're using.

### Pi-hole v6.x (Current) - \`/api/*\` endpoints

**Detection:** Plugin tries to connect to \`/api/info/version\` first

**Endpoints used:**
- \`POST /api/auth\` - Authentication (get session token)
- \`GET /api/stats/summary\` - Get statistics  
- \`GET /api/dns/blocking\` - Get blocking status
- \`POST /api/dns/blocking\` - Enable blocking
- \`DELETE /api/dns/blocking?timer=X\` - Disable blocking

**Authentication flow:**
1. Plugin sends password to \`/api/auth\`
2. Receives session ID (SID) and CSRF token
3. Includes SID as cookie in subsequent requests
4. Includes CSRF token as header
5. Automatically re-authenticates if session expires

### Pi-hole v5.x (Legacy) - \`/admin/api.php\` endpoints

**Detection:** Falls back if v6 detection fails

**Endpoints used:**
- \`GET /admin/api.php?summary\` - Get statistics
- \`GET /admin/api.php?status\` - Get blocking status
- \`GET /admin/api.php?enable&auth=TOKEN\` - Enable blocking
- \`GET /admin/api.php?disable=DURATION&auth=TOKEN\` - Disable blocking

**Authentication:**
- API token passed as \`auth\` parameter in URL
- Token persists until regenerated in Pi-hole
- No session management needed

## Advanced Configuration

### Custom Update Interval (Stats Action)

By default, stats update every 5 seconds. To change:

1. Edit \`actions/PiHoleStats/PiHoleStats.py\`
2. Find line ~40: \`time.sleep(5)\`
3. Change \`5\` to desired seconds (e.g., \`10\` for 10 seconds)
4. Save and restart StreamController

**Example:**
```python
time.sleep(10)  # Update every 10 seconds
```

### Custom Visual Styling

You can customize button appearance by editing the \`update_display()\` method in each action file.

**Files to edit:**
- \`actions/PiHoleStats/PiHoleStats.py\` - Stats button
- \`actions/PiHoleToggle/PiHoleToggle.py\` - Toggle button

**Customizable elements:**
- Colors (status indicators, text, background)
- Font sizes
- Layout and positioning
- Logo opacity

### Using HTTPS Instead of HTTP

**⚠️ Requires Pi-hole HTTPS configuration first**

1. Configure Pi-hole to use HTTPS (beyond scope of this guide)
2. Edit \`services/pihole_api.py\`, lines ~26-27
3. Change \`http://\` to \`https://\`:

```python
self.base_url_v5 = f"https://{self.host}:{self.port}/admin/api.php"
self.base_url_v6 = f"https://{self.host}:{self.port}/api"
```

**Note:** Certificate validation is not implemented. For production use, implement proper certificate verification.

### Multiple Pi-hole Instances

To monitor multiple Pi-hole instances:

1. Add multiple "Pi-hole Stats" and "Pi-hole Toggle" actions
2. Configure each with different host addresses
3. Each action independently manages its own connection

**Example setup:**
- Button 1: Primary Pi-hole (192.168.1.100)
- Button 2: Secondary Pi-hole (192.168.1.101)
- Button 3: Remote Pi-hole (via VPN)

## Troubleshooting

Use the included test scripts to diagnose connection issues.

### Testing Pi-hole v6:

```bash
# Copy test file (don't edit the original)
cp test_v6_api.py test_v6_api_local.py

# Edit with your settings
nano test_v6_api_local.py

# Run test
python3 test_v6_api_local.py
```

### Testing Pi-hole v5:

```bash
# Copy test file
cp test_connection.py test_connection_local.py

# Edit with your settings
nano test_connection_local.py

# Run test
python3 test_connection_local.py
```

### Common Issues

See [README.md](README.md) for detailed troubleshooting steps.

## Security Notes

### Best Practices

1. **Local Network Only**: Never expose Pi-hole admin interface to internet
2. **Strong Passwords**: Use complex admin passwords (16+ characters)
3. **Firewall Rules**: Restrict Pi-hole access to local network
4. **Regular Updates**: Keep Pi-hole and plugin updated
5. **VPN for Remote Access**: Use VPN instead of port forwarding

For comprehensive security information, see [SECURITY.md](SECURITY.md).

---

**Last Updated**: February 2026  
**Plugin Version**: 1.0.0
