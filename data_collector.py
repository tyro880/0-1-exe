import os
import sys
import psutil
import time
from collections import deque
from PyQt6.QtCore import QThread, pyqtSignal, QMutex, QMutexLocker


def get_system_drive():
    if sys.platform.startswith('win'):
        drive, _ = os.path.splitdrive(sys.executable)
        if drive:
            return drive + '\\'
        partitions = psutil.disk_partitions()
        for p in partitions:
            if 'fixed' in p.opts.lower() and p.mountpoint:
                return p.mountpoint
        return 'C:\\'
    else:
        return '/'


class RingBuffer:
    def __init__(self, max_size=60):
        self.max_size = max_size
        self.data = deque(maxlen=max_size)
        
    def append(self, value):
        self.data.append(value)
        
    def get_all(self):
        return list(self.data)
    
    def get_last(self, n=None):
        if n is None:
            return list(self.data)
        return list(self.data)[-n:]


class DataCollector(QThread):
    data_updated = pyqtSignal(dict)
    cpu_alert = pyqtSignal(float)
    
    def __init__(self, settings_manager):
        super().__init__()
        self.settings_manager = settings_manager
        self.is_running = True
        self.mutex = QMutex()
        
        self.cpu_buffer = RingBuffer(60)
        self.memory_buffer = RingBuffer(60)
        self.disk_buffer = RingBuffer(60)
        self.network_send_buffer = RingBuffer(60)
        self.network_recv_buffer = RingBuffer(60)
        
        self.last_net_io = psutil.net_io_counters()
        self.last_net_time = time.time()
        
        self.cpu_alert_duration = 0
        self.cpu_threshold = self.settings_manager.get_setting('cpu_threshold', 80)
        self.sample_interval = self.settings_manager.get_setting('sample_interval', 1)
        
        self._process_list = []
        self._current_data = {
            'cpu_history': [],
            'memory_history': [],
            'disk_history': [],
            'network_send_history': [],
            'network_recv_history': [],
            'processes': []
        }
        
    def run(self):
        while self.is_running:
            self.collect_data()
            time.sleep(self.sample_interval)
            
    def collect_data(self):
        try:
            cpu_percent = psutil.cpu_percent(interval=None)
        except:
            cpu_percent = 0
            
        try:
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
        except:
            memory_percent = 0
            
        try:
            system_drive = get_system_drive()
            disk = psutil.disk_usage(system_drive)
            disk_percent = disk.percent
        except:
            disk_percent = 0
            
        try:
            current_net_io = psutil.net_io_counters()
            current_time = time.time()
            time_diff = current_time - self.last_net_time
            
            if time_diff > 0:
                bytes_sent_rate = (current_net_io.bytes_sent - self.last_net_io.bytes_sent) / time_diff
                bytes_recv_rate = (current_net_io.bytes_recv - self.last_net_io.bytes_recv) / time_diff
            else:
                bytes_sent_rate = 0
                bytes_recv_rate = 0
                
            self.last_net_io = current_net_io
            self.last_net_time = current_time
        except:
            bytes_sent_rate = 0
            bytes_recv_rate = 0
        
        self.cpu_buffer.append(cpu_percent)
        self.memory_buffer.append(memory_percent)
        self.disk_buffer.append(disk_percent)
        self.network_send_buffer.append(bytes_sent_rate)
        self.network_recv_buffer.append(bytes_recv_rate)
        
        self.check_cpu_alert(cpu_percent)
        
        self.update_process_list()
        
        with QMutexLocker(self.mutex):
            self._current_data = {
                'cpu': cpu_percent,
                'memory': memory_percent,
                'disk': disk_percent,
                'network_send': bytes_sent_rate,
                'network_recv': bytes_recv_rate,
                'cpu_history': self.cpu_buffer.get_all().copy(),
                'memory_history': self.memory_buffer.get_all().copy(),
                'disk_history': self.disk_buffer.get_all().copy(),
                'network_send_history': self.network_send_buffer.get_all().copy(),
                'network_recv_history': self.network_recv_buffer.get_all().copy(),
                'processes': [p.copy() for p in self._process_list]
            }
        
        self.data_updated.emit(self._current_data)
        
    def check_cpu_alert(self, cpu_percent):
        self.cpu_threshold = self.settings_manager.get_setting('cpu_threshold', 80)
        
        if cpu_percent >= self.cpu_threshold:
            self.cpu_alert_duration += self.sample_interval
            if self.cpu_alert_duration >= 10:
                self.cpu_alert.emit(cpu_percent)
                self.cpu_alert_duration = 0
        else:
            self.cpu_alert_duration = 0
            
    def update_process_list(self):
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'memory_percent']):
            try:
                pinfo = proc.info
                processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'cpu_percent': pinfo['cpu_percent'] or 0,
                    'memory_bytes': pinfo['memory_info'].rss if pinfo['memory_info'] else 0,
                    'memory_percent': pinfo['memory_percent'] or 0
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
                
        processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        with QMutexLocker(self.mutex):
            self._process_list = processes[:20]
        
    def get_current_data(self):
        with QMutexLocker(self.mutex):
            return {
                'cpu_history': self.cpu_buffer.get_all().copy(),
                'memory_history': self.memory_buffer.get_all().copy(),
                'disk_history': self.disk_buffer.get_all().copy(),
                'network_send_history': self.network_send_buffer.get_all().copy(),
                'network_recv_history': self.network_recv_buffer.get_all().copy(),
                'processes': [p.copy() for p in self._process_list]
            }
        
    def stop(self):
        self.is_running = False
        self.wait()
