import sys
sys.path.insert(0, '.')
from modules.translator import Translator
import yaml

with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

translator = Translator(config['api']['tencent_translate'])

print('Testing Tencent Translate API...')
print('='*60)

test_text = 'Cross-domain decision support system for spoil dumpsite selection in mega transportation infrastructure projects'

print(f'Original text: {test_text}')
print('\nTranslating...\n')

translated = translator.translate_text(test_text)

print(f'Translated text: {translated}')
print('='*60)

if translated != test_text:
    print('\n✅ Translation successful!')
else:
    print('\n❌ Translation failed or returned original text')
