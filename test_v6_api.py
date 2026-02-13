#!/usr/bin/env python3
"""
Quick test script for Pi-hole v6 API authentication and stats retrieval.
This will help verify your password works before using the full plugin.

SECURITY WARNING:
- This file contains placeholder configuration
- NEVER commit your actual Pi-hole password to version control
- Copy this file to 'test_v6_api_local.py' for your personal testing
- The .gitignore file excludes *_local.py files from git
- Your password is sensitive - treat it like any other credential
"""

import requests
import json
import sys

# Configuration - CHANGE THESE TO YOUR PI-HOLE SETTINGS
PIHOLE_HOST = "192.168.1.100"  # Change to your Pi-hole IP
PIHOLE_PORT = 80  # Change this if your Pi-hole uses a different port
PIHOLE_PASSWORD = ""  # Enter your Pi-hole web interface password here

def test_v6_api():
    """Test Pi-hole v6 API with password authentication"""
    
    if not PIHOLE_PASSWORD:
        print("❌ ERROR: Please edit this script and add your Pi-hole password!")
        print("   Set PIHOLE_PASSWORD = \"your-password-here\"\n")
        return False
    
    base_url = f"http://{PIHOLE_HOST}:{PIHOLE_PORT}/api"
    
    print("=" * 60)
    print("Pi-hole v6 API Test")
    print("=" * 60)
    print(f"Host: {PIHOLE_HOST}:{PIHOLE_PORT}")
    print()
    
    # Step 1: Authenticate and get session token
    print("[1/3] Authenticating with Pi-hole...")
    try:
        response = requests.post(
            f"{base_url}/auth",
            json={"password": PIHOLE_PASSWORD},
            timeout=5
        )
        data = response.json()
        
        if 'error' in data:
            print(f"❌ Authentication failed: {data['error']['message']}")
            if 'Invalid password' in str(data):
                print("   → Check your password is correct")
            return False
        
        if 'session' not in data:
            print(f"❌ Unexpected response: {data}")
            return False
        
        session_id = data['session']['sid']
        csrf_token = data['session']['csrf']
        print(f"✅ Authentication successful!")
        print(f"   Session ID: {session_id[:20]}...")
        print(f"   CSRF Token: {csrf_token[:20]}...")
        
    except Exception as e:
        print(f"❌ Error authenticating: {e}")
        return False
    
    # Step 2: Get stats with session cookie and CSRF token
    print("\n[2/3] Fetching Pi-hole statistics...")
    try:
        cookies = {'sid': session_id}
        headers = {'X-CSRF-Token': csrf_token}
        response = requests.get(
            f"{base_url}/stats/summary",
            cookies=cookies,
            headers=headers,
            timeout=5
        )
        stats = response.json()
        
        if 'error' in stats:
            print(f"❌ Failed to get stats: {stats['error']['message']}")
            return False
        
        print("✅ Statistics retrieved successfully!")
        print(f"\n   📊 Pi-hole Stats:")
        
        gravity = stats.get('gravity', {})
        blocked_domains = gravity.get('domains_being_blocked', 0)
        print(f"   ├─ Blocked domains: {blocked_domains:,}")
        
        queries = stats.get('queries', {})
        print(f"   ├─ Total queries: {queries.get('total', 0):,}")
        print(f"   ├─ Blocked queries: {queries.get('blocked', 0):,}")
        print(f"   └─ Percent blocked: {queries.get('percent_blocked', 0):.2f}%")
        
    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        return False
    
    # Step 3: Get blocking status
    print("\n[3/3] Checking blocking status...")
    try:
        response = requests.get(
            f"{base_url}/dns/blocking",
            cookies=cookies,
            headers=headers,
            timeout=5
        )
        status_data = response.json()
        
        if 'error' in status_data:
            print(f"❌ Failed to get status: {status_data['error']['message']}")
            return False
        
        blocking_status = status_data.get('blocking', 'unknown')
        is_blocking = blocking_status == 'enabled'
        print(f"✅ Status check successful!")
        print(f"   Blocking is currently: {'ENABLED ✓' if is_blocking else 'DISABLED ✗'}")
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("🎉 SUCCESS! Your Pi-hole v6 API is working correctly!")
    print("=" * 60)
    print("\nYou can now use the StreamDeck plugin with these settings:")
    print(f"  • Host: {PIHOLE_HOST}")
    print(f"  • Port: {PIHOLE_PORT}")
    print(f"  • API Token: (your Pi-hole password)")
    print()
    
    return True

if __name__ == "__main__":
    success = test_v6_api()
    sys.exit(0 if success else 1)
