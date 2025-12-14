import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class ArticleFormatter:
    
    def __init__(self, config: dict):
        self.config = config
        self.title_format = config.get('title_format', '【{journal_short}】{title_cn}')
        self.journal_short_names = config.get('journal_short_names', {})
        self.template = config.get('template', '')
    
    def format_article(
        self,
        article_info: Dict,
        summary: Optional[Dict[str, str]] = None,
        images: Optional[List[str]] = None
    ) -> str:
        journal = article_info.get('journal', '')
        journal_short = self.journal_short_names.get(journal, journal[:10])
        
        title_cn = article_info.get('title_cn', article_info.get('title', ''))
        title_en = article_info.get('title', '')
        
        formatted_title = self.title_format.format(
            journal_short=journal_short,
            title_cn=title_cn
        )
        
        authors = article_info.get('authors', [])
        authors_str = ', '.join(authors[:5])
        if len(authors) > 5:
            authors_str += ' 等'
        
        affiliations = article_info.get('affiliations', [])
        affiliations_str = '; '.join(affiliations[:3])
        if len(affiliations) > 3:
            affiliations_str += ' 等'
        
        publish_date = article_info.get('publish_date', '')
        doi = article_info.get('doi', '')
        
        summary_content = self._format_summary(summary, article_info)
        
        keywords = self._extract_keywords(article_info, summary)
        keywords_str = ' | '.join(keywords)
        
        article_text = self.template.format(
            title_cn=title_cn,
            title_en=title_en,
            journal=journal,
            publish_date=publish_date,
            authors=authors_str,
            affiliations=affiliations_str if affiliations_str else '未提供',
            doi=doi,
            summary_content=summary_content,
            keywords=keywords_str
        )
        
        return article_text
    
    def _format_summary(self, summary: Optional[Dict[str, str]], article_info: Dict) -> str:
        if not summary:
            abstract_cn = article_info.get('abstract_cn', '')
            if abstract_cn:
                return f"## 摘要\n\n{abstract_cn}"
            else:
                return "## 摘要\n\n暂无中文摘要"
        
        sections = []
        
        section_titles = {
            'background': '## 研究背景',
            'methods': '## 研究方法',
            'experiments': '## 实验结果',
            'conclusions': '## 主要结论'
        }
        
        for key, title in section_titles.items():
            content = summary.get(key, '').strip()
            if content:
                sections.append(f"{title}\n\n{content}")
        
        if not sections:
            abstract_cn = article_info.get('abstract_cn', article_info.get('abstract', ''))
            return f"## 研究内容\n\n{abstract_cn}"
        
        return '\n\n'.join(sections)
    
    def _extract_keywords(self, article_info: Dict, summary: Optional[Dict[str, str]]) -> List[str]:
        keywords = []
        
        title = article_info.get('title', '').lower()
        abstract = article_info.get('abstract', '').lower()
        
        keyword_map = {
            'bim': 'BIM',
            'building information': 'BIM',
            'digital twin': '数字孪生',
            'machine learning': '机器学习',
            'deep learning': '深度学习',
            'neural network': '神经网络',
            'artificial intelligence': '人工智能',
            'computer vision': '计算机视觉',
            'robotics': '机器人',
            'automation': '自动化',
            'intelligent construction': '智能建造',
            'smart construction': '智能建造',
            'intelligent design': '智能设计',
            'intelligent maintenance': '智能运维',
            'iot': '物联网',
            'internet of things': '物联网',
            'cloud computing': '云计算',
            'big data': '大数据',
            'augmented reality': '增强现实',
            'virtual reality': '虚拟现实',
            'point cloud': '点云',
            'semantic segmentation': '语义分割',
            'object detection': '目标检测',
            'reinforcement learning': '强化学习',
            'optimization': '优化',
            'simulation': '仿真'
        }
        
        for keyword, cn_keyword in keyword_map.items():
            if keyword in title or keyword in abstract:
                if cn_keyword not in keywords:
                    keywords.append(cn_keyword)
        
        if len(keywords) < 3:
            default_keywords = ['智能建造', '工程信息学', '计算机辅助设计']
            for kw in default_keywords:
                if kw not in keywords:
                    keywords.append(kw)
                if len(keywords) >= 5:
                    break
        
        return keywords[:5]
    
    def format_for_wechat(
        self,
        article_info: Dict,
        summary: Optional[Dict[str, str]] = None,
        images: Optional[List[str]] = None
    ) -> Dict:
        content = self.format_article(article_info, summary, images)
        
        title_cn = article_info.get('title_cn', article_info.get('title', ''))
        journal = article_info.get('journal', '')
        journal_short = self.journal_short_names.get(journal, journal[:10])
        
        wechat_title = f"【{journal_short}】{title_cn[:40]}"
        if len(title_cn) > 40:
            wechat_title += '...'
        
        author = article_info.get('authors', [''])[0] if article_info.get('authors') else '未知作者'
        
        digest = self._generate_digest(summary, article_info)
        
        return {
            'title': wechat_title,
            'author': author,
            'digest': digest,
            'content': content,
            'content_source_url': article_info.get('url', ''),
            'thumb_media_id': '',
            'need_open_comment': 0,
            'only_fans_can_comment': 0
        }
    
    def _generate_digest(self, summary: Optional[Dict[str, str]], article_info: Dict) -> str:
        if summary and summary.get('background'):
            digest = summary['background'][:100]
        elif article_info.get('abstract_cn'):
            digest = article_info['abstract_cn'][:100]
        elif article_info.get('abstract'):
            digest = article_info['abstract'][:100]
        else:
            title = article_info.get('title', '')
            digest = f"最新研究: {title[:80]}"
        
        if len(digest) > 100:
            digest = digest[:97] + '...'
        
        return digest
