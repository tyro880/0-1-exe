import sqlite3
import os
from PyQt6.QtCore import QObject, pyqtSignal


class SettingsManager(QObject):
    settings_changed = pyqtSignal()
    
    def __init__(self, db_path=None):
        super().__init__()
        if db_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base_dir, 'settings.db')
        self.db_path = db_path
        self._init_db()
        
    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                type TEXT
            )
        ''')
        
        default_settings = [
            ('sample_interval', '1', 'int'),
            ('cpu_threshold', '80', 'int'),
            ('dark_theme', 'true', 'bool'),
            ('window_x', '100', 'int'),
            ('window_y', '100', 'int')
        ]
        
        for key, value, type_ in default_settings:
            cursor.execute('''
                INSERT OR IGNORE INTO settings (key, value, type)
                VALUES (?, ?, ?)
            ''', (key, value, type_))
            
        conn.commit()
        conn.close()
        
    def get_setting(self, key, default=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT value, type FROM settings WHERE key = ?', (key,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            value, type_ = result
            if type_ == 'int':
                return int(value)
            elif type_ == 'bool':
                return value.lower() == 'true'
            elif type_ == 'float':
                return float(value)
            else:
                return value
        return default
        
    def set_setting(self, key, value):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if isinstance(value, int):
            type_ = 'int'
            value_str = str(value)
        elif isinstance(value, bool):
            type_ = 'bool'
            value_str = 'true' if value else 'false'
        elif isinstance(value, float):
            type_ = 'float'
            value_str = str(value)
        else:
            type_ = 'str'
            value_str = str(value)
            
        cursor.execute('''
            INSERT OR REPLACE INTO settings (key, value, type)
            VALUES (?, ?, ?)
        ''', (key, value_str, type_))
        
        conn.commit()
        conn.close()
        self.settings_changed.emit()
        
    def get_all_settings(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT key, value, type FROM settings')
        results = cursor.fetchall()
        conn.close()
        
        settings = {}
        for key, value, type_ in results:
            if type_ == 'int':
                settings[key] = int(value)
            elif type_ == 'bool':
                settings[key] = value.lower() == 'true'
            elif type_ == 'float':
                settings[key] = float(value)
            else:
                settings[key] = value
                
        return settings
