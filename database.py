import sqlite3
from datetime import datetime
from typing import Optional
import os


class Database:
    """Database manager for storing crawled web content."""
    
    def __init__(self, db_path: str = "zte_crawler.db"):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path
        self.conn = None
        self.init_db()
    
    def init_db(self):
        """Initialize database and create tables."""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                content TEXT,
                level INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_url ON pages(url)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_level ON pages(level)
        ''')
        
        self.conn.commit()
    
    def insert_page(self, url: str, title: Optional[str], content: str, level: int) -> bool:
        """
        Insert a page record into the database.
        
        Args:
            url: The page URL
            title: The page title
            content: The extracted text content
            level: The link level (1-3)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO pages (url, title, content, level, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (url, title, content, level, datetime.now().isoformat()))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error inserting page {url}: {e}")
            return False
    
    def page_exists(self, url: str) -> bool:
        """Check if a page already exists in the database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT 1 FROM pages WHERE url = ?', (url,))
            return cursor.fetchone() is not None
        except sqlite3.Error as e:
            print(f"Error checking page existence: {e}")
            return False
    
    def get_pages_by_level(self, level: int):
        """Get all pages at a specific level."""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT url, title, level FROM pages WHERE level = ?', (level,))
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error retrieving pages: {e}")
            return []
    
    def get_all_pages(self):
        """Get all pages from database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT url, title, level, timestamp FROM pages ORDER BY level, timestamp')
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error retrieving all pages: {e}")
            return []
    
    def get_page_count(self) -> int:
        """Get total count of pages in database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM pages')
            return cursor.fetchone()[0]
        except sqlite3.Error as e:
            print(f"Error getting page count: {e}")
            return 0
    
    def get_level_counts(self) -> dict:
        """Get count of pages by level."""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT level, COUNT(*) FROM pages GROUP BY level ORDER BY level')
            return {level: count for level, count in cursor.fetchall()}
        except sqlite3.Error as e:
            print(f"Error getting level counts: {e}")
            return {}
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
