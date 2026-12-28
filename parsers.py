# -*- coding: utf-8 -*-
"""
三站动态接口抓取与解析模块
--------------------------------------------------
把「发请求」和「解析 JSON」分开写，便于单独测试每个选择器
（对应工单步骤 3：抓包定位接口 -> 请求取数 -> 解析保存）。
每条新闻统一规整为 7 个字段，与 MySQL 建表字段一一对应。
"""
import time
import json
import datetime
import requests
import config as cfg


def to_int(v):
    """容错转整数：新浪 commentid 可能是 'cj:comos-xxx:0' 这类非数字字符串。"""
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def norm_time(ts):
    """统一时间格式：新浪 ctime 是秒，36氪/澎湃是毫秒，转成 YYYY-MM-DD HH:MM:SS。"""
    try:
        ts = float(ts)
    except (TypeError, ValueError):
        return ""
    # 11 位以上认为是毫秒，除以 1000 转秒
    sec = ts / 1000 if ts > 1e11 else ts
    try:
        return datetime.datetime.fromtimestamp(sec).strftime("%Y-%m-%d %H:%M:%S")
    except (OverflowError, OSError, ValueError):
        return ""


def get_json(url, params=None, data=None, method="GET"):
    """
    带重试、UA 伪装、合规延时的 JSON 请求封装。
    - 每次请求前 sleep(REQUEST_INTERVAL)，保证 >= 2 秒/次
    - 失败自动重试 MAX_RETRY 次，并写采集日志
    """
    for attempt in range(1, cfg.MAX_RETRY + 1):
        time.sleep(cfg.REQUEST_INTERVAL)
        try:
            if method == "POST":
                resp = requests.post(url, json=data, headers=cfg.random_headers(), timeout=cfg.TIMEOUT)
            else:
                resp = requests.get(url, params=params, headers=cfg.random_headers(), timeout=cfg.TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            msg = f"[请求失败] {method} {url} 第{attempt}次: {e}"
            print(msg)
            with open(cfg.LOG_FILE, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
    return None


def fetch_sina_page(page):
    """抓取新浪财经滚动第 page 页，返回统一字段的新闻列表。"""
    params = dict(cfg.SINA_PARAMS, page=page)
    obj = get_json(cfg.SINA_ROLL_URL, params=params)
    if not obj or obj.get("result", {}).get("status", {}).get("code") != 0:
        return []
    items = []
    for it in obj["result"].get("data", []):
        title = (it.get("title") or "").strip()
        url = it.get("url") or ""
        if not title or not url:
            continue
        items.append({
            "title": title,
            "source": (it.get("media_name") or "新浪财经").strip(),
            "pub_time": norm_time(it.get("ctime")),
            "summary": (it.get("intro") or "").strip()[:300],
            "hot": to_int(it.get("commentid")),   # 新浪 commentid 非纯数字，不可直接 int()
            "url": url,
            "site": "新浪财经",
        })
    return items


def fetch_36kr_hot():
    """抓取 36氪热榜（POST + JSON body），返回统一字段列表。"""
    ts = int(time.time() * 1000)
    body = {
        "partner_id": "wap",
        "param": {"siteId": 1, "platformId": 2, "channelId": 0, "pageCallback": "", "lastParam": ""},
        "timestamp": ts,
    }
    obj = get_json(cfg.KRS_HOT_URL, data=body, method="POST")
    if not obj or obj.get("code") != 0:
        return []
    items = []
    for row in obj.get("data", {}).get("hotRankList", []):
        tm = row.get("templateMaterial", {})
        title = (tm.get("widgetTitle") or "").strip()
        if not title:
            continue
        # 热度口径：阅读数 + 点赞数（在报告里说明统计口径）
        hot = int(tm.get("statRead") or 0) + int(tm.get("statPraise") or 0)
        items.append({
            "title": title,
            "source": (tm.get("authorName") or "36氪").strip(),
            "pub_time": norm_time(tm.get("publishTime")),
            "summary": title,                       # 热榜接口无正文摘要，用标题占位
            "hot": hot,
            "url": "https://36kr.com/p/" + str(row.get("itemId", "")),
            "site": "36氪",
        })
    return items


def fetch_thepaper_hot():
    """抓取澎湃新闻热点 + 编辑精选（GET），返回统一字段列表。"""
    obj = get_json(cfg.THEPAPER_SIDEBAR_URL)
    if not obj or obj.get("resultCode") != 1:
        return []
    data = obj.get("data", {})
    items = []
    for group in ("hotNews", "editorHandpicked"):
        for it in data.get(group, []):
            title = (it.get("name") or "").strip()
            if not title:
                continue
            cont_id = it.get("contId", "")
            # 热度口径：点赞数 + 互动数
            hot = int(it.get("praiseTimes") or 0) + int(it.get("interactionNum") or 0)
            items.append({
                "title": title,
                "source": "澎湃新闻",
                "pub_time": norm_time(it.get("pubTimeLong")),
                "summary": title,                   # 侧栏接口无摘要，用标题占位
                "hot": hot,
                "url": f"https://www.thepaper.cn/newsDetail_forward_{cont_id}",
                "site": "澎湃新闻",
            })
    return items


if __name__ == "__main__":
    # 单模块自测：各抓一次，打印条数与首条标题
    print("新浪财经第1页:", len(fetch_sina_page(1)))
    print("36氪热榜:", len(fetch_36kr_hot()))
    print("澎湃热点:", len(fetch_thepaper_hot()))
