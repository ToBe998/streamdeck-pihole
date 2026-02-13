# Import StreamController modules
from src.backend.PluginManager.ActionBase import ActionBase
from src.backend.DeckManagement.DeckController import DeckController
from src.backend.PageManagement.Page import Page
from src.backend.PluginManager.PluginBase import PluginBase

# Import python modules
import os
from PIL import Image, ImageDraw, ImageFont
import threading
import time

# Import gtk modules - used for the config rows
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, GLib

# Import Pi-hole API
from ...services.pihole_api import PiHoleAPI

class PiHoleStats(ActionBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api = None
        self.update_thread = None
        self.running = False
        
    def on_ready(self) -> None:
        # Load settings
        settings = self.get_settings()
        host = settings.get("pihole_host", "192.168.2.142")
        port = settings.get("pihole_port", 7778)
        api_token = settings.get("api_token", "")
        
        # Initialize API
        self.api = PiHoleAPI(host, port, api_token if api_token else None)
        
        # Start update thread
        self.running = True
        self.update_thread = threading.Thread(target=self.update_loop, daemon=True)
        self.update_thread.start()
        
    def update_loop(self):
        """Background thread to update stats"""
        while self.running:
            self.update_display()
            time.sleep(5)  # Update every 5 seconds
            
    def update_display(self):
        """Update the display with current stats"""
        if not self.api:
            return
            
        summary = self.api.get_summary()
        status = self.api.get_status()
        
        if summary:
            # Create image with stats
            img = Image.new('RGBA', (200, 200), color=(26, 26, 26, 255))
            
            # Load and add Pi-hole logo as background
            try:
                logo_path = os.path.join(self.plugin_base.PATH, "assets", "pihole-logo.png")
                logo = Image.open(logo_path).convert('RGBA')
                
                # Resize logo to fit the canvas
                logo.thumbnail((180, 180), Image.Resampling.LANCZOS)
                
                # Create muted version (reduce opacity)
                muted_logo = Image.new('RGBA', logo.size)
                for x in range(logo.width):
                    for y in range(logo.height):
                        r, g, b, a = logo.getpixel((x, y))
                        # Reduce opacity to 15% for subtle background
                        muted_logo.putpixel((x, y), (r, g, b, int(a * 0.15)))
                
                # Center the logo
                logo_x = (200 - logo.width) // 2
                logo_y = (200 - logo.height) // 2
                img.paste(muted_logo, (logo_x, logo_y), muted_logo)
            except Exception as e:
                # If logo fails to load, continue without it
                pass
            
            # Convert to RGB for drawing
            img = img.convert('RGB')
            draw = ImageDraw.Draw(img)
            
            try:
                font_huge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
                font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
                font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
                font_tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            except:
                font_huge = ImageFont.load_default()
                font_large = ImageFont.load_default()
                font_small = ImageFont.load_default()
                font_tiny = ImageFont.load_default()
            
            # Get queries data
            queries_data = summary.get('queries', {})
            frequency = queries_data.get('frequency', 0)  # Queries per minute
            percent_blocked = queries_data.get('percent_blocked', 0.0)
            
            # Debug logging
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"Pi-hole summary data: {summary}")
            logger.info(f"Frequency: {frequency}, Percent blocked: {percent_blocked}")
            
            # Status indicator color
            if status == 'enabled':
                status_color = '#00ff00'
            else:
                status_color = '#ff0000'
            
            # Draw frequency (queries per minute) with inline label
            y_pos = 75
            # Draw the number centered
            num_text = str(int(frequency))
            draw.text((100, y_pos), num_text, fill='#ffffff', font=font_huge, anchor='mm')
            # Calculate where the number ends and draw "min" label to its right
            bbox = draw.textbbox((100, y_pos), num_text, font=font_huge, anchor='mm')
            min_x = bbox[2] + 5  # 5 pixels spacing after the number
            draw.text((min_x, y_pos), "min", fill='#888888', font=font_tiny, anchor='lm')
            
            # Draw percentage blocked
            y_pos = 140
            draw.text((100, y_pos), f"{percent_blocked:.1f}%", fill='#ff9900', font=font_large, anchor='mm')
            y_pos += 30
            draw.text((100, y_pos), "blocked", fill='#888888', font=font_small, anchor='mm')
            
            # Set the image
            self.set_media(image=img)
        else:
            # Show error state
            self.show_error()
    
    def show_error(self):
        """Show error state"""
        img = Image.new('RGB', (200, 200), color='#330000')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        draw.text((100, 100), "Pi-hole\nOffline", fill='#ff0000', font=font, anchor='mm', align='center')
        self.set_media(image=img)
    
    def on_key_down(self) -> None:
        # Refresh on key press
        self.update_display()
    
    def on_tick(self) -> None:
        pass
    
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
        self.token_entry = Adw.PasswordEntryRow(title="API Token (Optional)")
        self.token_entry.set_text(settings.get("api_token", ""))
        self.token_entry.connect("changed", self.on_token_changed)
        
        return [self.host_entry, self.port_spin, self.token_entry]
    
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
    
    def on_remove_from_cache(self):
        """Cleanup when action is removed"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1)
