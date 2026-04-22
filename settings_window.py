from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QSpinBox, QCheckBox, QPushButton, QGroupBox,
                               QMessageBox, QSlider)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class SettingsWindow(QWidget):
    def __init__(self, settings_manager, parent=None):
        super().__init__(parent)
        self.settings_manager = settings_manager
        
        self.setWindowTitle("设置")
        self.setMinimumSize(400, 350)
        self.setFixedSize(400, 350)
        
        self.setup_ui()
        self.load_settings()
        self.apply_theme()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        title_label = QLabel("系统监控设置")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        sampling_group = QGroupBox("数据采集设置")
        sampling_layout = QVBoxLayout(sampling_group)
        sampling_layout.setSpacing(10)
        
        interval_layout = QHBoxLayout()
        interval_label = QLabel("采样间隔 (秒):")
        interval_label.setMinimumWidth(120)
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 10)
        self.interval_spin.setValue(1)
        self.interval_spin.setSuffix(" 秒")
        interval_layout.addWidget(interval_label)
        interval_layout.addWidget(self.interval_spin)
        interval_layout.addStretch()
        sampling_layout.addLayout(interval_layout)
        
        main_layout.addWidget(sampling_group)
        
        alert_group = QGroupBox("告警设置")
        alert_layout = QVBoxLayout(alert_group)
        alert_layout.setSpacing(10)
        
        cpu_threshold_layout = QHBoxLayout()
        cpu_threshold_label = QLabel("CPU 告警阈值:")
        cpu_threshold_label.setMinimumWidth(120)
        self.cpu_threshold_spin = QSpinBox()
        self.cpu_threshold_spin.setRange(50, 100)
        self.cpu_threshold_spin.setValue(80)
        self.cpu_threshold_spin.setSuffix(" %")
        cpu_threshold_layout.addWidget(cpu_threshold_label)
        cpu_threshold_layout.addWidget(self.cpu_threshold_spin)
        cpu_threshold_layout.addStretch()
        alert_layout.addLayout(cpu_threshold_layout)
        
        threshold_desc = QLabel("CPU 使用率连续超过此阈值 10 秒将发送系统通知")
        threshold_desc.setStyleSheet("color: #888; font-size: 11px;")
        threshold_desc.setWordWrap(True)
        alert_layout.addWidget(threshold_desc)
        
        main_layout.addWidget(alert_group)
        
        appearance_group = QGroupBox("外观设置")
        appearance_layout = QVBoxLayout(appearance_group)
        appearance_layout.setSpacing(10)
        
        self.dark_theme_check = QCheckBox("使用暗色主题")
        appearance_layout.addWidget(self.dark_theme_check)
        
        main_layout.addWidget(appearance_group)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.save_button = QPushButton("保存设置")
        self.save_button.setMinimumWidth(120)
        self.save_button.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_button)
        
        main_layout.addLayout(button_layout)
        
    def load_settings(self):
        sample_interval = self.settings_manager.get_setting('sample_interval', 1)
        cpu_threshold = self.settings_manager.get_setting('cpu_threshold', 80)
        dark_theme = self.settings_manager.get_setting('dark_theme', True)
        
        self.interval_spin.setValue(sample_interval)
        self.cpu_threshold_spin.setValue(cpu_threshold)
        self.dark_theme_check.setChecked(dark_theme)
        
    def save_settings(self):
        sample_interval = self.interval_spin.value()
        cpu_threshold = self.cpu_threshold_spin.value()
        dark_theme = self.dark_theme_check.isChecked()
        
        self.settings_manager.set_setting('sample_interval', sample_interval)
        self.settings_manager.set_setting('cpu_threshold', cpu_threshold)
        self.settings_manager.set_setting('dark_theme', dark_theme)
        
        QMessageBox.information(
            self,
            "保存成功",
            "设置已保存！\n\n采样间隔和 CPU 阈值将在下次启动时生效。",
            QMessageBox.StandardButton.Ok
        )
        
    def apply_theme(self):
        dark_theme = self.settings_manager.get_setting('dark_theme', True)
        if dark_theme:
            self.setStyleSheet("""
                QWidget {
                    background-color: #1a1a2e;
                    color: #e0e0e0;
                }
                QGroupBox {
                    border: 1px solid #0f3460;
                    border-radius: 5px;
                    margin-top: 10px;
                    padding-top: 10px;
                    font-weight: bold;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px;
                }
                QSpinBox {
                    background-color: #16213e;
                    border: 1px solid #0f3460;
                    border-radius: 3px;
                    padding: 5px;
                    min-width: 80px;
                }
                QSpinBox::up-button, QSpinBox::down-button {
                    background-color: #0f3460;
                    border: none;
                    width: 20px;
                }
                QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                    background-color: #1a4a8a;
                }
                QCheckBox {
                    spacing: 10px;
                }
                QCheckBox::indicator {
                    width: 18px;
                    height: 18px;
                    border: 1px solid #0f3460;
                    border-radius: 3px;
                    background-color: #16213e;
                }
                QCheckBox::indicator:checked {
                    background-color: #4CAF50;
                    border-color: #4CAF50;
                }
                QPushButton {
                    background-color: #0f3460;
                    border: 1px solid #1a4a8a;
                    border-radius: 5px;
                    padding: 8px 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1a4a8a;
                }
                QPushButton:pressed {
                    background-color: #0a2440;
                }
            """)
        else:
            self.setStyleSheet("""
                QWidget {
                    background-color: #f5f5f5;
                    color: #333;
                }
                QGroupBox {
                    border: 1px solid #e0e0e0;
                    border-radius: 5px;
                    margin-top: 10px;
                    padding-top: 10px;
                    font-weight: bold;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px;
                }
                QSpinBox {
                    background-color: #ffffff;
                    border: 1px solid #e0e0e0;
                    border-radius: 3px;
                    padding: 5px;
                    min-width: 80px;
                }
                QSpinBox::up-button, QSpinBox::down-button {
                    background-color: #e0e0e0;
                    border: none;
                    width: 20px;
                }
                QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                    background-color: #d0d0d0;
                }
                QCheckBox {
                    spacing: 10px;
                }
                QCheckBox::indicator {
                    width: 18px;
                    height: 18px;
                    border: 1px solid #e0e0e0;
                    border-radius: 3px;
                    background-color: #ffffff;
                }
                QCheckBox::indicator:checked {
                    background-color: #4CAF50;
                    border-color: #4CAF50;
                }
                QPushButton {
                    background-color: #2196F3;
                    border: 1px solid #1976D2;
                    border-radius: 5px;
                    padding: 8px 20px;
                    font-weight: bold;
                    color: white;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
                QPushButton:pressed {
                    background-color: #0D47A1;
                }
            """)
