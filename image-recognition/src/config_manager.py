# -*- coding: utf-8 -*-
import sqlite3
import json
import os
from typing import Dict, List, Optional

CONFIG_DB_PATH = os.path.join(os.path.dirname(__file__), '../config.db')

class ConfigManager:
    def __init__(self, db_path: str = CONFIG_DB_PATH):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        conn.execute('PRAGMA encoding = "UTF-8"')
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS platforms (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                icon TEXT NOT NULL,
                api_url TEXT,
                api_key TEXT,
                model TEXT,
                default_width INTEGER DEFAULT 1024,
                default_height INTEGER DEFAULT 1024,
                strength REAL DEFAULT 0.7,
                max_tokens INTEGER DEFAULT 2000,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS defaults (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        self._insert_default_platforms()
    
    def _insert_default_platforms(self):
        default_platforms = [
            {
                'id': 'local',
                'name': '本地部署',
                'icon': '🖥️',
                'api_url': '',
                'api_key': '',
                'model': 'moondream',
                'default_width': 1024,
                'default_height': 1024,
                'strength': 0.7,
                'max_tokens': 1000
            }
        ]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for platform in default_platforms:
            cursor.execute('SELECT id FROM platforms WHERE id = ?', (platform['id'],))
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO platforms 
                    (id, name, icon, api_url, api_key, model, default_width, default_height, strength, max_tokens)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    platform['id'], platform['name'], platform['icon'],
                    platform['api_url'], platform['api_key'], platform['model'],
                    platform['default_width'], platform['default_height'],
                    platform['strength'], platform['max_tokens']
                ))
        
        conn.commit()
        conn.close()
    
    def get_all_platforms(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM platforms ORDER BY created_at')
        rows = cursor.fetchall()
        conn.close()
        
        columns = ['id', 'name', 'icon', 'api_url', 'api_key', 'model', 
                   'default_width', 'default_height', 'strength', 'max_tokens',
                   'created_at', 'updated_at']
        
        return [dict(zip(columns, row)) for row in rows]
    
    def get_platform(self, platform_id: str) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM platforms WHERE id = ?', (platform_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            columns = ['id', 'name', 'icon', 'api_url', 'api_key', 'model', 
                       'default_width', 'default_height', 'strength', 'max_tokens',
                       'created_at', 'updated_at']
            return dict(zip(columns, row))
        return None
    
    def save_platform(self, platform: Dict):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM platforms WHERE id = ?', (platform['id'],))
        if cursor.fetchone():
            cursor.execute('''
                UPDATE platforms SET 
                    name = ?, icon = ?, api_url = ?, api_key = ?, model = ?,
                    default_width = ?, default_height = ?, strength = ?, max_tokens = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (
                platform['name'], platform['icon'], platform['api_url'], platform['api_key'],
                platform['model'], platform['default_width'], platform['default_height'],
                platform['strength'], platform['max_tokens'],
                platform['id']
            ))
        else:
            cursor.execute('''
                INSERT INTO platforms 
                (id, name, icon, api_url, api_key, model, default_width, default_height, strength, max_tokens)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                platform['id'], platform['name'], platform['icon'],
                platform['api_url'], platform['api_key'], platform['model'],
                platform['default_width'], platform['default_height'],
                platform['strength'], platform['max_tokens']
            ))
        
        conn.commit()
        conn.close()
    
    def delete_platform(self, platform_id: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM platforms WHERE id = ?', (platform_id,))
        conn.commit()
        conn.close()
    
    def get_default(self, key: str) -> Optional[str]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT value FROM defaults WHERE key = ?', (key,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
    
    def set_default(self, key: str, value: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT key FROM defaults WHERE key = ?', (key,))
        if cursor.fetchone():
            cursor.execute('UPDATE defaults SET value = ?, updated_at = CURRENT_TIMESTAMP WHERE key = ?', (value, key))
        else:
            cursor.execute('INSERT INTO defaults (key, value) VALUES (?, ?)', (key, value))
        
        conn.commit()
        conn.close()
    
    def get_all_defaults(self) -> Dict[str, str]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT key, value FROM defaults')
        rows = cursor.fetchall()
        conn.close()
        return {row[0]: row[1] for row in rows}
    
    def get_app_setting(self, key: str) -> Optional[str]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT value FROM app_settings WHERE key = ?', (key,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
    
    def set_app_setting(self, key: str, value: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT key FROM app_settings WHERE key = ?', (key,))
        if cursor.fetchone():
            cursor.execute('UPDATE app_settings SET value = ?, updated_at = CURRENT_TIMESTAMP WHERE key = ?', (value, key))
        else:
            cursor.execute('INSERT INTO app_settings (key, value) VALUES (?, ?)', (key, value))
        
        conn.commit()
        conn.close()
    
    def export_config(self) -> Dict:
        return {
            'platforms': self.get_all_platforms(),
            'defaults': self.get_all_defaults()
        }
    
    def import_config(self, config: Dict):
        if 'platforms' in config:
            for platform in config['platforms']:
                self.save_platform(platform)
        
        if 'defaults' in config:
            for key, value in config['defaults'].items():
                self.set_default(key, value)

config_manager = ConfigManager()

if __name__ == '__main__':
    cm = ConfigManager()
    print("Platforms:", cm.get_all_platforms())
    print("Defaults:", cm.get_all_defaults())