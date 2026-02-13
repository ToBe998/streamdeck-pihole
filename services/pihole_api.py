import requests
import json
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class PiHoleAPI:
    """Service class for interacting with Pi-hole API (supports v5 and v6)"""
    
    def __init__(self, host: str, port: int = 80, api_token: Optional[str] = None):
        """
        Initialize Pi-hole API client
        
        Args:
            host: Pi-hole host address (e.g., "192.168.2.142")
            port: Pi-hole web interface port (default: 80)
            api_token: API token for authenticated requests (required for v6)
        """
        self.host = host.rstrip('/')
        self.port = port
        self.api_token = api_token
        self.base_url_v5 = f"http://{self.host}:{self.port}/admin/api.php"
        self.base_url_v6 = f"http://{self.host}:{self.port}/api"
        self.api_version = None  # Will be detected on first request
        self.session_id = None
        self.csrf_token = None
        
    def _detect_api_version(self) -> str:
        """Detect which API version Pi-hole is using"""
        # Try v6 first
        try:
            response = requests.get(f"{self.base_url_v6}/auth", timeout=3)
            if response.status_code != 404:
                return "v6"
        except:
            pass
        
        # Fall back to v5
        try:
            response = requests.get(f"{self.base_url_v5}?status", timeout=3)
            data = response.json()
            if 'status' in data and not data.get('error'):
                return "v5"
        except:
            pass
        
        return "v6"  # Default to v6
    
    def _authenticate_v6(self) -> bool:
        """Authenticate with Pi-hole v6 API and get session + CSRF token"""
        if not self.api_token:
            return False
            
        try:
            response = requests.post(
                f"{self.base_url_v6}/auth",
                json={"password": self.api_token},
                timeout=5
            )
            data = response.json()
            if 'session' in data:
                self.session_id = data['session']['sid']
                self.csrf_token = data['session']['csrf']
                return True
        except Exception as e:
            logger.error(f"Error authenticating with Pi-hole v6: {e}")
        
        return False
    
    def _make_request_v6(self, endpoint: str, method: str = "GET") -> Optional[Dict[str, Any]]:
        """Make a request to Pi-hole v6 API"""
        try:
            # Authenticate if needed
            if not self.session_id and self.api_token:
                if not self._authenticate_v6():
                    return None
            
            # Set up cookies and headers
            cookies = {}
            headers = {}
            if self.session_id:
                cookies['sid'] = self.session_id
            if self.csrf_token:
                headers['X-CSRF-Token'] = self.csrf_token
            
            url = f"{self.base_url_v6}/{endpoint}"
            
            if method == "GET":
                response = requests.get(url, cookies=cookies, headers=headers, timeout=5)
            elif method == "POST":
                response = requests.post(url, cookies=cookies, headers=headers, timeout=5)
            else:
                response = requests.delete(url, cookies=cookies, headers=headers, timeout=5)
            
            data = response.json()
            
            # Check for errors - if unauthorized, try to re-authenticate once
            if 'error' in data:
                if data['error'].get('key') == 'unauthorized' and self.api_token:
                    logger.info("Session expired, re-authenticating...")
                    if self._authenticate_v6():
                        # Retry the request with new session
                        cookies['sid'] = self.session_id
                        headers['X-CSRF-Token'] = self.csrf_token
                        if method == "GET":
                            response = requests.get(url, cookies=cookies, headers=headers, timeout=5)
                        elif method == "POST":
                            response = requests.post(url, cookies=cookies, headers=headers, timeout=5)
                        else:
                            response = requests.delete(url, cookies=cookies, headers=headers, timeout=5)
                        data = response.json()
                        if 'error' in data:
                            logger.error(f"Pi-hole API error: {data['error']}")
                            return None
                    else:
                        return None
                else:
                    logger.error(f"Pi-hole API error: {data['error']}")
                    return None
            
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making Pi-hole v6 API request: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding Pi-hole v6 API response: {e}")
            return None
    
    def _make_request_v5(self, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Make a request to the Pi-hole v5 API"""
        try:
            if self.api_token:
                params['auth'] = self.api_token
            
            response = requests.get(self.base_url_v5, params=params, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making Pi-hole v5 API request: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding Pi-hole v5 API response: {e}")
            return None
    
    def get_summary(self) -> Optional[Dict[str, Any]]:
        """Get Pi-hole summary data"""
        if self.api_version is None:
            self.api_version = self._detect_api_version()
        
        if self.api_version == "v6":
            return self._make_request_v6("stats/summary")
        else:
            return self._make_request_v5({'summary': ''})
    
    def get_version(self) -> Optional[Dict[str, Any]]:
        """Get Pi-hole version information"""
        if self.api_version is None:
            self.api_version = self._detect_api_version()
        
        if self.api_version == "v6":
            return self._make_request_v6("info/version")
        else:
            return self._make_request_v5({'version': ''})
    
    def enable(self) -> Optional[Dict[str, Any]]:
        """Enable Pi-hole blocking"""
        if self.api_version is None:
            self.api_version = self._detect_api_version()
        
        if self.api_version == "v6":
            return self._make_request_v6("dns/blocking", method="POST")
        else:
            return self._make_request_v5({'enable': ''})
    
    def disable(self, duration: int = 0) -> Optional[Dict[str, Any]]:
        """
        Disable Pi-hole blocking
        
        Args:
            duration: Duration in seconds to disable (0 = permanent until enabled)
        """
        if self.api_version is None:
            self.api_version = self._detect_api_version()
        
        if self.api_version == "v6":
            # For v6, we use DELETE method to disable
            endpoint = "dns/blocking"
            if duration > 0:
                endpoint += f"?timer={duration}"
            return self._make_request_v6(endpoint, method="DELETE")
        else:
            if duration > 0:
                return self._make_request_v5({'disable': str(duration)})
            else:
                return self._make_request_v5({'disable': ''})
    
    def get_status(self) -> Optional[str]:
        """Get current Pi-hole status (enabled/disabled)"""
        if self.api_version is None:
            self.api_version = self._detect_api_version()
        
        if self.api_version == "v6":
            data = self._make_request_v6("dns/blocking")
            if data and 'blocking' in data:
                # v6 returns 'enabled' or 'disabled' as a string
                return data['blocking']
        else:
            data = self._make_request_v5({'status': ''})
            if data:
                return data.get('status')
        
        return None
    
    def get_stats(self) -> Optional[Dict[str, Any]]:
        """Get formatted statistics for display"""
        summary = self.get_summary()
        if not summary:
            return None
        
        if self.api_version == "v6":
            # Pi-hole v6 API structure - need separate call for status
            status = self.get_status()
            return {
                'domains_blocked': summary.get('gravity', {}).get('domains_being_blocked', 0),
                'queries_today': summary.get('queries', {}).get('total', 0),
                'blocked_today': summary.get('queries', {}).get('blocked', 0),
                'percent_blocked': summary.get('queries', {}).get('percent_blocked', 0.0),
                'status': status if status else 'unknown'
            }
        else:
            # Pi-hole v5 API structure
            return {
                'domains_blocked': summary.get('domains_being_blocked', 0),
                'queries_today': summary.get('dns_queries_today', 0),
                'blocked_today': summary.get('ads_blocked_today', 0),
                'percent_blocked': summary.get('ads_percentage_today', 0.0),
                'status': summary.get('status', 'unknown')
            }
