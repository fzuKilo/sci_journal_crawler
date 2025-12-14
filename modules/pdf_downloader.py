import requests
import os
import logging
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class PDFDownloader:
    
    def __init__(self, config: dict):
        self.config = config
        self.save_path = Path(config.get('save_path', './data/pdfs'))
        self.timeout = config.get('timeout', 30)
        self.use_sci_hub = config.get('use_sci_hub', False)
        
        self.save_path.mkdir(parents=True, exist_ok=True)
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def download_from_doi(self, doi: str) -> Optional[str]:
        safe_filename = doi.replace('/', '_').replace('\\', '_') + '.pdf'
        filepath = self.save_path / safe_filename
        
        if filepath.exists():
            logger.info(f"PDF already exists: {filepath}")
            return str(filepath)
        
        pdf_url = f"https://doi.org/{doi}"
        
        try:
            logger.info(f"Attempting to download PDF from {pdf_url}")
            response = requests.get(
                pdf_url,
                headers=self.headers,
                timeout=self.timeout,
                allow_redirects=True
            )
            
            if response.status_code == 200 and response.headers.get('content-type', '').startswith('application/pdf'):
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                logger.info(f"Successfully downloaded PDF: {filepath}")
                return str(filepath)
            else:
                logger.warning(f"Failed to download PDF from DOI, status: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error downloading PDF: {e}")
        
        if self.use_sci_hub:
            return self._download_from_scihub(doi)
        
        return None
    
    def _download_from_scihub(self, doi: str) -> Optional[str]:
        logger.warning("Sci-Hub usage is not recommended due to legal concerns")
        return None
    
    def download_from_url(self, url: str, doi: str) -> Optional[str]:
        safe_filename = doi.replace('/', '_').replace('\\', '_') + '.pdf'
        filepath = self.save_path / safe_filename
        
        if filepath.exists():
            logger.info(f"PDF already exists: {filepath}")
            return str(filepath)
        
        try:
            logger.info(f"Downloading PDF from {url}")
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                logger.info(f"Successfully downloaded PDF: {filepath}")
                return str(filepath)
            else:
                logger.warning(f"Failed to download PDF, status: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error downloading PDF: {e}")
        
        return None
