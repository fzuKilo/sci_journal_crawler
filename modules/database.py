import logging
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ArticleDatabase:
    
    def __init__(self, config: dict):
        self.config = config
        self.db_type = config.get('type', 'sqlite')
        self.db_path = Path(config.get('path', './data/articles.db'))
        
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._init_database()
    
    def _init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doi TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                title_cn TEXT,
                journal TEXT,
                authors TEXT,
                affiliations TEXT,
                publish_date TEXT,
                abstract TEXT,
                abstract_cn TEXT,
                summary TEXT,
                keywords TEXT,
                url TEXT,
                pdf_path TEXT,
                images TEXT,
                importance_score REAL DEFAULT 0.0,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                published_to_wechat BOOLEAN DEFAULT 0,
                published_at TIMESTAMP,
                status TEXT DEFAULT 'pending'
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_doi ON articles(doi)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_publish_date ON articles(publish_date)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_status ON articles(status)
        ''')
        
        conn.commit()
        conn.close()
        
        logger.info(f"Database initialized at {self.db_path}")
    
    def article_exists(self, doi: str) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM articles WHERE doi = ?', (doi,))
        count = cursor.fetchone()[0]
        
        conn.close()
        return count > 0
    
    def insert_article(self, article_data: Dict) -> bool:
        if self.article_exists(article_data['doi']):
            logger.info(f"Article already exists: {article_data['doi']}")
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO articles (
                    doi, title, title_cn, journal, authors, affiliations,
                    publish_date, abstract, abstract_cn, summary, keywords,
                    url, pdf_path, images, importance_score, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                article_data.get('doi', ''),
                article_data.get('title', ''),
                article_data.get('title_cn', ''),
                article_data.get('journal', ''),
                ', '.join(article_data.get('authors', [])),
                ', '.join(article_data.get('affiliations', [])),
                article_data.get('publish_date', ''),
                article_data.get('abstract', ''),
                article_data.get('abstract_cn', ''),
                str(article_data.get('summary', {})),
                article_data.get('keywords', ''),
                article_data.get('url', ''),
                article_data.get('pdf_path', ''),
                ', '.join(article_data.get('images', [])),
                article_data.get('importance_score', 0.0),
                article_data.get('status', 'pending')
            ))
            
            conn.commit()
            logger.info(f"Article inserted: {article_data['doi']}")
            return True
            
        except sqlite3.IntegrityError as e:
            logger.warning(f"Article already exists: {e}")
            return False
        except Exception as e:
            logger.error(f"Error inserting article: {e}")
            return False
        finally:
            conn.close()
    
    def update_article_status(self, doi: str, status: str, published: bool = False) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            if published:
                cursor.execute('''
                    UPDATE articles 
                    SET status = ?, published_to_wechat = 1, published_at = CURRENT_TIMESTAMP
                    WHERE doi = ?
                ''', (status, doi))
            else:
                cursor.execute('''
                    UPDATE articles SET status = ? WHERE doi = ?
                ''', (status, doi))
            
            conn.commit()
            logger.info(f"Updated article status: {doi} -> {status}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating article status: {e}")
            return False
        finally:
            conn.close()
    
    def get_top_unpublished_article(self) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM articles 
            WHERE published_to_wechat = 0 AND status = 'ready'
            ORDER BY importance_score DESC
            LIMIT 1
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_unpublished_articles(self, limit: int = 10) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM articles 
            WHERE published_to_wechat = 0 AND status = 'ready'
            ORDER BY importance_score DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM articles')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM articles WHERE published_to_wechat = 1')
        published = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM articles WHERE status = "ready"')
        ready = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM articles WHERE status = "pending"')
        pending = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total': total,
            'published': published,
            'ready': ready,
            'pending': pending
        }
