# -*- coding: utf-8 -*-
"""
单机爬虫（工单步骤 3）
--------------------------------------------------
串行抓取三站动态接口，解析后保存为本地 JSON / CSV。
运行：python single_spider.py
"""
import json
import csv
import time
import config as cfg
import parsers

FIELDS = ["title", "source", "pub_time", "summary", "hot", "url", "site"]


def save_json_csv(rows):
    """把采集结果同时保存为 JSON 和 CSV，便于后续 pandas 清洗与报告留痕。"""
    json_path = f"{cfg.DATA_DIR}/raw_news.json"
    csv_path = f"{cfg.DATA_DIR}/raw_news.csv"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"[保存] JSON: {json_path}  CSV: {csv_path}  共 {len(rows)} 条")
    return json_path, csv_path


def run():
    t0 = time.time()
    rows = []
    # 1) 新浪财经翻页：主力数据源，保证采集量 >= 500
    for page in range(1, cfg.SINA_MAX_PAGE + 1):
        batch = parsers.fetch_sina_page(page)
        print(f"[新浪财经] 第 {page:2d} 页 -> {len(batch)} 条")
        if not batch:                 # 空页说明到末页，终止翻页
            break
        rows.extend(batch)
        if len(rows) >= cfg.TARGET_COUNT + 100:   # 已足够多，留余量给去重
            break

    # 2) 36氪热榜 + 3) 澎湃热点：补充多来源与热度字段
    kr = parsers.fetch_36kr_hot()
    print(f"[36氪热榜] -> {len(kr)} 条")
    tp = parsers.fetch_thepaper_hot()
    print(f"[澎湃热点] -> {len(tp)} 条")
    rows.extend(kr)
    rows.extend(tp)

    save_json_csv(rows)
    print(f"[完成] 单机采集共 {len(rows)} 条，耗时 {time.time()-t0:.1f} 秒")


if __name__ == "__main__":
    run()
