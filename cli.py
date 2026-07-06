"""
Advanced CLI management tool for the multi-language news agent.
Provides options for database inspection, export, filtering, and more.
"""

import sys
import argparse
import sqlite3
import json
from datetime import datetime
from typing import Optional

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from utils import (
    export_articles_to_json,
    export_articles_to_markdown,
    get_article_stats,
    filter_articles_by_source,
    filter_articles_by_date_range,
    search_articles,
    validate_config,
    print_validation_report
)


def query_database(limit: int = 10, search: Optional[str] = None) -> None:
    """Query articles from database"""
    try:
        conn = sqlite3.connect("news_agent.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if search:
            query = """
                SELECT id, title, source, summary_en, published_at, processed_at 
                FROM news_articles 
                WHERE title LIKE ? OR summary_en LIKE ?
                ORDER BY processed_at DESC 
                LIMIT ?
            """
            cursor.execute(query, (f"%{search}%", f"%{search}%", limit))
        else:
            query = """
                SELECT id, title, source, summary_en, published_at, processed_at 
                FROM news_articles 
                ORDER BY processed_at DESC 
                LIMIT ?
            """
            cursor.execute(query, (limit,))
        
        rows = cursor.fetchall()
        
        if not rows:
            print("No articles found in database.")
            return
        
        print(f"\n📰 Database Articles ({len(rows)} total shown):\n")
        print("="*100)
        
        for i, row in enumerate(rows, 1):
            print(f"\n[{i}] {row['title']}")
            print(f"    Source: {row['source']}")
            print(f"    Published: {row['published_at']}")
            print(f"    Processed: {row['processed_at']}")
            print(f"    Summary: {row['summary_en'][:150]}...")
        
        print("\n" + "="*100)
        
        conn.close()
        
    except sqlite3.OperationalError as e:
        print(f"❌ Database error: {e}")
        print("   Database may not exist yet. Run agent at least once to create it.")


def delete_articles(days: Optional[int] = None, source: Optional[str] = None) -> None:
    """Delete articles from database"""
    try:
        conn = sqlite3.connect("news_agent.db")
        cursor = conn.cursor()
        
        if days:
            cursor.execute(f"""
                DELETE FROM news_articles 
                WHERE processed_at < datetime('now', '-{days} days')
            """)
            deleted = cursor.rowcount
            print(f"✅ Deleted {deleted} articles older than {days} days")
        
        if source:
            cursor.execute("DELETE FROM news_articles WHERE source LIKE ?", (f"%{source}%",))
            deleted = cursor.rowcount
            print(f"✅ Deleted {deleted} articles from {source}")
        
        conn.commit()
        conn.close()
        
    except sqlite3.OperationalError as e:
        print(f"❌ Database error: {e}")


def database_stats() -> None:
    """Show database statistics"""
    try:
        conn = sqlite3.connect("news_agent.db")
        cursor = conn.cursor()
        
        # Total articles
        cursor.execute("SELECT COUNT(*) as count FROM news_articles")
        total = cursor.fetchone()[0]
        
        # By source
        cursor.execute("""
            SELECT source, COUNT(*) as count 
            FROM news_articles 
            GROUP BY source 
            ORDER BY count DESC
        """)
        by_source = cursor.fetchall()
        
        # Date range
        cursor.execute("""
            SELECT 
                MIN(processed_at) as oldest,
                MAX(processed_at) as newest
            FROM news_articles
        """)
        dates = cursor.fetchone()
        
        print(f"\n📊 Database Statistics:\n")
        print(f"Total Articles: {total}")
        print(f"Date Range: {dates[0]} to {dates[1]}")
        print(f"\nArticles by Source:")
        for source, count in by_source:
            print(f"  • {source}: {count}")
        
        conn.close()
        
    except sqlite3.OperationalError as e:
        print(f"❌ Database not initialized yet. Run the agent first.")


def export_database(format: str = 'json', limit: int = 100) -> None:
    """Export articles from database"""
    try:
        conn = sqlite3.connect("news_agent.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, title, source, summary_en, url, published_at, processed_at, translations
            FROM news_articles 
            ORDER BY processed_at DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            print("No articles to export.")
            return
        
        # Convert to dict format
        articles = []
        for row in rows:
            article = {
                'id': row['id'],
                'title_en': row['title'],
                'source': row['source'],
                'summary_en': row['summary_en'],
                'url': row['url'],
                'publishedAt': row['published_at'],
                'processedAt': row['processed_at'],
                'translations': json.loads(row['translations']) if row['translations'] else {}
            }
            articles.append(article)
        
        if format == 'json':
            filename = export_articles_to_json(articles)
            print(f"✅ Exported {len(articles)} articles to {filename}")
        elif format == 'markdown':
            filename = export_articles_to_markdown(articles)
            print(f"✅ Exported {len(articles)} articles to {filename}")
        else:
            print(f"❌ Unknown format: {format}")
        
    except Exception as e:
        print(f"❌ Export error: {e}")


def check_config_status() -> None:
    """Check configuration status"""
    print("\n🔐 Configuration Status:\n")
    print_validation_report()


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Advanced CLI for multi-language news agent management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Query recent articles
  python cli.py --query --limit 20
  
  # Search for articles about Python
  python cli.py --query --search "Python"
  
  # Show database stats
  python cli.py --stats
  
  # Export articles to JSON
  python cli.py --export --format json
  
  # Delete old articles
  python cli.py --delete-old --days 30
        """
    )
    
    parser.add_argument('--query', action='store_true', help='Query articles from database')
    parser.add_argument('--limit', type=int, default=10, help='Number of articles to show (default: 10)')
    parser.add_argument('--search', type=str, help='Search keyword in articles')
    parser.add_argument('--stats', action='store_true', help='Show database statistics')
    parser.add_argument('--export', action='store_true', help='Export articles from database')
    parser.add_argument('--format', choices=['json', 'markdown'], default='json', help='Export format (default: json)')
    parser.add_argument('--export-limit', type=int, default=100, help='Number of articles to export (default: 100)')
    parser.add_argument('--delete-old', action='store_true', help='Delete articles older than specified days')
    parser.add_argument('--days', type=int, default=30, help='Number of days (default: 30)')
    parser.add_argument('--delete-source', type=str, help='Delete articles from specific source')
    parser.add_argument('--check-config', action='store_true', help='Check configuration status')
    
    args = parser.parse_args()
    
    # Check config
    if args.check_config:
        check_config_status()
        return
    
    # Database operations
    if args.query:
        query_database(limit=args.limit, search=args.search)
    
    elif args.stats:
        database_stats()
    
    elif args.export:
        export_database(format=args.format, limit=args.export_limit)
    
    elif args.delete_old or args.delete_source:
        delete_articles(
            days=args.days if args.delete_old else None,
            source=args.delete_source if args.delete_source else None
        )
    
    else:
        parser.print_help()


if __name__ == "__main__":
    import json
    main()
