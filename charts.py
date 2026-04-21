from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QLinearGradient, QBrush
import pyqtgraph as pg


class MiniChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(120, 50)
        self.data = []
        self.max_value = 100
        
    def set_data(self, data, max_value=100):
        self.data = data
        self.max_value = max_value
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        width = rect.width()
        height = rect.height()
        
        painter.fillRect(rect, QColor(40, 40, 50))
        
        if len(self.data) < 2:
            painter.end()
            return
            
        pen = QPen(QColor(100, 180, 255), 1.5)
        painter.setPen(pen)
        
        max_points = 60
        data_points = self.data[-max_points:] if len(self.data) > max_points else self.data
        
        points = []
        for i, value in enumerate(data_points):
            x = int((i / (len(data_points) - 1)) * (width - 20)) + 10
            y = int(height - (value / self.max_value) * (height - 20)) - 10
            points.append((x, y))
            
        if len(points) >= 2:
            for i in range(len(points) - 1):
                x1, y1 = points[i]
                x2, y2 = points[i + 1]
                painter.drawLine(x1, y1, x2, y2)
                
            gradient = QLinearGradient(0, 0, 0, height)
            gradient.setColorAt(0, QColor(100, 180, 255, 80))
            gradient.setColorAt(1, QColor(100, 180, 255, 10))
            
            brush = QBrush(gradient)
            painter.setBrush(brush)
            painter.setPen(Qt.PenStyle.NoPen)
            
            path = []
            path.append((points[0][0], height))
            for x, y in points:
                path.append((x, y))
            path.append((points[-1][0], height))
            
            from PyQt6.QtGui import QPainterPath
            qpath = QPainterPath()
            qpath.moveTo(path[0][0], path[0][1])
            for x, y in path[1:]:
                qpath.lineTo(x, y)
            qpath.closeSubpath()
            painter.drawPath(qpath)
            
        painter.end()


class TrendChartWidget(QWidget):
    def __init__(self, title, color, parent=None):
        super().__init__(parent)
        self.title = title
        self.color = color
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
        
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('#1a1a2e')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setMouseEnabled(x=False, y=False)
        self.plot_widget.setMenuEnabled(False)
        self.plot_widget.hideAxis('bottom')
        
        self.plot_widget.setYRange(0, 100)
        
        self.data_line = self.plot_widget.plot(pen=pg.mkPen(color=color, width=2))
        self.fill_item = None
        
        self.current_value = 0
        
        layout.addWidget(self.plot_widget)
        
        self.value_label = QLabel("当前值: 0%")
        self.value_label.setStyleSheet(f"color: {color}; font-size: 12px;")
        layout.addWidget(self.value_label)
        
    def update_data(self, data, current_value, unit="%", max_value=100):
        if not data:
            return
            
        self.current_value = current_value
        x = list(range(len(data)))
        
        self.data_line.setData(x, data)
        
        if self.fill_item:
            self.plot_widget.removeItem(self.fill_item)
            
        brush_color = QColor(self.color)
        brush_color.setAlpha(50)
        self.fill_item = pg.FillBetweenItem(
            pg.PlotDataItem(x, [0] * len(data)),
            pg.PlotDataItem(x, data),
            brush=pg.mkBrush(brush_color)
        )
        self.plot_widget.addItem(self.fill_item)
        
        self.plot_widget.setYRange(0, max(max(data) * 1.2, max_value))
        
        if unit == "%":
            self.value_label.setText(f"当前值: {current_value:.1f}%")
        elif unit == "MB/s":
            self.value_label.setText(f"当前值: {current_value / 1024 / 1024:.2f} MB/s")
        else:
            self.value_label.setText(f"当前值: {current_value:.1f} {unit}")


class NetworkChartWidget(QWidget):
    def __init__(self, title, color, parent=None):
        super().__init__(parent)
        self.title = title
        self.color = color
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
        
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('#1a1a2e')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setMouseEnabled(x=False, y=False)
        self.plot_widget.setMenuEnabled(False)
        self.plot_widget.hideAxis('bottom')
        
        self.send_line = self.plot_widget.plot(pen=pg.mkPen(color='#FF6B6B', width=2), name='上传')
        self.recv_line = self.plot_widget.plot(pen=pg.mkPen(color='#4ECDC4', width=2), name='下载')
        
        layout.addWidget(self.plot_widget)
        
        self.value_label = QLabel("上传: 0 MB/s | 下载: 0 MB/s")
        self.value_label.setStyleSheet(f"color: {color}; font-size: 12px;")
        layout.addWidget(self.value_label)
        
    def update_data(self, send_data, recv_data, current_send, current_recv):
        if not send_data or not recv_data:
            return
            
        x = list(range(len(send_data)))
        
        self.send_line.setData(x, [s / 1024 / 1024 for s in send_data])
        self.recv_line.setData(x, [r / 1024 / 1024 for r in recv_data])
        
        max_value = max(
            max(send_data) / 1024 / 1024 if send_data else 0,
            max(recv_data) / 1024 / 1024 if recv_data else 0
        )
        if max_value > 0:
            self.plot_widget.setYRange(0, max_value * 1.2)
        
        self.value_label.setText(
            f"上传: {current_send / 1024 / 1024:.2f} MB/s | "
            f"下载: {current_recv / 1024 / 1024:.2f} MB/s"
        )
