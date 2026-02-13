#!/usr/bin/env python3
"""
Test script to verify Pi-hole API connectivity before installing the plugin.
Usage: python test_connection.py

SECURITY WARNING:
- This file contains placeholder configuration
- NEVER commit your actual Pi-hole credentials to version control
- Copy this file to 'test_connection_local.py' for your personal testing
- The .gitignore file excludes *_local.py files from git
"""

import sys
import requests
import json

# Configuration - CHANGE THESE TO YOUR PI-HOLE SETTINGS
PIHOLE_HOST = "192.168.1.100"  # Change to your Pi-hole IP
PIHOLE_PORT = 80  # Change this if your Pi-hole uses a different port
PIHOLE_API_TOKEN = ""  # Optional: Add your token to test toggle endpoints (v5 only)

def test_connection():
    """Test basic connectivity to Pi-hole"""
    print(f"Testing connection to Pi-hole at {PIHOLE_HOST}:{PIHOLE_PORT}...")
    
    try:
        response = requests.get(f"http://{PIHOLE_HOST}:{PIHOLE_PORT}/admin/api.php?summary", timeout=5)
        response.raise_for_status()
        print("✓ Connection successful!")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection failed: {e}")
        return False

def test_summary():
    """Test summary endpoint"""
    print("\nTesting summary endpoint...")
    
    try:
        response = requests.get(f"http://{PIHOLE_HOST}:{PIHOLE_PORT}/admin/api.php?summary", timeout=5)
        data = response.json()
        
        print("✓ Summary data received:")
        domains = data.get('domains_being_blocked', 0)
        queries = data.get('dns_queries_today', 0)
        blocked = data.get('ads_blocked_today', 0)
        percent = data.get('ads_percentage_today', 0.0)
        status = data.get('status', 'unknown')
        
        print(f"  - Domains blocked: {domains:,}" if isinstance(domains, (int, float)) else f"  - Domains blocked: {domains}")
        print(f"  - Queries today: {queries:,}" if isinstance(queries, (int, float)) else f"  - Queries today: {queries}")
        print(f"  - Blocked today: {blocked:,}" if isinstance(blocked, (int, float)) else f"  - Blocked today: {blocked}")
        print(f"  - Percent blocked: {percent:.2f}%" if isinstance(percent, (int, float)) else f"  - Percent blocked: {percent}")
        print(f"  - Status: {status}")
        return True
    except Exception as e:
        print(f"✗ Failed to get summary: {e}")
        return False

def test_version():
    """Test version endpoint"""
    print("\nTesting version endpoint...")
    
    try:
        response = requests.get(f"http://{PIHOLE_HOST}:{PIHOLE_PORT}/admin/api.php?version", timeout=5)
        data = response.json()
        
        print("✓ Version info:")
        print(f"  - Core: {data.get('version', 'N/A')}")
        print(f"  - FTL: {data.get('FTLversion', 'N/A')}")
        print(f"  - Web: {data.get('web', 'N/A')}")
        return True
    except Exception as e:
        print(f"✗ Failed to get version: {e}")
        return False

def test_status():
    """Test status endpoint"""
    print("\nTesting status endpoint...")
    
    try:
        response = requests.get(f"http://{PIHOLE_HOST}:{PIHOLE_PORT}/admin/api.php?status", timeout=5)
        data = response.json()
        
        status = data.get('status', 'unknown')
        print(f"✓ Pi-hole status: {status}")
        return True
    except Exception as e:
        print(f"✗ Failed to get status: {e}")
        return False

def test_auth():
    """Test authenticated endpoints if token is provided"""
    if not PIHOLE_API_TOKEN:
        print("\nSkipping authentication tests (no token provided)")
        print("  To test toggle functionality, add your API token to this script")
        return True
    
    print("\nTesting authenticated endpoints...")
    
    try:
        # Test with auth parameter
        response = requests.get(
            f"http://{PIHOLE_HOST}:{PIHOLE_PORT}/admin/api.php?status&auth={PIHOLE_API_TOKEN}",
            timeout=5
        )
        data = response.json()
        
        if 'status' in data:
            print("✓ Authentication successful!")
            print("  Toggle action will work with this token")
            return True
        else:
            print("✗ Authentication may have failed")
            print("  Check your API token")
            return False
    except Exception as e:
        print(f"✗ Authentication test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Pi-hole StreamDeck Plugin - Connection Test")
    print("=" * 60)
    
    tests = [
        test_connection,
        test_summary,
        test_version,
        test_status,
        test_auth
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append(False)
        print()
    
    print("=" * 60)
    print(f"Test Results: {sum(results)}/{len(results)} passed")
    print("=" * 60)
    
    if all(results[:4]):  # All tests except auth passed
        print("\n✓ Your Pi-hole is ready for the StreamDeck plugin!")
        print("\nNext steps:")
        print("1. Install the plugin in StreamController")
        print("2. Add Pi-hole actions to your StreamDeck")
        print(f"3. Configure with host: {PIHOLE_HOST} and port: {PIHOLE_PORT}")
        if PIHOLE_API_TOKEN:
            print("4. Add your API token for toggle functionality")
    else:
        print("\n✗ Some tests failed. Please check:")
        print("- Pi-hole is running and accessible")
        print(f"- Host IP is correct: {PIHOLE_HOST}")
        print(f"- Port is correct: {PIHOLE_PORT}")
        print("- Pi-hole web interface is enabled")
        print("- No firewall blocking the connection")
    
    return 0 if all(results[:4]) else 1

if __name__ == "__main__":
    sys.exit(main())
