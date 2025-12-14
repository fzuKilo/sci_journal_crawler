import requests

# 测试期刊网站访问
test_urls = [
    "https://doi.org/10.1016/j.autcon.2025.106694",  # Elsevier
    "https://doi.org/10.1061/jccee5.cpeng-7033",      # ASCE
    "https://doi.org/10.1002/cae.22750",              # Wiley
]

print("测试校园网期刊访问权限...")
print("="*60)

for url in test_urls:
    try:
        response = requests.get(url, timeout=10, allow_redirects=True)
        print(f"\n测试: {url}")
        print(f"状态码: {response.status_code}")
        print(f"最终URL: {response.url}")
        
        # 检查是否有PDF链接
        if 'pdf' in response.text.lower():
            print("✅ 可能有PDF访问权限")
        else:
            print("❌ 无法访问PDF")
            
    except Exception as e:
        print(f"❌ 访问失败: {e}")

print("\n" + "="*60)
print("\n如果看到403/401状态码，说明当前网络无订阅权限")
print("如果状态码是200且有PDF链接，说明有访问权限")
