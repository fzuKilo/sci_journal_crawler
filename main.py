#!/usr/bin/env python3

import yaml
import logging
import argparse
from pathlib import Path
import sys
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from modules.crossref_crawler import CrossrefCrawler
from modules.pdf_downloader import PDFDownloader
from modules.content_extractor import ContentExtractor
from modules.ai_summarizer import AISummarizer
from modules.translator import Translator
from modules.formatter import ArticleFormatter
from modules.wechat_publisher import WeChatPublisher
from modules.database import ArticleDatabase


def setup_logging(config: dict):
    log_config = config.get('logging', {})
    log_level = log_config.get('level', 'INFO')
    log_file = log_config.get('file', './logs/crawler.log')
    console = log_config.get('console', True)
    
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    handlers = []
    
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(getattr(logging, log_level))
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    handlers.append(file_handler)
    
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level))
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        handlers.append(console_handler)
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        handlers=handlers
    )
    
    return logging.getLogger(__name__)


def load_config(config_path: str = 'config.yaml') -> dict:
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config


def process_article(
    article_info: dict,
    pdf_downloader: PDFDownloader,
    content_extractor: ContentExtractor,
    ai_summarizer: AISummarizer,
    translator: Translator,
    formatter: ArticleFormatter,
    database: ArticleDatabase,
    logger: logging.Logger
) -> dict:
    
    doi = article_info['doi']
    
    logger.info(f"Processing article: {article_info['title'][:100]}")
    
    pdf_path = None
    if pdf_downloader.config.get('enabled', True):
        pdf_path = pdf_downloader.download_from_doi(doi)
        article_info['pdf_path'] = pdf_path
    
    sections = {}
    images = []
    if pdf_path:
        try:
            sections, images = content_extractor.extract_all(pdf_path, doi)
            article_info['full_text'] = sections.get('full_text', '')
        except Exception as e:
            logger.error(f"Error extracting content: {e}")
    
    summary = None
    if ai_summarizer.summarization_config.get('enabled', True):
        summary = ai_summarizer.summarize_article(
            sections if sections else {},
            article_info.get('abstract', '')
        )
        article_info['summary'] = summary
    
    article_info = translator.translate_article_info(article_info)
    
    if summary:
        summary = translator.translate_summary(summary)
        article_info['summary'] = summary
    
    importance_score = ai_summarizer.score_article_importance(article_info, summary)
    article_info['importance_score'] = importance_score
    
    article_info['images'] = images
    article_info['status'] = 'ready'
    
    database.insert_article(article_info)
    
    logger.info(f"Article processed successfully: {doi} (score: {importance_score:.2f})")
    
    return article_info


def crawl_and_process(config: dict, logger: logging.Logger, auto_publish: bool = False):
    logger.info("=" * 80)
    logger.info(f"Starting crawl job at {datetime.now()}")
    logger.info("=" * 80)
    
    crawler = CrossrefCrawler(config['api']['crossref'])
    pdf_downloader = PDFDownloader(config['content']['pdf_download'])
    content_extractor = ContentExtractor(config['content'])
    ai_summarizer = AISummarizer(config['api']['ai_summarizer'])
    translator = Translator(config['api']['tencent_translate'])
    formatter = ArticleFormatter(config['article_template'])
    wechat_publisher = WeChatPublisher(config['api']['wechat'])
    database = ArticleDatabase(config['database'])
    
    journals = config['journals']
    filters = config['filters']
    
    articles = crawler.crawl_journals(journals, filters)
    
    logger.info(f"Found {len(articles)} matching articles")
    
    processed_articles = []
    for article_info in articles:
        doi = article_info['doi']
        
        if database.article_exists(doi):
            logger.info(f"Article already processed: {doi}")
            continue
        
        try:
            processed_article = process_article(
                article_info,
                pdf_downloader,
                content_extractor,
                ai_summarizer,
                translator,
                formatter,
                database,
                logger
            )
            processed_articles.append(processed_article)
            
        except Exception as e:
            logger.error(f"Error processing article {doi}: {e}")
            continue
    
    logger.info(f"Processed {len(processed_articles)} new articles")
    
    if auto_publish:
        publish_top_article(config, logger)
    
    stats = database.get_statistics()
    logger.info(f"Database statistics: {stats}")
    logger.info("=" * 80)
    logger.info(f"Crawl job completed at {datetime.now()}")
    logger.info("=" * 80)


