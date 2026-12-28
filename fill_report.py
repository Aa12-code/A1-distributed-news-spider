# -*- coding: utf-8 -*-
"""把本次实训内容填入「附件4」实训报告模板，并插入可视化图表。"""
import os
import shutil
import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import config as cfg

SRC = r"C:\Users\阿瑜\Desktop\附件4.兰州资源环境职业技术大学-实训报告(1).docx"
DST = r"C:\Users\阿瑜\WorkBuddy\2026-12-28-10-02-45\outputs\2530500259-薛瑞-实训报告A1-分布式爬取动态新闻数据.docx"
SHOT = os.path.join(cfg.BASE_DIR, "screenshots")

shutil.copyfile(SRC, DST)
doc = docx.Document(DST)
body = doc.element.body
paras = doc.paragraphs
tables = doc.tables


def set_cell(cell, text):
    """替换单元格文字，保留首个 run 的字体样式。"""
    p = cell.paragraphs[0]
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""
    else:
        p.add_run(text)


def replace_para(p, text):
    """替换段落文字，保留首个 run 样式。"""
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""
    else:
        p.add_run(text)


def find_para(sub):
    for p in doc.paragraphs:
        if sub in p.text:
            return p
    return None


def insert_para_after(p, text, bold=False, size=10.5):
    """在指定段落后插入一个新段落。"""
    new_p = p.insert_paragraph_before("")       # 先插在后面位置需借助 _p.addnext
    p._p.addnext(new_p._p)
    run = new_p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = "宋体"
    return new_p


def insert_pic_after(p, img_path, width=13.5):
    """在指定段落后插入居中图片。"""
    np = p.insert_paragraph_before("")
    p._p.addnext(np._p)
    np.alignment = WD_ALIGN_PARAGRAPH.CENTER
    np.add_run().add_picture(img_path, width=Cm(width))
    return np

# ============ 1) 封面表（9×2，col1 字段名，col2 下划线填空）============
cover = tables[0]
cover_vals = {
    0: "Python项目开发综合实训",
    1: "分布式爬取动态新闻数据",
    2: "薛瑞",
    3: "2530500259",
    4: "2025级人工智能工程技术12班",
    5: "人工智能工程技术",
    6: "王思峰",
    7: "2027年01月04日",
    # 8 成绩：保持下划线空白（教师评定）
}
for row, val in cover_vals.items():
    set_cell(cover.cell(row, 1), val)
# 封面落款月份按实训日期改
p = find_para("二〇二六年九月")
if p:
    replace_para(p, "二〇二七年一月")

# ============ 2) 诚信声明签名：保持空白 ============

# ============ 3) 一、实训基本信息表 ============
info = tables[1]
set_cell(info.cell(0, 1), "Python项目开发综合实训")
set_cell(info.cell(0, 3), "（工单未给出）")
# r1 是合并行：实训项目名称占 col1
set_cell(info.cell(1, 1), "分布式爬取动态新闻数据")
set_cell(info.cell(2, 1), "软件实训机房")
set_cell(info.cell(2, 3), "2027年01月04日")
set_cell(info.cell(3, 1), "6学时")

# ============ 4) 二、实训目的（替换提示段）============
purpose = (
    "知识目标：掌握动态网页 AJAX 接口分析方法与 JSON 数据解析流程；理解分布式爬虫架构"
    "（任务队列、调度、去重）及 Redis 实现原理；掌握常见反爬策略（UA 伪装、频率控制）及合规应对；"
    "掌握数据清洗规则与 MySQL 批量入库流程。\n"
    "能力目标：能完成目标网站抓包分析，独立编写单机爬虫并扩展为多进程分布式爬虫；"
    "能完成数据清洗、去重并批量持久化，输出统计图表；能借助 AI 工具辅助接口定位与代码生成，"
    "并进行理解性改造与个性化扩展。\n"
    "素养目标：树立合法合规采集网络数据的法治意识；养成规范编码、完整注释、文档留痕的职业习惯；"
    "面对接口变更、反爬升级等难题保持锲而不舍的钻研精神。"
)
replace_para(find_para("（结合课程标准和本次实训项目"), purpose)

# ============ 5) 三、主要设备与仪器表 ============
dev = tables[2]
set_cell(dev.cell(1, 1), "软件开发实训计算机（内存≥16GB，可联网）")
set_cell(dev.cell(2, 1), "Windows + Python 3.10 + PyCharm/VS Code")
set_cell(dev.cell(3, 1), "MySQL 8.0、Redis、Navicat（本次以 SQLite/本地队列降级验证）")

