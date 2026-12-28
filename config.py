# -*- coding: utf-8 -*-
"""
全局配置文件
--------------------------------------------------
集中管理：目标站点接口、合规采集参数、MySQL / Redis 连接信息。
把「易变参数」抽到配置文件，是工程化编码的习惯，也方便答辩讲解。
"""
import os

# ============ 项目路径（基于本文件所在目录，避免写死盘符）============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_DIR = os.path.join(BASE_DIR, "logs")
CHART_DIR = os.path.join(BASE_DIR, "charts")
for _d in (DATA_DIR, LOG_DIR, CHART_DIR):
    os.makedirs(_d, exist_ok=True)

# ============ 合规采集参数（工单红线：请求间隔 >= 2 秒）============
REQUEST_INTERVAL = 2.0          # 每次请求最少间隔 2 秒，防止 IP 被封、符合工单要求
TARGET_COUNT = 500              # 工单要求稳定合规采集 >= 500 条
MAX_RETRY = 3                   # 单请求失败重试次数
TIMEOUT = 15                    # 请求超时（秒）

# 随机 UA 池：伪装浏览器，降低被反爬拦截的概率（工单反爬策略之一）
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) "
    "Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
]

def random_headers():
    """从 UA 池随机取一个请求头；加上 Accept-Language 更像真实浏览器。"""
    import random
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }

# ============ 三站接口（均于 2026-12-28 实测 HTTP 200 + 有效 JSON）============
SINA_ROLL_URL = "https://feed.mix.sina.com.cn/api/roll/get"
SINA_PARAMS = {"pageid": 153, "lid": 2516, "num": 50}   # lid=2516 财经滚动
SINA_MAX_PAGE = 15                                       # 15 页 * 50 = 750 条，足够 >= 500

KRS_HOT_URL = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"

THEPAPER_SIDEBAR_URL = "https://cache.thepaper.cn/contentapi/wwwIndex/rightSidebar"

# ============ MySQL 配置（步骤 2 建库建表、步骤 6 批量入库使用）============
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "123456",        # 按自己本机 MySQL 密码修改
    "database": "news_spider",
    "charset": "utf8mb4",
}

# ============ Redis 配置（步骤 4 分布式任务队列、去重使用）============
REDIS_CONFIG = {
    "host": "127.0.0.1",
    "port": 6379,
    "db": 0,
    "password": None,            # 若本机 Redis 设了密码，在这里填
}
# Redis 中的键名，统一前缀便于管理和清理
REDIS_QUEUE_KEY = "news:task_queue"      # List：存放待采集任务（页码等）
REDIS_SEEN_KEY = "news:seen_urls"        # Set：已采集 URL，实现去重
REDIS_DONE_KEY = "news:done_keys"        # Set：已完成任务，实现断点续爬

# ============ 统一日志文件 ============
LOG_FILE = os.path.join(LOG_DIR, "crawl.log")