def publish_top_article(config: dict, logger: logging.Logger):
    logger.info("Publishing top article to WeChat...")
    
    database = ArticleDatabase(config['database'])
    formatter = ArticleFormatter(config['article_template'])
    wechat_publisher = WeChatPublisher(config['api']['wechat'])
    
    top_article = database.get_top_unpublished_article()
    
    if not top_article:
        logger.info("No unpublished articles available")
        return
    
    logger.info(f"Top article selected: {top_article['title'][:100]} (score: {top_article['importance_score']})")
    
    summary = eval(top_article.get('summary', '{}')) if isinstance(top_article.get('summary'), str) else top_article.get('summary', {})
    images = top_article.get('images', '').split(', ') if top_article.get('images') else []
    
    wechat_data = formatter.format_for_wechat(top_article, summary, images)
    
    media_id = wechat_publisher.create_draft(wechat_data, images)
    
    if media_id:
        database.update_article_status(top_article['doi'], 'published', published=True)
        logger.info(f"Successfully created WeChat draft with media_id: {media_id}")
        logger.info("Please review and publish from WeChat Official Account backend")
    else:
        logger.error("Failed to create WeChat draft")


def main():
    parser = argparse.ArgumentParser(description='SCI Journal Article Crawler and Publisher')
    parser.add_argument('--config', default='config.yaml', help='Path to config file')
    parser.add_argument('--schedule', action='store_true', help='Run as scheduled job')
    parser.add_argument('--publish', action='store_true', help='Publish top article after crawling')
    parser.add_argument('--publish-only', action='store_true', help='Only publish top article without crawling')
    parser.add_argument('--test', action='store_true', help='Test API connections')
    
    args = parser.parse_args()
    
    config = load_config(args.config)
    logger = setup_logging(config)
    
    logger.info("SCI Journal Crawler started")
    
    if args.test:
        logger.info("Testing API connections...")
        
        translator = Translator(config['api']['tencent_translate'])
        test_text = translator.translate_text("Hello, World!")
        logger.info(f"Translation test: 'Hello, World!' -> '{test_text}'")
        
        wechat = WeChatPublisher(config['api']['wechat'])
        wechat_ok = wechat.test_connection()
        logger.info(f"WeChat connection: {'OK' if wechat_ok else 'FAILED'}")
        
        return
    
    if args.publish_only:
        publish_top_article(config, logger)
        return
    
    if args.schedule:
        scheduler_config = config.get('scheduler', {})
        
        if not scheduler_config.get('enabled', True):
            logger.error("Scheduler is disabled in config")
            return
        
        scheduler = BlockingScheduler()
        
        mode = scheduler_config.get('mode', 'interval')
        
        if mode == 'interval':
            interval_config = scheduler_config['interval']
            days = interval_config.get('days', 1)
            hours = interval_config.get('hours', 0)
            minutes = interval_config.get('minutes', 0)
            
            trigger = IntervalTrigger(days=days, hours=hours, minutes=minutes)
            scheduler.add_job(
                lambda: crawl_and_process(config, logger, auto_publish=args.publish),
                trigger=trigger,
                id='crawl_job',
                name='Crawl SCI journals'
            )
            logger.info(f"Scheduled job: every {days} days, {hours} hours, {minutes} minutes")
            
        elif mode == 'cron':
            cron_expr = scheduler_config['cron']['expression']
            trigger = CronTrigger.from_crontab(cron_expr)
            scheduler.add_job(
                lambda: crawl_and_process(config, logger, auto_publish=args.publish),
                trigger=trigger,
                id='crawl_job',
                name='Crawl SCI journals'
            )
            logger.info(f"Scheduled job: cron expression '{cron_expr}'")
        
        logger.info("Scheduler started, press Ctrl+C to exit")
        
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logger.info("Scheduler stopped")
    
    else:
        crawl_and_process(config, logger, auto_publish=args.publish)


if __name__ == '__main__':
    main()
