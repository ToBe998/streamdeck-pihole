# Import StreamController modules
from src.backend.PluginManager.PluginBase import PluginBase
from src.backend.PluginManager.ActionHolder import ActionHolder

# Import actions
from .actions.PiHoleStats.PiHoleStats import PiHoleStats
from .actions.PiHoleToggle.PiHoleToggle import PiHoleToggle

class PiHolePlugin(PluginBase):
    def __init__(self):
        super().__init__()

        ## Register actions
        self.stats_action_holder = ActionHolder(
            plugin_base = self,
            action_base = PiHoleStats,
            action_id = "dev_pihole::Stats",
            action_name = "Pi-hole Stats",
        )
        self.add_action_holder(self.stats_action_holder)

        self.toggle_action_holder = ActionHolder(
            plugin_base = self,
            action_base = PiHoleToggle,
            action_id = "dev_pihole::Toggle",
            action_name = "Pi-hole Toggle",
        )
        self.add_action_holder(self.toggle_action_holder)

        # Register plugin
        self.register(
            plugin_name = "Pi-hole",
            github_repo = "https://github.com/StreamController/PluginTemplate",
            plugin_version = "1.0.0",
            app_version = "1.1.1-alpha"
        )
