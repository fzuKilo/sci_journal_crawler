import sys
sys.path.insert(0, '.')
from modules.wechat_publisher import WeChatPublisher
import yaml

with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

publisher = WeChatPublisher(config['api']['wechat'])

print('Testing WeChat Official Account API...')
print('='*60)

print(f'AppID: {config["api"]["wechat"]["app_id"]}')
print(f'AppSecret: {"*" * 20 if config["api"]["wechat"]["app_secret"] else "Not configured"}')
print()

if not config['api']['wechat']['app_secret']:
    print('❌ WeChat AppSecret not configured in config.yaml')
    print('\nPlease configure:')
    print('1. Visit https://mp.weixin.qq.com')
    print('2. Login to your WeChat Official Account')
    print('3. Go to: 开发 -> 基本配置')
    print('4. Get AppID and AppSecret')
    print('5. Update config.yaml with your credentials')
else:
    print('Testing connection...\n')
    
    success = publisher.test_connection()
    
    if success:
        print('✅ WeChat API connection successful!')
        print('\nTesting get draft list...')
        drafts = publisher.get_draft_list(count=5)
        print(f'Found {len(drafts)} drafts in your account')
    else:
        print('❌ WeChat API connection failed')
        print('\nPossible reasons:')
        print('1. AppSecret is incorrect')
        print('2. IP whitelist not configured')
        print('3. Account permissions insufficient')
        print('4. Network connection issue')

print('='*60)
