import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs
from typing import Set, List, Optional
import time
from database import Database


class ZTECrawler:
    """Web crawler for www.zte.com.cn website."""
    
    def __init__(self, base_url: str = "https://www.zte.com.cn", max_retries: int = 3, 
                 timeout: int = 10, db_path: str = "zte_crawler.db"):
        """
        Initialize the crawler.
        
        Args:
            base_url: The base URL to start crawling from
            max_retries: Maximum number of retries for failed requests
            timeout: Request timeout in seconds
            db_path: Path to the SQLite database file
        """
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.max_retries = max_retries
        self.timeout = timeout
        self.db = Database(db_path)
        
        self.visited_urls: Set[str] = set()
        self.url_queue: List[tuple] = []  # (url, level)
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _normalize_url(self, url: str) -> Optional[str]:
        """
        Normalize URL and filter for internal links only.
        
        Args:
            url: The URL to normalize
        
        Returns:
            Normalized URL if it's internal and valid, None otherwise
        """
        if not url:
            return None
        
        # Remove fragments
        url = url.split('#')[0]
        
        # Skip mailto, javascript, tel links
        if url.startswith(('mailto:', 'javascript:', 'tel:', 'ftp://')):
            return None
        
        # Convert relative URLs to absolute
        if url.startswith('/'):
            url = urljoin(self.base_url, url)
        elif not url.startswith('http'):
            url = urljoin(self.base_url, url)
        
        # Check if URL is from the same domain
        parsed_url = urlparse(url)
        if parsed_url.netloc != self.base_domain:
            return None
        
        # Normalize trailing slashes
        url = url.rstrip('/')
        
        return url
    
    def _extract_text_content(self, html: str) -> str:
        """
        Extract text content from HTML.
        
        Args:
            html: The HTML content
        
        Returns:
            Extracted text content
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # Remove script and style elements
            for element in soup(['script', 'style', 'head', 'meta', 'noscript']):
                element.decompose()
            
            # Get text content
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text[:50000]  # Limit to 50000 characters
        except Exception as e:
            print(f"Error extracting text: {e}")
            return ""
    
    def _get_page_title(self, html: str) -> Optional[str]:
        """
        Extract page title from HTML.
        
        Args:
            html: The HTML content
        
        Returns:
            Page title if found, None otherwise
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            title_tag = soup.find('title')
            if title_tag:
                return title_tag.get_text().strip()
        except Exception as e:
            print(f"Error extracting title: {e}")
        return None
    
    def _extract_links(self, html: str, base_url: str) -> Set[str]:
        """
        Extract all links from HTML.
        
        Args:
            html: The HTML content
            base_url: The base URL for resolving relative links
        
        Returns:
            Set of normalized URLs
        """
        links = set()
        try:
            soup = BeautifulSoup(html, 'lxml')
            for link in soup.find_all('a', href=True):
                href = link.get('href', '').strip()
                normalized = self._normalize_url(href)
                if normalized:
                    links.add(normalized)
        except Exception as e:
            print(f"Error extracting links: {e}")
        return links
    
    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a page with retry logic.
        
        Args:
            url: The URL to fetch
        
        Returns:
            HTML content if successful, None otherwise
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                # Check if response is HTML
                if 'text/html' in response.headers.get('Content-Type', ''):
                    return response.text
                else:
                    print(f"Skipping non-HTML content: {url}")
                    return None
            
            except requests.Timeout:
                print(f"Timeout fetching {url} (attempt {attempt + 1}/{self.max_retries})")
            except requests.ConnectionError:
                print(f"Connection error fetching {url} (attempt {attempt + 1}/{self.max_retries})")
            except requests.HTTPError as e:
                if e.response.status_code == 404:
                    print(f"Page not found: {url}")
                    return None
                print(f"HTTP error for {url}: {e.response.status_code}")
            except Exception as e:
                print(f"Error fetching {url}: {e}")
            
            if attempt < self.max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
        
        return None
    
    def _crawl_level(self, level: int):
        """
        Crawl all URLs at a specific level.
        
        Args:
            level: The level to crawl (1-3)
        """
        urls_to_process = [(url, level) for url, lv in self.url_queue if lv == level]
        
        print(f"\n=== Crawling Level {level} ===")
        print(f"URLs to process: {len(urls_to_process)}")
        
        next_level_urls = set()
        
        for idx, (url, curr_level) in enumerate(urls_to_process, 1):
            if url in self.visited_urls:
                continue
            
            self.visited_urls.add(url)
            print(f"[{idx}/{len(urls_to_process)}] Processing: {url}")
            
            html = self._fetch_page(url)
            if not html:
                continue
            
            # Extract content
            title = self._get_page_title(html)
            content = self._extract_text_content(html)
            
            # Store in database
            if content:
                self.db.insert_page(url, title, content, level)
                print(f"  ✓ Stored: {title[:50] if title else 'No title'}")
            
            # Extract links for next level (if not at max level)
            if level < 3:
                links = self._extract_links(html, url)
                for link in links:
                    if link not in self.visited_urls:
                        next_level_urls.add(link)
                        self.url_queue.append((link, level + 1))
            
            # Rate limiting
            time.sleep(1)
        
        # Remove processed URLs from queue
        self.url_queue = [(url, lv) for url, lv in self.url_queue if lv != level]
    
    def crawl(self):
        """
        Start crawling the website from the base URL.
        """
        print(f"Starting crawler for {self.base_url}")
        print(f"Max levels: 3\n")
        
        # Start with the base URL at level 1
        normalized_base = self._normalize_url(self.base_url)
        if normalized_base:
            self.url_queue.append((normalized_base, 1))
        
        # Crawl each level
        for level in range(1, 4):
            if not any(lv == level for _, lv in self.url_queue):
                print(f"No URLs to crawl at level {level}")
                break
            
            self._crawl_level(level)
        
        self.session.close()
        print("\n=== Crawling Complete ===")
        self._print_summary()
    
    def _print_summary(self):
        """Print crawling summary."""
        total_count = self.db.get_page_count()
        level_counts = self.db.get_level_counts()
        
        print(f"\nTotal pages crawled: {total_count}")
        for level, count in sorted(level_counts.items()):
            print(f"  Level {level}: {count} pages")
    
    def get_summary(self) -> dict:
        """Get crawling summary as dictionary."""
        return {
            'total_pages': self.db.get_page_count(),
            'level_counts': self.db.get_level_counts()
        }
    
    def close(self):
        """Close crawler resources."""
        self.db.close()
        self.session.close()
