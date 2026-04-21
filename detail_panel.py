from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QFrame, QGridLayout)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from charts import TrendChartWidget, NetworkChartWidget
from process_list import ProcessListWidget


class DetailPanel(QWidget):
    def __init__(self, data_collector, settings_manager, parent=None):
        super().__init__(parent)
        self.data_collector = data_collector
        self.settings_manager = settings_manager
        
        self.setWindowTitle("系统监控 - 详细面板")
        self.setMinimumSize(850, 850)
        self.resize(850, 850)
        
        self.setup_ui()
        self.apply_theme()
        
        self.data_collector.data_updated.connect(self.on_data_updated)
        
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.manual_update)
        self.update_timer.start(3000)
        
        initial_data = self.data_collector.get_current_data()
        if initial_data['cpu_history']:
            self.update_display(initial_data)
            
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        title_label = QLabel("系统监控 - 详细面板")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        charts_container = QWidget()
        charts_container.setFixedHeight(340)
        charts_layout = QGridLayout(charts_container)
        charts_layout.setContentsMargins(0, 0, 0, 0)
        charts_layout.setSpacing(10)
        
        self.cpu_chart = TrendChartWidget("CPU 使用率", "#64B5F6")
        self.cpu_chart.setMaximumHeight(160)
        charts_layout.addWidget(self.cpu_chart, 0, 0)
        
        self.memory_chart = TrendChartWidget("内存使用率", "#81C784")
        self.memory_chart.setMaximumHeight(160)
        charts_layout.addWidget(self.memory_chart, 0, 1)
        
        self.disk_chart = TrendChartWidget("磁盘使用率", "#FFB74D")
        self.disk_chart.setMaximumHeight(160)
        charts_layout.addWidget(self.disk_chart, 1, 0)
        
        self.network_chart = NetworkChartWidget("网络流量", "#BA68C8")
        self.network_chart.setMaximumHeight(160)
        charts_layout.addWidget(self.network_chart, 1, 1)
        
        main_layout.addWidget(charts_container)
        
        processes_label = QLabel("Top 20 进程 (按 CPU 排序)")
        processes_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        main_layout.addWidget(processes_label)
        
        self.process_list = ProcessListWidget()
        self.process_list.setMinimumHeight(380)
        self.process_list.setMaximumHeight(600)
        main_layout.addWidget(self.process_list, 1)
        
    def apply_theme(self):
        dark_theme = self.settings_manager.get_setting('dark_theme', True)
        if dark_theme:
            self.setStyleSheet("""
                QWidget {
                    background-color: #1a1a2e;
                    color: #e0e0e0;
                }
                QFrame {
                    background-color: #16213e;
                    border-radius: 8px;
                    border: 1px solid #0f3460;
                }
                QTableWidget {
                    background-color: #16213e;
                    border: 1px solid #0f3460;
                    gridline-color: #0f3460;
                }
                QTableWidget::item {
                    padding: 5px;
                }
                QTableWidget::item:selected {
                    background-color: #0f3460;
                }
                QHeaderView::section {
                    background-color: #0f3460;
                    color: #e0e0e0;
                    padding: 5px;
                    border: none;
                    font-weight: bold;
                }
                QScrollBar:vertical {
                    background-color: #1a1a2e;
                    width: 12px;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical {
                    background-color: #0f3460;
                    border-radius: 6px;
                    min-height: 20px;
                }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                    height: 0px;
                }
            """)
        else:
            self.setStyleSheet("""
                QWidget {
                    background-color: #f5f5f5;
                    color: #333;
                }
                QFrame {
                    background-color: #ffffff;
                    border-radius: 8px;
                    border: 1px solid #e0e0e0;
                }
                QTableWidget {
                    background-color: #ffffff;
                    border: 1px solid #e0e0e0;
                    gridline-color: #e0e0e0;
                }
                QTableWidget::item {
                    padding: 5px;
                }
                QTableWidget::item:selected {
                    background-color: #e3f2fd;
                }
                QHeaderView::section {
                    background-color: #f5f5f5;
                    color: #333;
                    padding: 5px;
                    border: none;
                    font-weight: bold;
                }
            """)
            
    def on_data_updated(self, data):
        self.update_display(data)
        
    def manual_update(self):
        pass
        
    def update_display(self, data):
        cpu_history = data.get('cpu_history', [])
        memory_history = data.get('memory_history', [])
        disk_history = data.get('disk_history', [])
        network_send_history = data.get('network_send_history', [])
        network_recv_history = data.get('network_recv_history', [])
        processes = data.get('processes', [])
        
        current_cpu = cpu_history[-1] if cpu_history else 0
        current_memory = memory_history[-1] if memory_history else 0
        current_disk = disk_history[-1] if disk_history else 0
        current_send = network_send_history[-1] if network_send_history else 0
        current_recv = network_recv_history[-1] if network_recv_history else 0
        
        self.cpu_chart.update_data(cpu_history, current_cpu, "%", 100)
        self.memory_chart.update_data(memory_history, current_memory, "%", 100)
        self.disk_chart.update_data(disk_history, current_disk, "%", 100)
        self.network_chart.update_data(network_send_history, network_recv_history, 
                                        current_send, current_recv)
        
        self.process_list.update_processes(processes)
        
    def closeEvent(self, event):
        self.update_timer.stop()
        event.accept()
