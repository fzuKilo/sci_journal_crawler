import fitz
import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from PIL import Image
import io

logger = logging.getLogger(__name__)


class ContentExtractor:
    
    def __init__(self, config: dict):
        self.config = config
        self.image_config = config.get('image_extraction', {})
        self.save_path = Path(self.image_config.get('save_path', './data/images'))
        self.min_width = self.image_config.get('min_width', 200)
        self.min_height = self.image_config.get('min_height', 200)
        self.max_images = self.image_config.get('max_images', 5)
        self.formats = self.image_config.get('formats', ['png', 'jpg', 'jpeg'])
        
        self.save_path.mkdir(parents=True, exist_ok=True)
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        try:
            doc = fitz.open(pdf_path)
            full_text = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                full_text.append(text)
            
            doc.close()
            
            result = '\n\n'.join(full_text)
            logger.info(f"Extracted {len(result)} characters from PDF")
            return result
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_images_from_pdf(self, pdf_path: str, doi: str) -> List[str]:
        if not self.image_config.get('enabled', True):
            logger.info("Image extraction is disabled")
            return []
        
        image_paths = []
        
        try:
            doc = fitz.open(pdf_path)
            safe_doi = doi.replace('/', '_').replace('\\', '_')
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                image_list = page.get_images(full=True)
                
                for img_index, img_info in enumerate(image_list):
                    if len(image_paths) >= self.max_images:
                        break
                    
                    xref = img_info[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    if image_ext not in self.formats:
                        continue
                    
                    try:
                        image = Image.open(io.BytesIO(image_bytes))
                        width, height = image.size
                        
                        if width < self.min_width or height < self.min_height:
                            logger.debug(f"Skipping small image: {width}x{height}")
                            continue
                        
                        image_filename = f"{safe_doi}_page{page_num+1}_img{img_index+1}.{image_ext}"
                        image_path = self.save_path / image_filename
                        
                        image.save(image_path)
                        image_paths.append(str(image_path))
                        logger.info(f"Extracted image: {image_path}")
                        
                    except Exception as e:
                        logger.warning(f"Error processing image: {e}")
                        continue
                
                if len(image_paths) >= self.max_images:
                    break
            
            doc.close()
            logger.info(f"Extracted {len(image_paths)} images from PDF")
            
        except Exception as e:
            logger.error(f"Error extracting images from PDF: {e}")
        
        return image_paths
    
    def parse_pdf_sections(self, text: str) -> Dict[str, str]:
        sections = {
            'abstract': '',
            'introduction': '',
            'methods': '',
            'results': '',
            'discussion': '',
            'conclusion': '',
            'full_text': text
        }
        
        text_lower = text.lower()
        
        section_markers = {
            'abstract': ['abstract', 'summary'],
            'introduction': ['introduction', '1. introduction', '1 introduction'],
            'methods': ['method', 'methodology', 'materials and methods', 'experimental'],
            'results': ['results', 'result', 'findings'],
            'discussion': ['discussion', 'discussion and', 'results and discussion'],
            'conclusion': ['conclusion', 'conclusions', 'concluding remarks']
        }
        
        try:
            for section_name, markers in section_markers.items():
                for marker in markers:
                    start_idx = text_lower.find(marker.lower())
                    if start_idx != -1:
                        end_idx = len(text)
                        
                        for other_section, other_markers in section_markers.items():
                            if other_section == section_name:
                                continue
                            for other_marker in other_markers:
                                temp_idx = text_lower.find(other_marker.lower(), start_idx + len(marker))
                                if temp_idx != -1 and temp_idx < end_idx:
                                    end_idx = temp_idx
                        
                        section_text = text[start_idx:end_idx].strip()
                        if len(section_text) > len(marker) + 50:
                            sections[section_name] = section_text[:5000]
                            break
        
        except Exception as e:
            logger.warning(f"Error parsing PDF sections: {e}")
        
        return sections
    
    def extract_all(self, pdf_path: str, doi: str) -> Tuple[Dict[str, str], List[str]]:
        text = self.extract_text_from_pdf(pdf_path)
        sections = self.parse_pdf_sections(text)
        images = self.extract_images_from_pdf(pdf_path, doi)
        
        return sections, images
