"""
Utility functions and helpers for the news agent.
"""

import json
from typing import Dict, List
from datetime import datetime


def format_article_for_email(article: Dict) -> str:
    """Format an article for HTML email display"""
    html = f"""
    <div style="margin-bottom: 20px; padding: 15px; border-left: 4px solid #007bff; background-color: #f8f9fa;">
        <h3 style="margin-top: 0; color: #333;">{article.get('title_en', 'Untitled')}</h3>
        <p style="color: #666; font-size: 12px;">
            <strong>Source:</strong> {article.get('source', {}).get('name', 'Unknown')} | 
            <strong>Published:</strong> {article.get('publishedAt', 'Unknown')}
        </p>
        <p style="color: #555; line-height: 1.6;">{article.get('summary_en', '')}</p>
        <a href="{article.get('url', '#')}" style="color: #007bff; text-decoration: none;">Read Full Article →</a>
    </div>
    """
    return html


def format_article_for_markdown(article: Dict) -> str:
    """Format an article for Markdown export"""
    md = f"""## {article.get('title_en', 'Untitled')}

**Source:** {article.get('source', {}).get('name', 'Unknown')}  
**Published:** {article.get('publishedAt', 'Unknown')}  

### Summary (English)
{article.get('summary_en', '')}

### URL
[Read full article]({article.get('url', '#')})

### Translations
"""
    
    for lang_code, data in article.get('translations', {}).items():
        if lang_code != 'en':
            md += f"\n#### {lang_code.upper()}\n{data.get('summary', '')}\n"
    
    return md


def export_articles_to_json(articles: List[Dict], filename: str = None) -> str:
    """Export articles to JSON file"""
    if filename is None:
        filename = f"news_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump({
            "exported_at": datetime.now().isoformat(),
            "count": len(articles),
            "articles": articles
        }, f, indent=2, ensure_ascii=False)
    
    return filename


def export_articles_to_markdown(articles: List[Dict], filename: str = None) -> str:
    """Export articles to Markdown file"""
    if filename is None:
        filename = f"news_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    
    content = f"# News Export - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    content += f"**Total Articles:** {len(articles)}\n\n"
    content += "---\n\n"
    
    for i, article in enumerate(articles, 1):
        content += f"## Article {i}\n\n"
        content += format_article_for_markdown(article)
        content += "\n\n---\n\n"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filename


def export_articles_to_plain_text(articles: List[Dict], filename: str = None) -> str:
    """Export articles to plain text file"""
    if filename is None:
        filename = f"news_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    content = f"NEWS DIGEST - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    content += "=" * 60 + "\n\n"
    content += f"Total Articles: {len(articles)}\n\n"
    content += "-" * 60 + "\n\n"
    
    for i, article in enumerate(articles, 1):
        content += f"ARTICLE {i}\n"
        content += f"Title: {article.get('title_en', 'Untitled')}\n"
        content += f"Source: {article.get('source', {}).get('name', 'Unknown')}\n"
        content += f"Published: {article.get('publishedAt', 'Unknown')}\n"
        content += f"URL: {article.get('url', 'N/A')}\n\n"
        content += f"Summary:\n{article.get('summary_en', '')}\n\n"
        
        translations = article.get('translations', {})
        if len(translations) > 1:
            content += "Translations:\n"
            from config import SUPPORTED_LANGUAGES
            for lang_code, data in translations.items():
                if lang_code != 'en':
                    lang_name = SUPPORTED_LANGUAGES.get(lang_code, lang_code)
                    content += f"  [{lang_name}] {data.get('summary', '')}\n"
            content += "\n"
        
        content += "-" * 60 + "\n\n"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filename


def export_articles_to_csv(articles: List[Dict], filename: str = None) -> str:
    """Export articles to CSV file"""
    import csv
    if filename is None:
        filename = f"news_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    fieldnames = ['title', 'source', 'summary', 'url', 'published_at']
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for article in articles:
            writer.writerow({
                'title': article.get('title_en', ''),
                'source': article.get('source', {}).get('name', ''),
                'summary': article.get('summary_en', ''),
                'url': article.get('url', ''),
                'published_at': article.get('publishedAt', '')
            })
    
    return filename


