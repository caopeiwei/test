#!/usr/bin/env python3
"""
Test script for the ZTE crawler.
This script provides unit tests and integration tests for the crawler functionality.
"""

import unittest
import os
import tempfile
from urllib.parse import urlparse
from crawler import ZTECrawler
from database import Database


class TestURLNormalization(unittest.TestCase):
    """Test URL normalization."""
    
    def setUp(self):
        self.crawler = ZTECrawler()
    
    def tearDown(self):
        self.crawler.close()
    
    def test_normalize_absolute_url(self):
        """Test normalizing absolute URL."""
        url = "https://www.zte.com.cn/en/about"
        normalized = self.crawler._normalize_url(url)
        self.assertEqual(normalized, url)
    
    def test_normalize_relative_url(self):
        """Test normalizing relative URL."""
        url = "/en/about"
        normalized = self.crawler._normalize_url(url)
        self.assertEqual(normalized, "https://www.zte.com.cn/en/about")
    
    def test_remove_fragment(self):
        """Test removing URL fragments."""
        url = "https://www.zte.com.cn/about#section"
        normalized = self.crawler._normalize_url(url)
        self.assertEqual(normalized, "https://www.zte.com.cn/about")
    
    def test_filter_external_urls(self):
        """Test filtering out external URLs."""
        url = "https://example.com"
        normalized = self.crawler._normalize_url(url)
        self.assertIsNone(normalized)
    
    def test_filter_mailto_links(self):
        """Test filtering out mailto links."""
        url = "mailto:test@example.com"
        normalized = self.crawler._normalize_url(url)
        self.assertIsNone(normalized)
    
    def test_filter_javascript_links(self):
        """Test filtering out javascript links."""
        url = "javascript:void(0)"
        normalized = self.crawler._normalize_url(url)
        self.assertIsNone(normalized)
    
    def test_normalize_trailing_slash(self):
        """Test normalizing trailing slashes."""
        url = "https://www.zte.com.cn/en/about/"
        normalized = self.crawler._normalize_url(url)
        self.assertEqual(normalized, "https://www.zte.com.cn/en/about")


class TestDatabase(unittest.TestCase):
    """Test database operations."""
    
    def setUp(self):
        """Create temporary database for testing."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_path = self.temp_db.name
        self.temp_db.close()
        self.db = Database(self.db_path)
    
    def tearDown(self):
        """Clean up temporary database."""
        self.db.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_insert_page(self):
        """Test inserting a page."""
        url = "https://www.zte.com.cn/test"
        title = "Test Page"
        content = "This is test content"
        level = 1
        
        result = self.db.insert_page(url, title, content, level)
        self.assertTrue(result)
        self.assertTrue(self.db.page_exists(url))
    
    def test_duplicate_url_ignored(self):
        """Test that duplicate URLs are ignored."""
        url = "https://www.zte.com.cn/test"
        
        # First insert
        result1 = self.db.insert_page(url, "Title 1", "Content 1", 1)
        self.assertTrue(result1)
        
        # Second insert with same URL (should be ignored)
        result2 = self.db.insert_page(url, "Title 2", "Content 2", 1)
        self.assertTrue(result2)
        
        # Verify only one record exists
        self.assertEqual(self.db.get_page_count(), 1)
    
    def test_get_pages_by_level(self):
        """Test retrieving pages by level."""
        self.db.insert_page("https://www.zte.com.cn/1", "Title 1", "Content 1", 1)
        self.db.insert_page("https://www.zte.com.cn/2a", "Title 2a", "Content 2a", 2)
        self.db.insert_page("https://www.zte.com.cn/2b", "Title 2b", "Content 2b", 2)
        self.db.insert_page("https://www.zte.com.cn/3", "Title 3", "Content 3", 3)
        
        level_1 = self.db.get_pages_by_level(1)
        level_2 = self.db.get_pages_by_level(2)
        level_3 = self.db.get_pages_by_level(3)
        
        self.assertEqual(len(level_1), 1)
        self.assertEqual(len(level_2), 2)
        self.assertEqual(len(level_3), 1)
    
    def test_get_level_counts(self):
        """Test getting level counts."""
        self.db.insert_page("https://www.zte.com.cn/1", "Title 1", "Content 1", 1)
        self.db.insert_page("https://www.zte.com.cn/2a", "Title 2a", "Content 2a", 2)
        self.db.insert_page("https://www.zte.com.cn/2b", "Title 2b", "Content 2b", 2)
        
        counts = self.db.get_level_counts()
        
        self.assertEqual(counts.get(1), 1)
        self.assertEqual(counts.get(2), 2)
        self.assertEqual(counts.get(3), None)


class TestContentExtraction(unittest.TestCase):
    """Test content extraction."""
    
    def setUp(self):
        self.crawler = ZTECrawler()
    
    def tearDown(self):
        self.crawler.close()
    
    def test_extract_text_from_html(self):
        """Test extracting text from HTML."""
        html = "<html><body><h1>Title</h1><p>This is content</p></body></html>"
        text = self.crawler._extract_text_content(html)
        
        self.assertIn("Title", text)
        self.assertIn("This is content", text)
    
    def test_remove_script_tags(self):
        """Test that script tags are removed."""
        html = "<html><body><script>var x = 1;</script><p>Content</p></body></html>"
        text = self.crawler._extract_text_content(html)
        
        self.assertNotIn("var x = 1", text)
        self.assertIn("Content", text)
    
    def test_extract_title(self):
        """Test extracting title."""
        html = "<html><head><title>Page Title</title></head><body></body></html>"
        title = self.crawler._get_page_title(html)
        
        self.assertEqual(title, "Page Title")
    
    def test_extract_links_from_html(self):
        """Test extracting links from HTML."""
        html = """
        <html><body>
            <a href="/page1">Page 1</a>
            <a href="https://www.zte.com.cn/page2">Page 2</a>
            <a href="https://example.com">External</a>
            <a href="mailto:test@test.com">Email</a>
        </body></html>
        """
        links = self.crawler._extract_links(html, "https://www.zte.com.cn")
        
        # Should include internal links
        self.assertTrue(any("/page1" in link for link in links))
        # Should not include external or mailto links
        self.assertFalse(any("example.com" in link for link in links))


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    def test_crawler_initialization(self):
        """Test crawler initialization."""
        crawler = ZTECrawler(
            base_url="https://www.zte.com.cn",
            max_retries=3,
            timeout=10
        )
        
        self.assertEqual(crawler.base_url, "https://www.zte.com.cn")
        self.assertEqual(crawler.max_retries, 3)
        self.assertEqual(crawler.timeout, 10)
        
        crawler.close()
    
    def test_custom_database_path(self):
        """Test using custom database path."""
        temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        db_path = temp_db.name
        temp_db.close()
        
        try:
            crawler = ZTECrawler(db_path=db_path)
            self.assertTrue(os.path.exists(db_path))
            crawler.close()
        finally:
            if os.path.exists(db_path):
                os.remove(db_path)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], exit=False, verbosity=2)


if __name__ == '__main__':
    run_tests()
