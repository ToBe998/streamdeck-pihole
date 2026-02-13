# Import StreamController modules
from src.backend.PluginManager.ActionBase import ActionBase
from src.backend.DeckManagement.DeckController import DeckController
from src.backend.PageManagement.Page import Page
from src.backend.PluginManager.PluginBase import PluginBase

# Import python modules
import os
from PIL import Image, ImageDraw, ImageFont
import threading

# Import gtk modules - used for the config rows
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, GLib

# Import Pi-hole API
from ...services.pihole_api import PiHoleAPI

class PiHoleToggle(ActionBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api = None
        
    def on_ready(self) -> None:
        # Load settings
        settings = self.get_settings()
        host = settings.get("pihole_host", "192.168.2.142")
        port = settings.get("pihole_port", 7778)
        api_token = settings.get("api_token", "")
        
        # Initialize API
        self.api = PiHoleAPI(host, port, api_token if api_token else None)
        
        # Update display
        self.update_display()
        
    def update_display(self):
        """Update the button display based on Pi-hole status"""
        if not self.api:
            return
            
        status = self.api.get_status()
        
        # Create image
        img = Image.new('RGB', (200, 200), color='black')
        draw = ImageDraw.Draw(img)
        
        try:
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        except:
            font_large = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Status color and text
        if status == 'enabled':
            bg_color = '#003300'
            status_color = '#00ff00'
            status_text = 'ENABLED'
        else:
            bg_color = '#330000'
            status_color = '#ff0000'
            status_text = 'DISABLED'
        
        # Draw background
        draw.rectangle([0, 0, 200, 200], fill=bg_color)
        
        # Draw text
        draw.text((100, 70), "Pi-hole", fill='white', font=font_small, anchor='mm')
        draw.text((100, 130), status_text, fill=status_color, font=font_large, anchor='mm')
        
        # Set the image
        self.set_media(image=img)
    
    def on_key_down(self) -> None:
        """Toggle Pi-hole when button is pressed"""
        if not self.api:
            return
            
        settings = self.get_settings()
        disable_duration = settings.get("disable_duration", 0)
        
        # Run toggle in background thread to avoid blocking
        thread = threading.Thread(target=self.toggle_pihole, args=(disable_duration,), daemon=True)
        thread.start()
    
    def toggle_pihole(self, disable_duration: int = 0):
        """Toggle Pi-hole between enabled and disabled"""
        status = self.api.get_status()
        
        if status == 'enabled':
            self.api.disable(disable_duration)
        else:
            self.api.enable()
        
        # Update display after toggle
        GLib.idle_add(self.update_display)
    
    def get_config_rows(self) -> list:
        """Return configuration UI rows"""
        settings = self.get_settings()
        
        # Pi-hole host input
        self.host_entry = Adw.EntryRow(title="Pi-hole Host")
        self.host_entry.set_text(settings.get("pihole_host", "192.168.2.142"))
        self.host_entry.connect("changed", self.on_host_changed)
        
        # Port input
        self.port_spin = Adw.SpinRow.new_with_range(1, 65535, 1)
        self.port_spin.set_title("Port")
        self.port_spin.set_value(settings.get("pihole_port", 7778))
        self.port_spin.connect("changed", self.on_port_changed)
        
        # API token input
        self.token_entry = Adw.PasswordEntryRow(title="API Token")
        self.token_entry.set_text(settings.get("api_token", ""))
        self.token_entry.connect("changed", self.on_token_changed)
        
        # Disable duration
        self.duration_spin_duration = Adw.SpinRow.new_with_range(0, 3600, 60)
        self.duration_spin_duration.set_title("Disable Duration (seconds)")
        self.duration_spin_duration.set_subtitle("0 = permanent until enabled")
        self.duration_spin_duration.set_value(settings.get("disable_duration", 0))
        self.duration_spin_duration.connect("changed", self.on_duration_changed)
        
        return [self.host_entry, self.port_spin, self.token_entry, self.duration_spin_duration]
    
    def on_host_changed(self, entry):
        """Handle host change"""
        settings = self.get_settings()
        settings["pihole_host"] = entry.get_text()
        self.set_settings(settings)
        
        # Reinitialize API
        port = settings.get("pihole_port", 7778)
        api_token = settings.get("api_token", "")
        self.api = PiHoleAPI(entry.get_text(), port, api_token if api_token else None)
        self.update_display()
    
    def on_port_changed(self, spin):
        """Handle port change"""
        settings = self.get_settings()
        settings["pihole_port"] = int(spin.get_value())
        self.set_settings(settings)
        
        # Reinitialize API
        host = settings.get("pihole_host", "192.168.2.142")
        api_token = settings.get("api_token", "")
        self.api = PiHoleAPI(host, int(spin.get_value()), api_token if api_token else None)
        self.update_display()
    
    def on_token_changed(self, entry):
        """Handle token change"""
        settings = self.get_settings()
        settings["api_token"] = entry.get_text()
        self.set_settings(settings)
        
        # Reinitialize API
        host = settings.get("pihole_host", "192.168.2.142")
        port = settings.get("pihole_port", 7778)
        self.api = PiHoleAPI(host, port, entry.get_text() if entry.get_text() else None)
        self.update_display()
    
    def on_duration_changed(self, spin):
        """Handle duration change"""
        settings = self.get_settings()
        settings["disable_duration"] = int(spin.get_value())
        self.set_settings(settings)
