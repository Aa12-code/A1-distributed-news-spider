# -*- coding: utf-8 -*-
"""
分布式爬虫（工单步骤 4）
--------------------------------------------------
基于 Redis 任务队列重构为多进程爬虫，实现：
  1) 任务队列：Redis List，lpush 任务 / rpop 消费
  2) 请求去重：Redis Set（sadd 返回 1 才算新任务）
  3) 断点续爬：已完成任务记录在 Redis Set，重启跳过
  4) 采集日志：每条任务写入 crawl.log

降级模式：若本机未启动 Redis 服务，自动退回「本地队列 + 多进程」，
保证无 Redis 时也能演示分布式架构并跑出 >= 500 条数据；
装好 Redis 后无需改代码即走真正的 Redis 队列。

注意(Windows spawn)：子进程不传 Redis 连接对象/普通 Queue（含锁不可 pickle），
只传可序列化的配置字典，由子进程各自重建连接；队列统一用 Manager().Queue()。
运行：python distributed_spider.py [--workers 4]
"""
import os
import sys
import json
import time
import argparse
import multiprocessing as mp
import config as cfg
import parsers


def build_tasks():
    """把采集工作拆成独立任务：新浪按页拆分，36氪/澎湃各 1 个任务。"""
    tasks = [("sina", page) for page in range(1, cfg.SINA_MAX_PAGE + 1)]
    tasks.append(("36kr", 0))
    tasks.append(("thepaper", 0))
    return tasks


def task_key(task):
    """任务唯一键，用于去重与断点续爬。"""
    return f"{task[0]}:{task[1]}"


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] [PID={os.getpid()}] {msg}"
    print(line, flush=True)
    with open(cfg.LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def fetch_by_task(task):
    """按任务类型调用对应解析函数。"""
    site, page = task
    if site == "sina":
        return parsers.fetch_sina_page(page)
    if site == "36kr":
        return parsers.fetch_36kr_hot()
    if site == "thepaper":
        return parsers.fetch_thepaper_hot()
    return []


# ============ Redis 后端 ============
def redis_init(tasks):
    """连接 Redis，把未完成的去重任务推入队列；仅用于探测可用性。"""
    import redis
    r = redis.Redis(**cfg.REDIS_CONFIG, decode_responses=True)
    r.ping()
    pushed = 0
    for t in tasks:
        key = task_key(t)
        if r.sadd(cfg.REDIS_SEEN_KEY, key) == 1 and not r.sismember(cfg.REDIS_DONE_KEY, key):
            r.lpush(cfg.REDIS_QUEUE_KEY, json.dumps(t))
            pushed += 1
    log(f"[Redis] 任务队列初始化完成，待处理 {pushed} 个任务")
    return r


def redis_worker(redis_conf, out_queue):
    """Redis 消费进程：自己建连接 -> rpop 取任务 -> 抓取 -> 标记完成。"""
    import redis
    r = redis.Redis(**redis_conf, decode_responses=True)
    while True:
        raw = r.rpop(cfg.REDIS_QUEUE_KEY)
        if raw is None:
            break
        task = json.loads(raw)
        key = task_key(task)
        log(f"[消费任务] {key}")
        rows = fetch_by_task(task)
        r.sadd(cfg.REDIS_DONE_KEY, key)         # 断点续爬标记
        out_queue.put(rows)
        log(f"[完成任务] {key} -> {len(rows)} 条")


# ============ 本地降级后端（无 Redis 时）============
def local_worker(task_queue, out_queue):
    """本地队列消费进程：接口与 redis_worker 一致，便于对比讲解。"""
    while True:
        try:
            task = task_queue.get_nowait()
        except Exception:
            break
        key = task_key(task)
        log(f"[消费任务] {key}")
        rows = fetch_by_task(task)
        out_queue.put(rows)
        log(f"[完成任务] {key} -> {len(rows)} 条")


def run(workers=4):
    t0 = time.time()
    tasks = build_tasks()
    manager = mp.Manager()
    out_queue = manager.Queue()

    # 尝试 Redis，失败则降级本地队列
    try:
        redis_init(tasks)
        backend = "Redis"
        task_queue = None
    except Exception as e:
        log(f"[降级] Redis 不可用({e})，改用本地多进程队列")
        backend = "本地队列"
        task_queue = manager.Queue()
        for t in tasks:
            task_queue.put(t)

    if backend == "Redis":
        procs = [mp.Process(target=redis_worker, args=(cfg.REDIS_CONFIG, out_queue)) for _ in range(workers)]
    else:
        procs = [mp.Process(target=local_worker, args=(task_queue, out_queue)) for _ in range(workers)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()

    # 汇总所有进程采集结果，按 url 去重
    all_rows = []
    while not out_queue.empty():
        all_rows.extend(out_queue.get())
    seen = set()
    unique = []
    for row in all_rows:
        u = row.get("url") or row.get("title")
        if u and u not in seen:
            seen.add(u)
            unique.append(row)

    json_path = f"{cfg.DATA_DIR}/distributed_news.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(unique, f, ensure_ascii=False, indent=2)
    log(f"[完成] 后端={backend}, 进程数={workers}, 原始 {len(all_rows)} 条 -> 去重 {len(unique)} 条, 耗时 {time.time()-t0:.1f}s")
    log(f"[保存] {json_path}")
    return unique


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4, help="并发进程数")
    args = ap.parse_args()
    run(args.workers)
