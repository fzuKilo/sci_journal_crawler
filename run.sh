#!/bin/bash

echo "智能建造SCI文献自动爬取发布系统"
echo "===================================="
echo ""
echo "请选择运行模式："
echo "1. 测试API连接"
echo "2. 单次爬取（不发布）"
echo "3. 单次爬取 + 发布最重要的文章"
echo "4. 只发布（不爬取）"
echo "5. 启动定时任务（每天自动运行+发布）"
echo "6. 查看日志"
echo "7. 查看数据库统计"
echo "0. 退出"
echo ""
read -p "请输入选项 [0-7]: " choice

case $choice in
    1)
        echo "测试API连接..."
        python main.py --test
        ;;
    2)
        echo "开始爬取文献..."
        python main.py
        ;;
    3)
        echo "开始爬取文献并发布..."
        python main.py --publish
        ;;
    4)
        echo "发布最重要的文章..."
        python main.py --publish-only
        ;;
    5)
        echo "启动定时任务（按Ctrl+C停止）..."
        python main.py --schedule --publish
        ;;
    6)
        echo "显示最近日志..."
        tail -50 logs/crawler.log
        ;;
    7)
        echo "查询数据库统计..."
        sqlite3 data/articles.db "SELECT 
            COUNT(*) as total_articles,
            SUM(published_to_wechat) as published_count,
            SUM(CASE WHEN status='ready' THEN 1 ELSE 0 END) as ready_count,
            MAX(importance_score) as max_score,
            AVG(importance_score) as avg_score
        FROM articles;"
        ;;
    0)
        echo "退出"
        exit 0
        ;;
    *)
        echo "无效选项"
        exit 1
        ;;
esac
