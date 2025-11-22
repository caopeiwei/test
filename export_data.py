#!/usr/bin/env python3
"""
Utility script to export crawled data from the database to various formats.
Supports CSV and JSON export.
"""

import argparse
import json
import csv
import sys
from database import Database


def export_to_csv(db_path: str, output_file: str):
    """Export database to CSV format."""
    try:
        db = Database(db_path)
        pages = db.get_all_pages()
        
        if not pages:
            print("No pages to export")
            return
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['URL', 'Title', 'Level', 'Timestamp'])
            for url, title, level, timestamp in pages:
                writer.writerow([url, title, level, timestamp])
        
        print(f"✓ Exported {len(pages)} pages to {output_file}")
        db.close()
    
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        sys.exit(1)


def export_to_json(db_path: str, output_file: str):
    """Export database to JSON format."""
    try:
        db = Database(db_path)
        pages = db.get_all_pages()
        
        if not pages:
            print("No pages to export")
            return
        
        data = {
            'total_pages': len(pages),
            'level_counts': db.get_level_counts(),
            'pages': [
                {
                    'url': url,
                    'title': title,
                    'level': level,
                    'timestamp': timestamp
                }
                for url, title, level, timestamp in pages
            ]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Exported {len(pages)} pages to {output_file}")
        db.close()
    
    except Exception as e:
        print(f"Error exporting to JSON: {e}")
        sys.exit(1)


def export_to_html(db_path: str, output_file: str):
    """Export database to HTML format."""
    try:
        db = Database(db_path)
        pages = db.get_all_pages()
        
        if not pages:
            print("No pages to export")
            return
        
        level_counts = db.get_level_counts()
        
        html_parts = []
        html_parts.append("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZTE Crawler Results</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
        }
        h1 { color: #333; }
        .stats { background-color: #f0f0f0; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .stat-item { display: inline-block; margin-right: 30px; }
        .stat-label { font-weight: bold; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th { background-color: #4CAF50; color: white; padding: 12px; text-align: left; }
        td { padding: 12px; border-bottom: 1px solid #ddd; }
        tr:hover { background-color: #f5f5f5; }
        .level-1 { background-color: #e8f5e9; }
        .level-2 { background-color: #f1f8e9; }
        .level-3 { background-color: #fffde7; }
        a { color: #4CAF50; text-decoration: none; }
        a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="container">
        <h1>ZTE Crawler Results</h1>
        
        <div class="stats">
            <div class="stat-item">
                <span class="stat-label">Total Pages:</span> """ + str(len(pages)) + """
            </div>
""")
        
        for level, count in sorted(level_counts.items()):
            html_parts.append(f"""            <div class="stat-item">
                <span class="stat-label">Level {level}:</span> {count}
            </div>
""")
        
        html_parts.append("""        </div>
        
        <table>
            <thead>
                <tr>
                    <th>URL</th>
                    <th>Title</th>
                    <th>Level</th>
                    <th>Timestamp</th>
                </tr>
            </thead>
            <tbody>
""")
        
        for url, title, level, timestamp in pages:
            html_parts.append(f"""                <tr class="level-{level}">
                    <td><a href="{url}" target="_blank">{url}</a></td>
                    <td>{title or '-'}</td>
                    <td>{level}</td>
                    <td>{timestamp}</td>
                </tr>
""")
        
        html_parts.append("""            </tbody>
        </table>
    </div>
</body>
</html>
""")
        
        html_content = ''.join(html_parts)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✓ Exported {len(pages)} pages to {output_file}")
        db.close()
    
    except Exception as e:
        print(f"Error exporting to HTML: {e}")
        sys.exit(1)


def main():
    """Main entry point for export utility."""
    parser = argparse.ArgumentParser(
        description='Export ZTE crawler database to various formats'
    )
    
    parser.add_argument(
        '--db',
        type=str,
        default='zte_crawler.db',
        help='Path to SQLite database file (default: zte_crawler.db)'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['csv', 'json', 'html'],
        default='csv',
        help='Export format (default: csv)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Output file path (default: zte_crawler.[format])'
    )
    
    args = parser.parse_args()
    
    # Determine output file if not specified
    if not args.output:
        args.output = f'zte_crawler.{args.format}'
    
    print(f"Exporting from {args.db} to {args.output} ({args.format})")
    
    if args.format == 'csv':
        export_to_csv(args.db, args.output)
    elif args.format == 'json':
        export_to_json(args.db, args.output)
    elif args.format == 'html':
        export_to_html(args.db, args.output)


if __name__ == '__main__':
    main()
