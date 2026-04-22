import psutil
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QMenu, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QColor


class ProcessListWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.processes = []
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['进程名', 'PID', 'CPU %', '内存 (MB)', '内存 %'])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1a1a2e;
                border: none;
                gridline-color: #2d2d44;
                selection-background-color: #334155;
                selection-color: #e2e8f0;
            }
            QTableWidget::item {
                background-color: #1e293b;
                color: #e2e8f0;
                padding: 5px;
                border-bottom: 1px solid #2d2d44;
            }
            QTableWidget::item:selected {
                background-color: #334155;
                color: #e2e8f0;
            }
            QTableWidget::item:hover {
                background-color: #2d3748;
                color: #e2e8f0;
            }
            QHeaderView::section {
                background-color: #0f172a;
                color: #e2e8f0;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
            }
            QHeaderView::section:hover {
                background-color: #1e293b;
            }
            QScrollBar:vertical {
                background-color: #1a1a2e;
                width: 12px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #334155;
                min-height: 20px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #475569;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar:horizontal {
                background-color: #1a1a2e;
                height: 12px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background-color: #334155;
                min-width: 20px;
                border-radius: 6px;
            }
            QScrollBar::handle:horizontal:hover {
                background-color: #475569;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0px;
            }
        """)
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        
        vheader = self.table.verticalHeader()
        vheader.setDefaultSectionSize(32)
        
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        layout.addWidget(self.table)
        
    def update_processes(self, processes):
        self.processes = processes
        self.table.setRowCount(len(processes))
        
        for row, proc in enumerate(processes):
            name_item = QTableWidgetItem(proc['name'])
            pid_item = QTableWidgetItem(str(proc['pid']))
            cpu_item = QTableWidgetItem(f"{proc['cpu_percent']:.1f}")
            memory_mb = proc['memory_bytes'] / 1024 / 1024
            memory_item = QTableWidgetItem(f"{memory_mb:.1f}")
            memory_percent_item = QTableWidgetItem(f"{proc['memory_percent']:.1f}")
            
            pid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            cpu_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            memory_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            memory_percent_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            if proc['cpu_percent'] > 50:
                cpu_item.setForeground(QColor(255, 100, 100))
                
            if proc['memory_percent'] > 50:
                memory_percent_item.setForeground(QColor(255, 100, 100))
            
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, pid_item)
            self.table.setItem(row, 2, cpu_item)
            self.table.setItem(row, 3, memory_item)
            self.table.setItem(row, 4, memory_percent_item)
            
    def show_context_menu(self, pos):
        if not self.processes:
            return
            
        index = self.table.indexAt(pos)
        if not index.isValid():
            return
            
        row = index.row()
        if row >= len(self.processes):
            return
            
        proc = self.processes[row]
        
        menu = QMenu(self)
        
        kill_action = QAction(f"结束进程: {proc['name']} ({proc['pid']})", self)
        kill_action.triggered.connect(lambda: self.kill_process(proc['pid']))
        menu.addAction(kill_action)
        
        menu.exec(self.table.viewport().mapToGlobal(pos))
        
    def kill_process(self, pid):
        reply = QMessageBox.question(
            self,
            "确认结束进程",
            f"确定要结束进程 PID {pid} 吗？\n这可能导致数据丢失。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                proc = psutil.Process(pid)
                proc.terminate()
                
                try:
                    proc.wait(timeout=3)
                except psutil.TimeoutExpired:
                    proc.kill()
                    
                QMessageBox.information(self, "成功", f"进程 PID {pid} 已结束。")
            except psutil.NoSuchProcess:
                QMessageBox.warning(self, "警告", f"进程 PID {pid} 不存在。")
            except psutil.AccessDenied:
                QMessageBox.warning(self, "错误", f"没有权限结束进程 PID {pid}。\n请以管理员身份运行。")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"结束进程失败: {str(e)}")
