#!/usr/bin/env python3
"""
ZTE Crawler - Web crawler for www.zte.com.cn
Crawls 1-3 levels of links and stores extracted content in SQLite database.
"""

import argparse
import sys
from crawler import ZTECrawler


def main():
    """Main entry point for the crawler."""
    parser = argparse.ArgumentParser(
        description='ZTE Web Crawler - Crawls www.zte.com.cn and stores content in database'
    )
    
    parser.add_argument(
        '--url',
        type=str,
        default='https://www.zte.com.cn',
        help='Base URL to start crawling from (default: https://www.zte.com.cn)'
    )
    
    parser.add_argument(
        '--db',
        type=str,
        default='zte_crawler.db',
        help='Path to SQLite database file (default: zte_crawler.db)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=10,
        help='Request timeout in seconds (default: 10)'
    )
    
    parser.add_argument(
        '--retries',
        type=int,
        default=3,
        help='Maximum number of retries for failed requests (default: 3)'
    )
    
    parser.add_argument(
        '--query',
        action='store_true',
        help='Query database instead of crawling'
    )
    
    args = parser.parse_args()
    
    crawler = ZTECrawler(
        base_url=args.url,
        max_retries=args.retries,
        timeout=args.timeout,
        db_path=args.db
    )
    
    try:
        if args.query:
            # Query mode - show database statistics
            print(f"Database: {args.db}\n")
            pages = crawler.db.get_all_pages()
            if not pages:
                print("No pages in database.")
            else:
                print(f"Total pages: {len(pages)}\n")
                for url, title, level, timestamp in pages:
                    print(f"Level {level} - {timestamp}")
                    print(f"  URL: {url}")
                    print(f"  Title: {title}\n")
        else:
            # Crawling mode
            crawler.crawl()
    
    except KeyboardInterrupt:
        print("\n\nCrawling interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        crawler.close()


if __name__ == '__main__':
    main()