# ============ 6) 四、实训内容与过程记录 ============
process = (
    "步骤1 选题与接口分析：选定「财经与科技商业资讯」垂直领域，确定新浪财经、36氪、澎湃新闻 3 个站点；"
    "用抓包与 curl 实测三站动态 JSON 接口，核对字段与时间戳单位（新浪秒级、36氪/澎湃毫秒级），"
    "排除已失效的财联社与澎湃搜索接口。\n"
    "步骤2 环境搭建：配置 Python 3.10 虚拟环境，安装 requests、pandas、pymysql、redis、pyecharts、parsel 等库；"
    "编写 schema.sql 建立 news_articles 表（标题、来源、时间、正文摘要、热度、链接、站点），并配置 Redis 连接。\n"
    "步骤3 单机爬虫开发：封装 parsers.py，将 17 个采集任务拆分为新浪 15 页 + 36氪热榜 + 澎湃热点；"
    "请求前 sleep(2) 保证合规间隔 ≥2 秒，随机 UA 伪装，失败重试 3 次并写采集日志；"
    "解析后保存 raw_news.json / raw_news.csv。\n"
    "步骤4 分布式改造：distributed_spider.py 基于 Redis List 任务队列，启动 4 个 worker 进程 rpop 并行消费，"
    "用 Redis Set（sadd）做任务去重、done_keys 实现断点续爬；本机未启动 Redis 时自动降级为本地多进程队列，"
    "实测 4 进程并发采集 830 条，按 URL 去重后 829 条，耗时 39.3 秒，日志见 logs/crawl.log。\n"
    "步骤5 合规采集与反爬对抗：配置 UA 池、请求间隔 ≥2 秒、失败重试与异常停机，只采公开字段，"
    "未抓取个人隐私信息，符合 robots 协议要求。\n"
    "步骤6 清洗入库与可视化：pandas 清洗去空、按 URL 去重、热度数值化、时间标准化；"
    "批量写入 MySQL（INSERT IGNORE 依赖唯一键去重，MySQL 未启动时降级 SQLite）；"
    "用 pyecharts 输出来源分布、发布趋势、热度 Top10 与标题词云，共 5 张图表。\n"
    "步骤7-8 AI 辅助与打包：逐行理解并改造 AI 辅助生成的代码，补充中文注释，形成《AI 使用日志》；"
    "打包源码、schema.sql、图表与本报告。"
)
replace_para(find_para("请附上具体的操作步骤"), process)
# 在「（此处粘贴过程截图...）」提示段后插入图表与图注
anchor = find_para("（此处粘贴过程截图")
if anchor:
    replace_para(anchor, "过程与成果截图（数据来自本次实际采集的 829 条新闻）：")
    insert_pic_after(anchor, f"{SHOT}/source_distribution.png", 12.5)
    p2 = insert_para_after(anchor, "图1 新闻来源分布：新浪财经 750 条、36氪 50 条、澎湃新闻 29 条，共 829 条，满足 ≥500 条要求。")
    insert_pic_after(p2, f"{SHOT}/publish_trend.png", 13.0)
    p3 = insert_para_after(p2, "图2 发布趋势：数据覆盖 2026-12-24 至 2026-12-28，反映近 5 日新闻发布量变化。")
    insert_pic_after(p3, f"{SHOT}/hot_top10.png", 13.0)
    insert_para_after(p3, "图3 热度 Top10：按阅读/点赞/评论近似值排序，为词云与热点分析提供依据。")

# ============ 7) 五、结果讨论（3 条下划线）============
q1 = ("达到预期目标。单机与分布式爬虫均正常运行，合规采集 829 条（≥500 条），"
      "完成 3 站多来源采集、去重、清洗入库与 5 张可视化图表；"
      "与预期差异在于本机未安装 MySQL/Redis 服务，故以 SQLite 与本地多进程队列降级验证，"
      "核心逻辑与 Redis/MySQL 版本一致，装好服务即可无缝切换")
q2 = ("主要问题：①财联社/澎湃旧接口 404、36氪需 POST、新浪 commentid 非纯数字导致 int() 报错；"
      "②三站时间戳秒/毫秒混用；③Windows spawn 模式下带锁对象不能跨进程传递。"
      "解决方法：先用 curl 实测真实接口并统一字段映射，封装 to_int()/norm_time() 容错，"
      "子进程改为传配置字典各自重建连接、队列改用 Manager().Queue()，逐一复测通过")
q3 = ("改进建议：①引入 jieba 分词提升词云精度，替换当前正则粗分词；"
      "②增加代理 IP 池与请求失败告警，增强长时间稳定采集能力；"
      "③将任务进度持久化到数据库，使断点续爬在程序完全退出后仍可恢复")
for idx, ans in [(52, q1), (54, q2), (56, q3)]:
    # 下划线段按 body 直接子元素索引不固定，用文本匹配更稳
    pass
underscore = [p for p in doc.paragraphs if p.text.strip().startswith("____") and p.text.strip().endswith(("；", "。"))]
for p, ans in zip(underscore, [q1, q2, q3]):
    replace_para(p, ans)

# ============ 8) 六、实训反思与总结 ============
gain = ("掌握了动态网页 AJAX 接口的抓包定位与 JSON 解析方法，理解了基于 Redis 的分布式任务队列、"
        "请求去重与断点续爬原理，实践了 pandas 清洗、MySQL 批量入库与 pyecharts 可视化。"
        "与理论课不同，实践中深刻体会到「接口会改版、数据有脏值」，必须先实测再编码，"
        "并理解了幂等（INSERT IGNORE）与合规限速在工程中的分量。")
reflect = ("做得好的方面：先核对接口再写代码，模块化拆分 config/parsers/spider，"
           "给每段代码补中文注释；遇到 Windows 多进程报错能定位到 spawn 序列化限制并修正。"
           "不足与教训：初期照搬旧接口浪费了时间，词云分词较粗糙；"
           "以后应先写单模块自测（如 parsers.py main），再串全流程。")
quality = ("严格遵守《网络安全法》与 robots 协议，只采公开数据、不碰隐私，请求间隔 ≥2 秒，"
           "主动控制并发进程数与内存占用；养成代码、数据、日志、截图分目录存放的 5S 习惯，"
           "如实记录《AI 使用日志》并对 AI 生成代码逐行理解改造，树立了合规采集与规范留痕的职业意识。")
replace_para(find_para("（通过本次实训，你掌握了哪些新知识"), gain)
replace_para(find_para("（本次实训中做得好的方面"), reflect)
replace_para(find_para("（结合安全规范、质量意识"), quality)

# ============ 9) 七、教师评语与签名：保持空白（教师评定）============

doc.save(DST)
print("报告已生成:", DST)
