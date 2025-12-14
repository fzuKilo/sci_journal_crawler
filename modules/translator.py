import logging
from typing import List, Optional
from tencentcloud.common import credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.tmt.v20180321 import tmt_client, models
import time

logger = logging.getLogger(__name__)


class Translator:
    
    def __init__(self, config: dict):
        self.config = config
        self.secret_id = config.get('secret_id', '')
        self.secret_key = config.get('secret_key', '')
        self.region = config.get('region', 'ap-beijing')
        self.source_lang = config.get('source_lang', 'en')
        self.target_lang = config.get('target_lang', 'zh')
        self.project_id = config.get('project_id', 0)
        
        if self.secret_id and self.secret_key:
            try:
                cred = credential.Credential(self.secret_id, self.secret_key)
                self.client = tmt_client.TmtClient(cred, self.region)
                logger.info("Tencent Translate client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Tencent Translate client: {e}")
                self.client = None
        else:
            logger.warning("Tencent Translate credentials not configured")
            self.client = None
    
    def translate_text(self, text: str) -> str:
        if not self.client:
            logger.warning("Translation client not available, returning original text")
            return text
        
        if not text or not text.strip():
            return text
        
        if len(text) > 2000:
            return self._translate_long_text(text)
        
        try:
            req = models.TextTranslateRequest()
            req.SourceText = text
            req.Source = self.source_lang
            req.Target = self.target_lang
            req.ProjectId = self.project_id
            
            resp = self.client.TextTranslate(req)
            translated = resp.TargetText
            
            logger.debug(f"Translated text: {text[:50]}... -> {translated[:50]}...")
            time.sleep(0.1)
            
            return translated
            
        except TencentCloudSDKException as e:
            logger.error(f"Tencent Cloud SDK error: {e}")
            return text
        except Exception as e:
            logger.error(f"Translation error: {e}")
            return text
    
    def _translate_long_text(self, text: str) -> str:
        chunks = self._split_text(text, 2000)
        translated_chunks = []
        
        for i, chunk in enumerate(chunks):
            logger.debug(f"Translating chunk {i+1}/{len(chunks)}")
            translated = self.translate_text(chunk)
            translated_chunks.append(translated)
            time.sleep(0.2)
        
        return '\n\n'.join(translated_chunks)
    
    def _split_text(self, text: str, max_length: int) -> List[str]:
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        paragraphs = text.split('\n\n')
        current_chunk = []
        current_length = 0
        
        for para in paragraphs:
            para_length = len(para)
            
            if current_length + para_length > max_length:
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_length = 0
                
                if para_length > max_length:
                    sentences = para.split('. ')
                    for sentence in sentences:
                        if current_length + len(sentence) > max_length:
                            if current_chunk:
                                chunks.append('\n\n'.join(current_chunk))
                                current_chunk = []
                                current_length = 0
                        current_chunk.append(sentence)
                        current_length += len(sentence)
                else:
                    current_chunk.append(para)
                    current_length = para_length
            else:
                current_chunk.append(para)
                current_length += para_length
        
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
    
    def translate_article_info(self, article_info: dict) -> dict:
        translated = article_info.copy()
        
        if 'title' in article_info:
            logger.info(f"Translating title: {article_info['title'][:50]}")
            translated['title_cn'] = self.translate_text(article_info['title'])
        
        if 'abstract' in article_info and article_info['abstract']:
            logger.info("Translating abstract")
            translated['abstract_cn'] = self.translate_text(article_info['abstract'])
        
        return translated
    
    def translate_summary(self, summary: dict) -> dict:
        if not summary:
            return {}
        
        translated_summary = {}
        
        for key, value in summary.items():
            if value and isinstance(value, str):
                logger.info(f"Translating summary section: {key}")
                translated_summary[key] = value
            else:
                translated_summary[key] = value
        
        return translated_summary
