from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMenu, QApplication
from PyQt6.QtCore import Qt, QPoint, QTimer, pyqtSignal, QRect
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QCursor, QAction
from charts import MiniChartWidget


class FloatingBar(QWidget):
    on_detail_requested = pyqtSignal()
    
    def __init__(self, data_collector, settings_manager, parent=None):
        super().__init__(parent)
        self.data_collector = data_collector
        self.settings_manager = settings_manager
        
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnTopHint
        )
        
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(280, 120)
        
        self.dragging = False
        self.drag_position = QPoint()
        
        self.cpu_value = 0
        self.memory_value = 0
        self.cpu_history = []
        self.memory_history = []
        self.dark_theme = True
        
        self.setup_ui()
        self.apply_theme()
        
        self.data_collector.data_updated.connect(self.on_data_updated)
        
        self.load_position()
        
        self.snap_distance = 20
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        info_layout = QHBoxLayout()
        
        cpu_layout = QVBoxLayout()
        cpu_label = QLabel("CPU")
        cpu_label.setStyleSheet("color: #64B5F6; font-size: 12px; font-weight: bold;")
        cpu_layout.addWidget(cpu_label)
        
        self.cpu_value_label = QLabel("0%")
        self.cpu_value_label.setStyleSheet("color: #64B5F6; font-size: 24px; font-weight: bold;")
        cpu_layout.addWidget(self.cpu_value_label)
        
        self.cpu_chart = MiniChartWidget()
        cpu_layout.addWidget(self.cpu_chart)
        
        info_layout.addLayout(cpu_layout, 1)
        
        info_layout.addSpacing(20)
        
        memory_layout = QVBoxLayout()
        memory_label = QLabel("内存")
        memory_label.setStyleSheet("color: #81C784; font-size: 12px; font-weight: bold;")
        memory_layout.addWidget(memory_label)
        
        self.memory_value_label = QLabel("0%")
        self.memory_value_label.setStyleSheet("color: #81C784; font-size: 24px; font-weight: bold;")
        memory_layout.addWidget(self.memory_value_label)
        
        self.memory_chart = MiniChartWidget()
        memory_layout.addWidget(self.memory_chart)
        
        info_layout.addLayout(memory_layout, 1)
        
        layout.addLayout(info_layout)
        
        tip_label = QLabel("双击展开 | 右键菜单")
        tip_label.setStyleSheet("color: #999; font-size: 10px;")
        tip_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(tip_label)
        
    def apply_theme(self):
        self.dark_theme = self.settings_manager.get_setting('dark_theme', True)
        self.update()
        
    def on_data_updated(self, data):
        self.cpu_value = data['cpu']
        self.memory_value = data['memory']
        self.cpu_history = data['cpu_history']
        self.memory_history = data['memory_history']
        
        self.cpu_value_label.setText(f"{self.cpu_value:.1f}%")
        self.memory_value_label.setText(f"{self.memory_value:.1f}%")
        
        self.cpu_chart.set_data(self.cpu_history, 100)
        self.memory_chart.set_data(self.memory_history, 100)
        
        if self.cpu_value > 80:
            self.cpu_value_label.setStyleSheet("color: #FF6B6B; font-size: 24px; font-weight: bold;")
        else:
            self.cpu_value_label.setStyleSheet("color: #64B5F6; font-size: 24px; font-weight: bold;")
            
        if self.memory_value > 80:
            self.memory_value_label.setStyleSheet("color: #FF6B6B; font-size: 24px; font-weight: bold;")
        else:
            self.memory_value_label.setStyleSheet("color: #81C784; font-size: 24px; font-weight: bold;")
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        if self.dark_theme:
            painter.setBrush(QColor(30, 30, 40, 230))
            painter.setPen(QPen(QColor(60, 60, 80), 1))
        else:
            painter.setBrush(QColor(245, 245, 245, 230))
            painter.setPen(QPen(QColor(200, 200, 200), 1))
            
        painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 8, 8)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.setCursor(QCursor(Qt.CursorShape.ClosedHandCursor))
            
    def mouseMoveEvent(self, event):
        if self.dragging:
            new_pos = event.globalPosition().toPoint() - self.drag_position
            self.move(new_pos)
            
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
            
            self.snap_to_edge()
            self.save_position()
            
    def snap_to_edge(self):
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        window_geometry = self.frameGeometry()
        
        if window_geometry.left() < self.snap_distance:
            window_geometry.moveLeft(0)
        elif window_geometry.right() > screen_geometry.right() - self.snap_distance:
            window_geometry.moveRight(screen_geometry.right())
            
        if window_geometry.top() < self.snap_distance:
            window_geometry.moveTop(0)
        elif window_geometry.bottom() > screen_geometry.bottom() - self.snap_distance:
            window_geometry.moveBottom(screen_geometry.bottom())
            
        self.move(window_geometry.topLeft())
        
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.on_detail_requested.emit()
            
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        
        show_detail_action = QAction("展开详细面板", self)
        show_detail_action.triggered.connect(self.on_detail_requested.emit)
        menu.addAction(show_detail_action)
        
        menu.addSeparator()
        
        hide_action = QAction("隐藏悬浮窗", self)
        hide_action.triggered.connect(self.hide)
        menu.addAction(hide_action)
        
        menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.on_exit)
        menu.addAction(exit_action)
        
        menu.exec(event.globalPos())
        
    def on_exit(self):
        self.data_collector.stop()
        QApplication.quit()
        
    def save_position(self):
        pos = self.pos()
        self.settings_manager.set_setting('window_x', pos.x())
        self.settings_manager.set_setting('window_y', pos.y())
        
    def load_position(self):
        x = self.settings_manager.get_setting('window_x', 100)
        y = self.settings_manager.get_setting('window_y', 100)
        
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        
        if x < 0 or x > screen_geometry.width() - self.width():
            x = 100
        if y < 0 or y > screen_geometry.height() - self.height():
            y = 100
            
        self.move(x, y)
