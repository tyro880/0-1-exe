from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication, QMessageBox
from PyQt6.QtCore import pyqtSignal, QObject, Qt
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor, QFont


class SystemTrayIcon(QSystemTrayIcon):
    on_show_floating = pyqtSignal()
    
    def __init__(self, floating_bar, data_collector, settings_manager, parent=None):
        super().__init__(parent)
        self.floating_bar = floating_bar
        self.data_collector = data_collector
        self.settings_manager = settings_manager
        
        self.settings_window = None
        self.detail_panel = None
        
        self.create_icon()
        self.setup_menu()
        
        self.activated.connect(self.on_tray_activated)
        self.data_collector.cpu_alert.connect(self.on_cpu_alert)
        self.data_collector.data_updated.connect(self.on_data_updated)
        
    def create_icon(self):
        pixmap = QPixmap(64, 64)
        pixmap.fill(QColor(0, 0, 0, 0))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        painter.setBrush(QColor(30, 136, 229))
        painter.setPen(QColor(30, 136, 229))
        painter.drawEllipse(8, 8, 48, 48)
        
        painter.setPen(QColor(255, 255, 255))
        font = QFont("Arial", 14, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), 
                         int(Qt.AlignmentFlag.AlignCenter) | int(Qt.AlignmentFlag.AlignVCenter), "M")
        
        painter.end()
        
        self.setIcon(QIcon(pixmap))
        self.setToolTip("系统监控")
        
    def setup_menu(self):
        menu = QMenu()
        
        show_floating_action = QAction("显示悬浮窗", self)
        show_floating_action.triggered.connect(self.show_floating_bar)
        menu.addAction(show_floating_action)
        
        hide_floating_action = QAction("隐藏悬浮窗", self)
        hide_floating_action.triggered.connect(self.hide_floating_bar)
        menu.addAction(hide_floating_action)
        
        show_detail_action = QAction("展开详细面板", self)
        show_detail_action.triggered.connect(self.show_detail_panel)
        menu.addAction(show_detail_action)
        
        menu.addSeparator()
        
        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self.show_settings)
        menu.addAction(settings_action)
        
        menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.on_exit)
        menu.addAction(exit_action)
        
        self.setContextMenu(menu)
        
    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.toggle_floating_bar()
            
    def toggle_floating_bar(self):
        if self.floating_bar.isVisible():
            self.floating_bar.hide()
        else:
            self.floating_bar.show()
            self.floating_bar.raise_()
            self.floating_bar.activateWindow()
            
    def show_floating_bar(self):
        self.floating_bar.show()
        self.floating_bar.raise_()
        self.floating_bar.activateWindow()
        self.on_show_floating.emit()
        
    def hide_floating_bar(self):
        self.floating_bar.hide()
        
    def show_detail_panel(self):
        from detail_panel import DetailPanel
        self.detail_panel = DetailPanel(self.data_collector, self.settings_manager)
        self.detail_panel.show()
        self.detail_panel.raise_()
        self.detail_panel.activateWindow()
        
    def show_settings(self):
        from settings_window import SettingsWindow
        self.settings_window = SettingsWindow(self.settings_manager)
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()
        
    def on_cpu_alert(self, cpu_percent):
        threshold = self.settings_manager.get_setting('cpu_threshold', 80)
        self.showMessage(
            "CPU 告警",
            f"CPU 使用率已连续超过 {threshold}% 达 10 秒！\n当前使用率: {cpu_percent:.1f}%",
            QSystemTrayIcon.MessageIcon.Critical,
            5000
        )
        
    def on_data_updated(self, data):
        cpu = data['cpu']
        memory = data['memory']
        self.setToolTip(f"系统监控\nCPU: {cpu:.1f}% | 内存: {memory:.1f}%")
        
    def on_exit(self):
        reply = QMessageBox.question(
            None,
            "确认退出",
            "确定要退出系统监控吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.data_collector.stop()
            QApplication.quit()
