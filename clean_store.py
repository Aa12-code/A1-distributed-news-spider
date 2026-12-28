# -*- coding: utf-8 -*-
"""
数据清洗 + 批量入库（工单步骤 6）
--------------------------------------------------
1) pandas 清洗：去空、去重复标题/URL、时间规整、热度数值化
2) 批量写入 MySQL：pymysql + executemany + INSERT IGNORE（唯一键去重）
3) 降级模式：MySQL 未启动时落 SQLite，保证本机即可跑通并出图
运行：python clean_store.py
"""
import os
import json
import sqlite3
import pandas as pd
import config as cfg

FIELDS = ["title", "source", "pub_time", "summary", "hot", "url", "site"]


def load_raw():
    """优先读取分布式采集结果，不存在则读单机结果。"""
    for name in ("distributed_news.json", "raw_news.json"):
        p = f"{cfg.DATA_DIR}/{name}"
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError("请先运行 single_spider.py 或 distributed_spider.py")


def clean(rows):
    """清洗规则：去空标题、按 URL/标题去重、热度转整数、时间标准化。"""
    df = pd.DataFrame(rows, columns=FIELDS)
    n0 = len(df)
    df = df.dropna(subset=["title"])
    df = df[df["title"].astype(str).str.strip() != ""]
    df["hot"] = pd.to_numeric(df["hot"], errors="coerce").fillna(0).astype(int)
    df["pub_time"] = pd.to_datetime(df["pub_time"], errors="coerce")
    # 按 url 去重（没有 url 时按 title），保留首条
    key = df["url"].where(df["url"].astype(str).str.len() > 0, df["title"])
    df = df.assign(_key=key).drop_duplicates(subset=["_key"]).drop(columns=["_key"])
    df = df.reset_index(drop=True)
    print(f"[清洗] {n0} 条 -> {len(df)} 条（去除空值/重复 {n0-len(df)} 条）")
    return df


def to_mysql(df):
    """批量写入 MySQL，INSERT IGNORE 依赖 uk_url 唯一索引去重。"""
    import pymysql
    conn = pymysql.connect(**cfg.MYSQL_CONFIG)
    sql = """INSERT IGNORE INTO news_articles
             (title, source, pub_time, summary, hot, url, site)
             VALUES (%s,%s,%s,%s,%s,%s,%s)"""
    data = [
        (r.title, r.source, None if pd.isna(r.pub_time) else r.pub_time.strftime("%Y-%m-%d %H:%M:%S"),
         r.summary, int(r.hot), r.url, r.site)
        for r in df.itertuples(index=False)
    ]
    with conn.cursor() as cur:
        cur.executemany(sql, data)
        inserted = cur.rowcount
    conn.commit()
    conn.close()
    print(f"[MySQL] 批量入库 {inserted} 条（唯一键自动去重）")
    return inserted


def to_sqlite(df):
    """降级：写入本地 SQLite，便于无 MySQL 时验证与出图。"""
    db = f"{cfg.DATA_DIR}/news_spider.db"
    conn = sqlite3.connect(db)
    df_out = df.copy()
    df_out["pub_time"] = df_out["pub_time"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df_out.to_sql("news_articles", conn, if_exists="replace", index=False)
    conn.close()
    print(f"[SQLite 降级] 写入 {db}，共 {len(df_out)} 条")
    return len(df_out)


def run():
    rows = load_raw()
    df = clean(rows)
    csv_path = f"{cfg.DATA_DIR}/news_clean.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"[保存] 清洗后 CSV: {csv_path}")
    try:
        to_mysql(df)
    except Exception as e:
        print(f"[降级] MySQL 不可用({e})，改用 SQLite 存储")
        to_sqlite(df)
    return df


if __name__ == "__main__":
    run()
