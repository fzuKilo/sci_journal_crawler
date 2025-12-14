import logging
from typing import Dict, List, Optional
from wechatpy import WeChatClient
from wechatpy.client.api import WeChatMedia, WeChatMaterial
import time

logger = logging.getLogger(__name__)


class WeChatPublisher:
    
    def __init__(self, config: dict):
        self.config = config
        self.app_id = config.get('app_id', '')
        self.app_secret = config.get('app_secret', '')
        
        if self.app_id and self.app_secret:
            try:
                self.client = WeChatClient(self.app_id, self.app_secret)
                logger.info("WeChat client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize WeChat client: {e}")
                self.client = None
        else:
            logger.warning("WeChat credentials not configured")
            self.client = None
    
    def create_draft(self, article_data: Dict, images: Optional[List[str]] = None) -> Optional[str]:
        if not self.client:
            logger.warning("WeChat client not available, cannot create draft")
            return None
        
        try:
            thumb_media_id = None
            if images and len(images) > 0:
                thumb_media_id = self._upload_image(images[0])
            
            if not thumb_media_id:
                logger.warning("No thumb image, using default or skipping")
            
            article_content = {
                'title': article_data.get('title', ''),
                'author': article_data.get('author', '智能建造文献速递'),
                'digest': article_data.get('digest', ''),
                'content': article_data.get('content', ''),
                'content_source_url': article_data.get('content_source_url', ''),
                'thumb_media_id': thumb_media_id or '',
                'need_open_comment': article_data.get('need_open_comment', 0),
                'only_fans_can_comment': article_data.get('only_fans_can_comment', 0)
            }
            
            logger.info(f"Creating WeChat draft: {article_content['title']}")
            
            material = WeChatMaterial(self.client)
            result = material.add_articles([article_content])
            
            media_id = result.get('media_id', '')
            
            if media_id:
                logger.info(f"Successfully created draft with media_id: {media_id}")
                return media_id
            else:
                logger.error("Failed to create draft: no media_id returned")
                return None
                
        except Exception as e:
            logger.error(f"Error creating WeChat draft: {e}")
            return None
    
    def _upload_image(self, image_path: str) -> Optional[str]:
        try:
            logger.info(f"Uploading image: {image_path}")
            
            media = WeChatMedia(self.client)
            
            with open(image_path, 'rb') as f:
                result = media.upload('image', f)
            
            media_id = result.get('media_id', '')
            
            if media_id:
                logger.info(f"Successfully uploaded image with media_id: {media_id}")
                return media_id
            else:
                logger.warning("Failed to upload image: no media_id returned")
                return None
                
        except Exception as e:
            logger.error(f"Error uploading image: {e}")
            return None
    
    def publish_draft(self, media_id: str) -> bool:
        if not self.client:
            logger.warning("WeChat client not available")
            return False
        
        try:
            logger.info(f"Publishing draft with media_id: {media_id}")
            
            logger.warning("Direct publishing requires additional API permissions")
            logger.info("Please publish the draft manually from WeChat Official Account backend")
            
            return True
            
        except Exception as e:
            logger.error(f"Error publishing draft: {e}")
            return False
    
    def get_draft_list(self, offset: int = 0, count: int = 20) -> List[Dict]:
        if not self.client:
            logger.warning("WeChat client not available")
            return []
        
        try:
            material = WeChatMaterial(self.client)
            result = material.batchget('news', offset=offset, count=count)
            
            items = result.get('item', [])
            logger.info(f"Retrieved {len(items)} drafts from WeChat")
            
            return items
            
        except Exception as e:
            logger.error(f"Error getting draft list: {e}")
            return []
    
    def test_connection(self) -> bool:
        if not self.client:
            logger.warning("WeChat client not configured")
            return False
        
        try:
            access_token = self.client.access_token
            if access_token:
                logger.info("WeChat API connection test successful")
                return True
            else:
                logger.error("Failed to get access token")
                return False
                
        except Exception as e:
            logger.error(f"WeChat connection test failed: {e}")
            return False
