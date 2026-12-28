@echo off
chcp 936 >nul
cd /d "%~dp0"
set PY=C:/Users/阿瑜/.workbuddy/binaries/python/envs/news_spider/Scripts/python.exe
echo ============================================
echo   A1 分布式爬取动态新闻数据 - 一键运行
echo ============================================
echo.
echo [1/3] 分布式采集...
"%PY%" distributed_spider.py --workers 4
echo.
echo [2/3] 清洗入库...
"%PY%" clean_store.py
echo.
echo [3/3] 生成图表...
"%PY%" visualize.py
echo.
echo ============================================
echo   全部完成！数据见 data 文件夹，图表见 charts 文件夹
echo ============================================
pause
