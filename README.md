# 智能建造SCI文献自动爬取发布系统

## 功能特点

- ✅ 自动爬取4大智能建造顶级期刊最新文献
- ✅ 基于关键词智能筛选相关文献
- ✅ AI自动总结提炼（背景、方法、实验、结论）
- ✅ 自动翻译成中文（腾讯翻译API）
- ✅ 提取并保留文献图片
- ✅ 自动生成微信公众号草稿
- ✅ 定时任务调度
- ✅ 去重机制，避免重复推送

## 支持的期刊

1. **Automation in Construction** (影响因子: 10.3)
2. **Advanced Engineering Informatics** (影响因子: 8.8)
3. **Journal of Computing in Civil Engineering** (影响因子: 5.7)
4. **Computer-Aided Civil and Infrastructure Engineering** (影响因子: 11.8)

## 系统架构

```
智能建造文献爬虫系统
│
├── config.yaml                    # 配置文件
├── main.py                        # 主程序入口
├── requirements.txt               # 依赖包
├── modules/
│   ├── __init__.py
│   ├── crossref_crawler.py       # Crossref API爬虫
│   ├── pdf_downloader.py         # PDF下载器
│   ├── content_extractor.py      # 内容和图片提取
│   ├── ai_summarizer.py          # AI总结模块
│   ├── translator.py             # 腾讯翻译模块
│   ├── formatter.py              # 内容格式化
│   ├── wechat_publisher.py       # 微信草稿发布
│   └── database.py               # 数据库管理
├── templates/
│   └── article_template.txt      # 文章模板
├── data/
│   ├── articles.db               # SQLite数据库
│   ├── pdfs/                     # PDF文件存储
│   └── images/                   # 图片存储
└── logs/
    └── crawler.log               # 日志文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

编辑 `config.yaml` 文件，填入以下API密钥：

#### 必需的API：

**腾讯翻译API**（免费额度500万字符/月）
- 注册地址: https://cloud.tencent.com/product/tmt
- 获取 `SecretId` 和 `SecretKey`

**AI总结API**（选择其一）：
- **阿里通义千问**（推荐）: https://dashscope.aliyun.com/
- **智谱AI**: https://open.bigmodel.cn/
- **OpenAI**: https://platform.openai.com/
- **Kimi**: https://platform.moonshot.cn/

#### 可选的API：

**微信公众号**（用于发布草稿）
- 需要认证的服务号或订阅号
- 获取 `AppID` 和 `AppSecret`

### 3. 配置筛选条件

在 `config.yaml` 中可配置：
- 期刊列表（启用/禁用）
- 时间范围（默认1年）
- 关键词列表
- 图片提取参数
- AI总结参数

### 4. 运行程序

```bash
# 单次运行
python main.py

# 启用定时任务（后台运行）
python main.py --schedule
```

## 配置说明

### 期刊配置

```yaml
journals:
  - name: "Automation in Construction"
    issn: "0926-5805"
    enabled: true  # 设置为false可禁用该期刊
```

### 筛选条件

```yaml
filters:
  time_range_years: 1  # 爬取最近1年的文献
  keywords:  # 关键词列表，可自定义
    - "intelligent construction"
    - "BIM"
    - "digital twin"
```

### AI总结配置

```yaml
ai_summarizer:
  provider: "qianwen"  # 选择AI服务商
  qianwen:
    api_key: "your_api_key"
    model: "qwen-plus"
```

### 图片提取配置

```yaml
image_extraction:
  enabled: true
  max_images: 5  # 每篇文章最多提取5张图片
  min_width: 200  # 过滤小图
  min_height: 200
```

## 工作流程

1. **爬取文献** - 从Crossref API获取最新发表的文献元数据
2. **关键词筛选** - 根据标题和摘要匹配关键词
3. **下载PDF** - 尝试下载文献全文PDF（需要访问权限）
4. **提取内容** - 从PDF提取文本和图片
5. **AI总结** - 使用大语言模型总结背景、方法、实验、结论
6. **翻译** - 使用腾讯翻译API翻译成中文
7. **格式化** - 按模板生成微信公众号文章
8. **生成草稿** - 调用微信API创建草稿（需人工审核后发布）
9. **记录数据库** - 保存已处理文献，避免重复

## 数据存储

系统使用SQLite数据库存储已处理的文献信息：
- DOI（唯一标识）
- 标题
- 作者
- 发表日期
- 处理时间
- 发布状态

## 定时任务

支持两种调度模式：

**间隔模式**（默认）:
```yaml
interval:
  days: 1  # 每天运行一次
  start_time: "09:00"  # 每天9点运行
```

**Cron模式**:
```yaml
cron:
  expression: "0 9 * * *"  # 每天9点运行
```

## 注意事项

1. **PDF下载限制** - 需要有期刊订阅权限才能下载全文，否则只能使用摘要
2. **API配额** - 注意各API的免费额度，超出后会产生费用
3. **版权声明** - 仅用于学术交流，注明文献来源
4. **请求频率** - 遵守API的访问频率限制，避免被封禁
5. **人工审核** - 建议审核AI生成的内容后再发布

## 费用预估

假设每天处理10篇文章：

- **腾讯翻译**: 免费（500万字符/月远超需求）
- **通义千问**: 约0.5元/天（qwen-plus: 0.004元/千tokens）
- **微信公众号**: 免费
- **总计**: 约15元/月

## API申请指南

### 腾讯翻译API
1. 访问 https://cloud.tencent.com/product/tmt
2. 注册/登录腾讯云账号
3. 开通机器翻译服务
4. 在控制台获取 SecretId 和 SecretKey

### 阿里通义千问API
1. 访问 https://dashscope.aliyun.com/
2. 注册/登录阿里云账号
3. 开通DashScope服务
4. 创建API Key

### 微信公众号API
1. 注册微信公众号（需要认证）
2. 登录公众平台后台
3. 开发 -> 基本配置 -> 获取AppID和AppSecret
4. 配置服务器IP白名单

## 常见问题

**Q: 无法下载PDF怎么办？**  
A: 大多数期刊需要订阅权限。如果无法下载，系统会使用摘要进行总结。

**Q: AI总结质量不好？**  
A: 可以调整 `prompt_template` 和 `temperature` 参数，或更换更强的模型。

**Q: 如何添加新的期刊？**  
A: 在 `config.yaml` 的 `journals` 部分添加期刊名称和ISSN号。

**Q: 如何调整关键词？**  
A: 在 `config.yaml` 的 `filters.keywords` 部分添加或删除关键词。

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请提交Issue。
