import sys
from PyQt6.QtWidgets import QApplication
from floating_bar import FloatingBar
from data_collector import DataCollector
from settings import SettingsManager
from tray_icon import SystemTrayIcon


class SystemMonitorApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        
        self.settings_manager = SettingsManager()
        self.data_collector = DataCollector(self.settings_manager)
        self.floating_bar = FloatingBar(self.data_collector, self.settings_manager)
        self.tray_icon = SystemTrayIcon(self.floating_bar, self.data_collector, self.settings_manager)
        
        self.floating_bar.show()
        self.tray_icon.show()
        
        self.data_collector.start()
        
        self.floating_bar.on_detail_requested.connect(self._on_show_detail)
        self.tray_icon.on_show_floating.connect(self._on_show_floating)
        
    def _on_show_detail(self):
        from detail_panel import DetailPanel
        self.detail_panel = DetailPanel(self.data_collector, self.settings_manager)
        self.detail_panel.show()
        
    def _on_show_floating(self):
        self.floating_bar.show()
        self.floating_bar.raise_()
        self.floating_bar.activateWindow()
        
    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    app = SystemMonitorApp()
    app.run()
