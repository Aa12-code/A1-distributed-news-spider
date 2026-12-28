# A1 分布式爬取动态新闻数据 —— 项目说明

课程：Python项目开发综合实训｜指导教师：王思峰｜6学时
选题：**财经与科技商业资讯**（3 个目标站点：新浪财经、36氪、澎湃新闻）

## 一、照着做必踩的坑（先看这一节）

| 网上常见写法 | 真实情况（2026-12-28 实测） | 后果 |
|---|---|---|
| 财联社 `nodeapi/updateTelegraphList` | 404；`v1/roll` 报签名错误 errno 10012 | 直接跑不通 |
| 澎湃 `contentapi/solr/search/searchNews` | 404（大部分 contentapi 已下线） | 直接跑不通 |
| 新浪 `lid=1587` 科技等 | `code 11 列表和页面没有经过注册` | 换 `lid=2509~2516` 已注册频道 |
| 36氪用 GET 请求 | 必须 POST + JSON body + 毫秒 timestamp | 拿不到数据 |
| 三站时间戳都当秒处理 | 新浪是秒，36氪/澎湃是毫秒 | 年份变成 5 万多年 |
| 新浪 `commentid` 直接 `int()` | 实为 `'cj:comos-xxx:0'` 字符串 ID | `ValueError` 崩溃，需容错转 0 |
| Anaconda 主环境(3.14)直接装库 | 部分库不兼容 | 用 Python 3.10 环境（conda `spider` 正好是 3.10） |
| 只用 pypi 镜像装包 | 清华源可能连不上 | 用官方源 `-i https://pypi.org/simple` |

## 二、环境准备

```bash
# 方案 A：用本机已有的 conda spider 环境（Python 3.10，推荐）
conda activate spider
pip install requests pandas pymysql redis pyecharts fake-useragent parsel -i https://pypi.org/simple

# 方案 B：新建虚拟环境
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt -i https://pypi.org/simple
```

启动 MySQL 8.0、Redis（按 `config.py` 修改密码），在 Navicat 或命令行执行 `schema.sql` 建库建表。
> 若暂时没装 MySQL/Redis，代码会自动降级（SQLite 存储 + 本地多进程队列），也能跑通全流程出图；装好服务后**无需改代码**即走 MySQL + Redis。

## 三、按顺序运行（对应工单 8 个步骤）

```bash
# 步骤 3：单机爬虫（抓包 -> 请求 -> 解析 -> 存 JSON/CSV）
python single_spider.py

# 步骤 4：分布式改造（Redis 任务队列 + 多进程 + 去重 + 断点续爬 + 日志）
python distributed_spider.py --workers 4

# 步骤 6：pandas 清洗去重 + 批量入库 MySQL
python clean_store.py

# 步骤 6：pyecharts 词云 / 来源分布 / 发布趋势 / 热度Top10
python visualize.py
```

## 四、文件结构

```
config.py               全局配置（接口、UA池、2秒间隔、MySQL/Redis）
parsers.py              三站动态接口抓取与 JSON 解析
single_spider.py        步骤3 单机爬虫
distributed_spider.py   步骤4 Redis 分布式多进程爬虫
schema.sql              步骤2 MySQL 建库建表
clean_store.py          步骤6 清洗 + 批量入库
visualize.py            步骤6 pyecharts 可视化
AI使用日志.md           步骤7 工单必交：Prompt/输出/采纳与改造/反思
data/                   采集原始数据、清洗后 CSV、SQLite
logs/crawl.log          采集日志（断点续爬与合规留痕）
charts/                 5 张可视化 HTML 图表
```

## 五、评分对照（满分 100）

| 工单评分项 | 分值 | 对应交付 |
|---|---|---|
| 需求分析与选题 | 10 | 本 README 选题 + 三站接口分析 |
| 爬虫系统实现 | 30 | single_spider.py + distributed_spider.py（≥500 条、去重、断点续爬） |
| 数据入库与可视化 | 20 | schema.sql + clean_store.py + visualize.py |
| AI 工具应用与个性化 | 20 | AI使用日志.md + 逐行中文注释与个性化改造 |
| 报告撰写 | 20 | 附件4 实训报告（含 AI 使用反思与问题分析） |

## 六、合规提醒（工单明扣分项）
- 请求间隔 ≥2 秒（`config.REQUEST_INTERVAL = 2.0`），只采公开数据，不碰隐私
- 遵守 robots；异常立即停请求、查 `logs/crawl.log`、降并发
- AI 生成代码须逐行理解、改成自己的注释，提交《AI使用日志》，**直接复制 AI 代码提交记 0 分**
