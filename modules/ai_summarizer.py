import logging
from typing import Dict, Optional
import dashscope
from dashscope import Generation

logger = logging.getLogger(__name__)


class AISummarizer:
    
    def __init__(self, config: dict):
        self.config = config
        self.provider = config.get('provider', 'qianwen')
        self.summarization_config = config.get('summarization', {})
        
        if self.provider == 'qianwen':
            qianwen_config = config.get('qianwen', {})
            self.api_key = qianwen_config.get('api_key', '')
            self.model = qianwen_config.get('model', 'qwen-plus')
            dashscope.api_key = self.api_key
        
        self.max_tokens = self.summarization_config.get('max_tokens', 1000)
        self.temperature = self.summarization_config.get('temperature', 0.3)
        self.prompt_template = self.summarization_config.get('prompt_template', '')
    
    def summarize_article(self, content: Dict[str, str], abstract: str = '') -> Optional[Dict[str, str]]:
        if not self.summarization_config.get('enabled', True):
            logger.info("AI summarization is disabled")
            return None
        
        if not self.api_key:
            logger.warning("AI API key not configured, skipping summarization")
            return None
        
        full_text = content.get('full_text', '')
        
        if not full_text and abstract:
            logger.info("Using abstract as content source")
            full_text = abstract
        
        if not full_text:
            logger.warning("No content available for summarization")
            return None
        
        text_to_summarize = full_text[:20000]
        
        try:
            if self.provider == 'qianwen':
                return self._summarize_with_qianwen(text_to_summarize)
            else:
                logger.error(f"Unsupported AI provider: {self.provider}")
                return None
                
        except Exception as e:
            logger.error(f"Error during AI summarization: {e}")
            return None
    
    def _summarize_with_qianwen(self, text: str) -> Optional[Dict[str, str]]:
        prompt = self.prompt_template.format(content=text)
        
        try:
            logger.info("Calling Qianwen API for summarization")
            
            response = Generation.call(
                model=self.model,
                prompt=prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                result_format='message'
            )
            
            if response.status_code == 200:
                output_text = response.output.choices[0].message.content
                logger.info("Successfully generated summary")
                
                summary_dict = self._parse_summary_output(output_text)
                return summary_dict
            else:
                logger.error(f"Qianwen API error: {response.code} - {response.message}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling Qianwen API: {e}")
            return None
    
    def _parse_summary_output(self, output: str) -> Dict[str, str]:
        sections = {
            'background': '',
            'methods': '',
            'experiments': '',
            'conclusions': ''
        }
        
        lines = output.split('\n')
        current_section = None
        section_content = []
        
        section_markers = {
            '研究背景': 'background',
            '背景': 'background',
            '研究方法': 'methods',
            '方法': 'methods',
            '实验结果': 'experiments',
            '结果': 'experiments',
            '实验': 'experiments',
            '主要结论': 'conclusions',
            '结论': 'conclusions'
        }
        
        for line in lines:
            line = line.strip()
            
            if not line or line.startswith('#'):
                matched = False
                for marker, section_key in section_markers.items():
                    if marker in line:
                        if current_section and section_content:
                            sections[current_section] = '\n'.join(section_content).strip()
                        current_section = section_key
                        section_content = []
                        matched = True
                        break
                
                if not matched and line.startswith('#'):
                    continue
            else:
                if current_section:
                    section_content.append(line)
        
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content).strip()
        
        if not any(sections.values()):
            sections['background'] = output
        
        logger.debug(f"Parsed summary sections: {list(sections.keys())}")
        return sections
    
    def score_article_importance(self, article_info: Dict, summary: Optional[Dict[str, str]] = None) -> float:
        score = 0.0
        
        journal_scores = {
            "Computer-Aided Civil and Infrastructure Engineering": 11.8,
            "Automation in Construction": 10.3,
            "Advanced Engineering Informatics": 8.8,
            "Journal of Computing in Civil Engineering": 5.7
        }
        
        journal = article_info.get('journal', '')
        score += journal_scores.get(journal, 5.0)
        
        title = article_info.get('title', '').lower()
        abstract = article_info.get('abstract', '').lower()
        
        high_value_keywords = [
            'deep learning', 'machine learning', 'artificial intelligence', 'ai',
            'digital twin', 'bim', 'computer vision', 'neural network',
            'transformer', 'automation', 'robotics', 'intelligent'
        ]
        
        for keyword in high_value_keywords:
            if keyword in title:
                score += 1.0
            elif keyword in abstract:
                score += 0.5
        
        authors = article_info.get('authors', [])
        if len(authors) >= 5:
            score += 1.0
        
        if summary:
            summary_text = ' '.join(summary.values()).lower()
            if len(summary_text) > 500:
                score += 0.5
        
        publish_date = article_info.get('publish_date', '')
        if publish_date:
            year = publish_date.split('-')[0]
            if year == '2024' or year == '2025':
                score += 1.0
        
        logger.info(f"Article importance score: {score:.2f} for '{article_info.get('title', '')[:50]}'")
        return score
