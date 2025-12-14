import sys
sys.path.insert(0, '.')
from modules.ai_summarizer import AISummarizer
import yaml

with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

ai_config = config['api']['ai_summarizer']
ai_config['summarization'] = config['content']['summarization']

summarizer = AISummarizer(ai_config)

print('Testing AI Summarizer API (通义千问)...')
print('='*60)

test_abstract = """
This paper presents a cross-domain decision support system for spoil dumpsite 
selection in mega transportation infrastructure projects. The system integrates 
multiple criteria including environmental impact, transportation cost, and land 
availability. Using machine learning algorithms and GIS technology, the system 
can automatically evaluate potential dumpsite locations and provide optimal 
recommendations. The experimental results show that the proposed system can 
reduce decision time by 60% and improve site selection accuracy by 45%.
"""

content = {'full_text': test_abstract}

print('Test content:')
print(test_abstract)
print('\nSummarizing...\n')

summary = summarizer.summarize_article(content, test_abstract)

if summary:
    print('Summary result:')
    print('='*60)
    for key, value in summary.items():
        if value:
            print(f'\n【{key}】')
            print(value)
    print('\n' + '='*60)
    print('\n✅ AI summarization successful!')
else:
    print('❌ AI summarization failed')
