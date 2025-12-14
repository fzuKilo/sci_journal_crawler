import requests
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class CrossrefCrawler:
    
    def __init__(self, config: dict):
        self.config = config
        self.base_url = config.get('base_url', 'https://api.crossref.org')
        self.email = config.get('email', '')
        self.request_delay = config.get('request_delay', 1)
        
        self.headers = {
            'User-Agent': f'SciJournalCrawler/1.0 (mailto:{self.email})'
        }
    
    def search_journal_articles(
        self, 
        issn: str, 
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        rows: int = 20
    ) -> List[Dict]:
        url = f"{self.base_url}/journals/{issn}/works"
        
        params = {
            'rows': rows,
            'sort': 'published',
            'order': 'desc'
        }
        
        if from_date:
            params['filter'] = f'from-pub-date:{from_date}'
        
        try:
            logger.info(f"Fetching articles from journal {issn}")
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            items = data.get('message', {}).get('items', [])
            
            logger.info(f"Found {len(items)} articles from {issn}")
            time.sleep(self.request_delay)
            
            return items
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching articles from {issn}: {e}")
            return []
    
    def filter_by_keywords(self, article: Dict, keywords: List[str], match_mode: str = 'any') -> bool:
        title = article.get('title', [''])[0].lower()
        abstract = article.get('abstract', '').lower()
        
        keywords_lower = [kw.lower() for kw in keywords]
        
        text_to_search = f"{title} {abstract}"
        
        if match_mode == 'any':
            return any(kw in text_to_search for kw in keywords_lower)
        else:
            return all(kw in text_to_search for kw in keywords_lower)
    
    def filter_by_date(self, article: Dict, years: int) -> bool:
        published_date = article.get('published-print') or article.get('published-online')
        
        if not published_date:
            return False
        
        date_parts = published_date.get('date-parts', [[]])[0]
        if not date_parts:
            return False
        
        try:
            pub_year = date_parts[0]
            pub_month = date_parts[1] if len(date_parts) > 1 else 1
            pub_day = date_parts[2] if len(date_parts) > 2 else 1
            
            pub_datetime = datetime(pub_year, pub_month, pub_day)
            cutoff_date = datetime.now() - timedelta(days=years * 365)
            
            return pub_datetime >= cutoff_date
            
        except (ValueError, IndexError) as e:
            logger.warning(f"Error parsing date: {e}")
            return False
    
    def extract_article_info(self, article: Dict) -> Dict:
        title = article.get('title', [''])[0]
        doi = article.get('DOI', '')
        
        authors = []
        for author in article.get('author', []):
            given = author.get('given', '')
            family = author.get('family', '')
            if given and family:
                authors.append(f"{given} {family}")
            elif family:
                authors.append(family)
        
        published_date = article.get('published-print') or article.get('published-online')
        date_str = ''
        if published_date:
            date_parts = published_date.get('date-parts', [[]])[0]
            if len(date_parts) >= 2:
                date_str = f"{date_parts[0]}-{date_parts[1]:02d}"
            elif len(date_parts) == 1:
                date_str = str(date_parts[0])
        
        container_title = article.get('container-title', [''])[0]
        
        abstract = article.get('abstract', '')
        
        affiliations = []
        for author in article.get('author', []):
            for affiliation in author.get('affiliation', []):
                aff_name = affiliation.get('name', '')
                if aff_name and aff_name not in affiliations:
                    affiliations.append(aff_name)
        
        url = f"https://doi.org/{doi}" if doi else ''
        
        return {
            'title': title,
            'doi': doi,
            'authors': authors,
            'affiliations': affiliations,
            'journal': container_title,
            'publish_date': date_str,
            'abstract': abstract,
            'url': url,
            'raw_data': article
        }
    
    def crawl_journals(
        self, 
        journals: List[Dict], 
        filters: Dict
    ) -> List[Dict]:
        
        all_articles = []
        
        time_range_years = filters.get('time_range_years', 1)
        keywords = filters.get('keywords', [])
        keyword_match_mode = filters.get('keyword_match_mode', 'any')
        
        from_date = (datetime.now() - timedelta(days=time_range_years * 365)).strftime('%Y-%m-%d')
        
        for journal in journals:
            if not journal.get('enabled', True):
                logger.info(f"Skipping disabled journal: {journal.get('name')}")
                continue
            
            issn = journal.get('issn')
            journal_name = journal.get('name')
            
            logger.info(f"Crawling journal: {journal_name} (ISSN: {issn})")
            
            articles = self.search_journal_articles(
                issn=issn,
                from_date=from_date,
                rows=50
            )
            
            for article in articles:
                if not self.filter_by_date(article, time_range_years):
                    continue
                
                if keywords and not self.filter_by_keywords(article, keywords, keyword_match_mode):
                    continue
                
                article_info = self.extract_article_info(article)
                article_info['journal_config'] = journal
                
                all_articles.append(article_info)
                logger.info(f"Found matching article: {article_info['title'][:100]}")
        
        logger.info(f"Total articles found: {len(all_articles)}")
        return all_articles