def get_article_stats(articles: List[Dict]) -> Dict:
    """Get statistics about processed articles"""
    stats = {
        "total_articles": len(articles),
        "sources": {},
        "languages_supported": len(set(
            lang for article in articles 
            for lang in article.get('translations', {}).keys()
        )),
        "average_summary_length": 0
    }
    
    total_summary_length = 0
    
    for article in articles:
        source = article.get('source', {}).get('name', 'Unknown')
        stats['sources'][source] = stats['sources'].get(source, 0) + 1
        
        summary_length = len(article.get('summary_en', ''))
        total_summary_length += summary_length
    
    if articles:
        stats['average_summary_length'] = total_summary_length // len(articles)
    
    return stats


def filter_articles_by_source(articles: List[Dict], source_name: str) -> List[Dict]:
    """Filter articles by source"""
    return [a for a in articles if a.get('source', {}).get('name', '').lower() == source_name.lower()]


def filter_articles_by_date_range(articles: List[Dict], start_date: str = None, end_date: str = None) -> List[Dict]:
    """Filter articles by publication date range (YYYY-MM-DD format)"""
    filtered = articles
    
    if start_date:
        filtered = [a for a in filtered if a.get('publishedAt', '') >= start_date]
    
    if end_date:
        filtered = [a for a in filtered if a.get('publishedAt', '') <= end_date]
    
    return filtered


def search_articles(articles: List[Dict], keyword: str, search_in: str = 'all') -> List[Dict]:
    """Search articles by keyword"""
    keyword = keyword.lower()
    results = []
    
    for article in articles:
        title = article.get('title_en', '').lower()
        summary = article.get('summary_en', '').lower()
        
        if search_in == 'title' and keyword in title:
            results.append(article)
        elif search_in == 'summary' and keyword in summary:
            results.append(article)
        elif search_in == 'all' and (keyword in title or keyword in summary):
            results.append(article)
    
    return results


def validate_config() -> Dict[str, bool]:
    """Validate configuration is properly set"""
    from config import NEWSAPI_KEY, OPENAI_API_KEY, DELIVERY_METHODS
    
    validation = {
        "newsapi_key_set": bool(NEWSAPI_KEY and NEWSAPI_KEY != "your_newsapi_key_here"),
        "openai_key_set": bool(OPENAI_API_KEY and OPENAI_API_KEY != "your_openai_api_key_here"),
        "any_delivery_method_enabled": any(DELIVERY_METHODS.values())
    }
    
    return validation


def print_validation_report() -> None:
    """Print configuration validation report"""
    validation = validate_config()
    
    print("\n" + "="*50)
    print("Configuration Validation Report")
    print("="*50)
    
    print(f"✓ NewsAPI Key Set: {'✅ YES' if validation['newsapi_key_set'] else '❌ NO'}")
    print(f"✓ OpenAI Key Set: {'✅ YES' if validation['openai_key_set'] else '❌ NO'}")
    print(f"✓ Delivery Method Enabled: {'✅ YES' if validation['any_delivery_method_enabled'] else '❌ NO'}")
    
    all_valid = all(validation.values())
    print("\n" + "="*50)
    print(f"Status: {'✅ READY' if all_valid else '❌ INCOMPLETE'}")
    print("="*50 + "\n")
    
    if not all_valid:
        print("To fix issues:")
        if not validation['newsapi_key_set']:
            print("  1. Get NewsAPI key from https://newsapi.org")
            print("  2. Set NEWSAPI_KEY in .env file")
        if not validation['openai_key_set']:
            print("  1. Get OpenAI API key from https://platform.openai.com")
            print("  2. Set OPENAI_API_KEY in .env file")
        if not validation['any_delivery_method_enabled']:
            print("  1. Enable at least one delivery method in config.py")
