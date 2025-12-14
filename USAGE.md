# 智能建造SCI文献自动爬取发布系统 - 使用指南

## 快速开始

### 1. 安装依赖

```bash
cd /python/sci_journal_crawler
pip install -r requirements.txt
```

### 2. 配置API密钥

编辑 `config.yaml` 文件，填入以下必需的API配置：

#### 阿里通义千问API (必需)
```yaml
api:
  ai_summarizer:
    provider: "qianwen"
    qianwen:
      api_key: "sk-xxxxxx"  # 填入您的API Key
      model: "qwen-plus"
```

申请地址: https://dashscope.aliyun.com/

#### 腾讯翻译API (必需)
```yaml
api:
  tencent_translate:
    secret_id: "AKIDxxxxxx"  # 填入您的SecretId
    secret_key: "xxxxxx"     # 填入您的SecretKey
    region: "ap-beijing"
```

申请地址: https://cloud.tencent.com/product/tmt

#### 微信公众号API (可选，用于发布)
```yaml
api:
  wechat:
    app_id: "wxxxxxxx"      # 填入您的AppID
    app_secret: "xxxxxx"    # 填入您的AppSecret
```

获取方式: 微信公众平台后台 -> 开发 -> 基本配置

### 3. 运行程序

#### 单次运行（手动爬取）
```bash
python main.py
```

#### 测试API连接
```bash
python main.py --test
```

#### 单次运行 + 自动发布最重要的文章
```bash
python main.py --publish
```

#### 只发布文章（不爬取）
```bash
python main.py --publish-only
```

#### 启动定时任务（每天自动运行）
```bash
python main.py --schedule --publish
```

## 功能详解

### 1. 文献爬取

系统自动从以下期刊爬取最新文献：
- Automation in Construction
- Advanced Engineering Informatics  
- Journal of Computing in Civil Engineering
- Computer-Aided Civil and Infrastructure Engineering

### 2. 智能筛选

根据关键词自动筛选相关文献：
- 智能设计、智能运维、智能施工
- BIM、数字孪生、机器学习、深度学习
- 人工智能、计算机视觉、机器人等

可在 `config.yaml` 中自定义关键词列表。

### 3. AI总结

使用通义千问AI自动总结文献内容：
- 研究背景
- 研究方法
- 实验结果
- 主要结论

### 4. 自动翻译

使用腾讯翻译API将英文内容翻译成中文。

### 5. 图片提取

从PDF中自动提取关键图片（最多5张）。

### 6. 重要性评分

系统自动对文章进行评分，考虑因素：
- 期刊影响因子（权重最高）
- 关键词匹配度
- 发表时间（最新优先）
- 作者数量等

### 7. 自动发布

每天自动选择评分最高的文章生成微信公众号草稿。

## 配置说明

### 期刊配置

```yaml
journals:
  - name: "Automation in Construction"
    issn: "0926-5805"
    enabled: true  # 设为false可禁用
```

### 筛选条件

```yaml
filters:
  time_range_years: 1  # 爬取最近1年的文献
  keywords:  # 可自定义关键词
    - "intelligent construction"
    - "BIM"
    - "digital twin"
```

### 定时任务

```yaml
scheduler:
  enabled: true
  mode: "interval"  # 间隔模式
  interval:
    days: 1  # 每天运行一次
    start_time: "09:00"  # 每天9点
```

或使用cron模式：
```yaml
scheduler:
  mode: "cron"
  cron:
    expression: "0 9 * * *"  # 每天9点
```

## 目录结构

```
sci_journal_crawler/
├── config.yaml              # 配置文件
├── main.py                  # 主程序
├── requirements.txt         # 依赖包
├── modules/                 # 核心模块
│   ├── crossref_crawler.py
│   ├── pdf_downloader.py
│   ├── content_extractor.py
│   ├── ai_summarizer.py
│   ├── translator.py
│   ├── formatter.py
│   ├── wechat_publisher.py
│   └── database.py
├── data/                    # 数据目录
│   ├── articles.db         # 文章数据库
│   ├── pdfs/               # PDF文件
│   └── images/             # 提取的图片
└── logs/                   # 日志文件
    └── crawler.log
```

## 工作流程

```
1. 从Crossref API爬取文献元数据
   ↓
2. 根据关键词和时间筛选
   ↓
3. 下载PDF全文（如果有权限）
   ↓
4. 提取文本和图片
   ↓
5. AI总结（背景、方法、实验、结论）
   ↓
6. 翻译成中文
   ↓
7. 计算重要性评分
   ↓
8. 保存到数据库
   ↓
9. 选择评分最高的文章
   ↓
10. 生成微信公众号草稿
```

## 常见问题

### Q1: 无法下载PDF怎么办？
A: 大多数期刊需要订阅权限。如果无法下载，系统会使用摘要进行总结。您可以在config.yaml中设置：
```yaml
content:
  pdf_download:
    enabled: false  # 禁用PDF下载
```

### Q2: AI总结质量不好？
A: 可以调整配置：
```yaml
ai_summarizer:
  qianwen:
    model: "qwen-max"  # 使用更强的模型
summarization:
  temperature: 0.2  # 降低温度使结果更保守
```

### Q3: 翻译API配额不够？
A: 腾讯翻译提供500万字符/月免费额度，正常使用足够。如需更多可升级套餐。

### Q4: 如何添加新期刊？
A: 在config.yaml中添加：
```yaml
journals:
  - name: "Journal Name"
    issn: "xxxx-xxxx"  # 期刊ISSN号
    publisher: "Publisher"
    enabled: true
```

### Q5: 如何修改文章格式？
A: 编辑config.yaml中的article_template部分。

### Q6: 微信草稿如何发布？
A: 系统只能创建草稿，需要：
1. 登录微信公众平台
2. 进入"素材管理" -> "草稿箱"
3. 找到自动生成的草稿
4. 审核后点击发布

### Q7: 如何后台运行定时任务？
```bash
# Linux/Mac
nohup python main.py --schedule --publish > output.log 2>&1 &

# 或使用screen
screen -S crawler
python main.py --schedule --publish
# Ctrl+A+D 退出screen
```

### Q8: 日志在哪里查看？
```bash
tail -f logs/crawler.log
```

## 费用预估

假设每天处理10篇文章：

- **通义千问**: ~0.5元/天 (qwen-plus: 0.004元/千tokens)
- **腾讯翻译**: 免费 (500万字符/月)
- **微信公众号**: 免费
- **总计**: 约15元/月

## 技术支持

- GitHub Issues: [提交问题]
- 配置文件: config.yaml
- 日志文件: logs/crawler.log

## 最佳实践

1. **首次运行**先测试API连接：`python main.py --test`
2. **单次运行**确认功能正常后再启用定时任务
3. **定期检查**日志文件和数据库状态
4. **人工审核**AI生成的内容后再发布
5. **备份数据库**定期备份data/articles.db

## 更新日志

- v1.0.0 (2025-12-12)
  - 初始版本发布
  - 支持4大期刊爬取
  - AI总结和翻译功能
  - 自动评分和发布
  - 定时任务调度
