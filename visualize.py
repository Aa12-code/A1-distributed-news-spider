# -*- coding: utf-8 -*-
"""
可视化图表（工单步骤 6）
--------------------------------------------------
用 pyecharts 输出：来源分布、发布趋势、热度 Top10、标题词云。
生成 HTML 文件（可交互），并可选用 snapshot 导出 PNG 截图放进报告。
运行：python visualize.py
"""
import os
import re
import pandas as pd
from pyecharts.charts import Bar, Line, WordCloud, Pie
from pyecharts import options as opts
from pyecharts.globals import ThemeType
import config as cfg

# 中文停用词：词云统计时剔除，避免高频无意义词刷屏
STOP = set("的 了 在 是 和 与 及 对 为 将 把 被 从 到 中 上 下 后 前 一个 我们 你们 他们 这 那 有 不 也 都 就 而 并 或 等 更 最 已 于 其 之 以".split())


def load_clean():
    p = f"{cfg.DATA_DIR}/news_clean.csv"
    return pd.read_csv(p)


def chart_source(df):
    """来源分布：柱状图 + 饼图，对应工单『来源分布』图表。"""
    c = df["site"].value_counts()
    bar = (Bar(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="800px", height="420px"))
           .add_xaxis(c.index.tolist())
           .add_yaxis("新闻条数", c.values.tolist())
           .set_global_opts(title_opts=opts.TitleOpts(title="新闻来源分布"),
                            yaxis_opts=opts.AxisOpts(name="条数")))
    bar.render(f"{cfg.CHART_DIR}/source_distribution.html")
    pie = (Pie(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="800px", height="420px"))
           .add("", [list(z) for z in zip(c.index.tolist(), c.values.tolist())])
           .set_global_opts(title_opts=opts.TitleOpts(title="来源占比"))
           .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)")))
    pie.render(f"{cfg.CHART_DIR}/source_ratio.html")


def chart_trend(df):
    """发布趋势：按日期统计发布量，对应工单『发布趋势』图表。"""
    d = df.dropna(subset=["pub_time"]).copy()
    d["day"] = pd.to_datetime(d["pub_time"], errors="coerce").dt.strftime("%Y-%m-%d")
    c = d["day"].value_counts().sort_index()
    line = (Line(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="900px", height="420px"))
            .add_xaxis(c.index.tolist())
            .add_yaxis("发布量", c.values.tolist(), is_smooth=True)
            .set_global_opts(title_opts=opts.TitleOpts(title="新闻发布趋势"),
                             xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=30))))
    line.render(f"{cfg.CHART_DIR}/publish_trend.html")


def chart_hot(df):
    """热度 Top10：按热度排序取前 10 条。"""
    top = df.sort_values("hot", ascending=False).head(10)
    labels = [str(t)[:28] for t in top["title"]][::-1]      # 反转使热度最高的在最上方
    values = [int(h) for h in top["hot"]][::-1]
    bar = (Bar(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="900px", height="480px"))
           .add_xaxis(labels)
           .add_yaxis("热度", values)
           .reversal_axis()
           .set_global_opts(title_opts=opts.TitleOpts(title="热度 Top10 新闻")))
    bar.render(f"{cfg.CHART_DIR}/hot_top10.html")


def chart_wordcloud(df):
    """标题词云：简单中文分词（正则切 2~4 字词），对应工单『词云』。"""
    text = " ".join(df["title"].astype(str))
    # 用正则切出 2~4 字连续汉字片段作为关键词，教学场景足够演示
    words = re.findall(r"[\u4e00-\u9fff]{2,4}", text)
    freq = {}
    for w in words:
        if w in STOP:
            continue
        freq[w] = freq.get(w, 0) + 1
    top = sorted(freq.items(), key=lambda x: -x[1])[:120]
    wc = (WordCloud(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="800px", height="500px"))
          .add("", top, word_size_range=[14, 48])
          .set_global_opts(title_opts=opts.TitleOpts(title="新闻标题词云")))
    wc.render(f"{cfg.CHART_DIR}/wordcloud.html")


def run():
    df = load_clean()
    chart_source(df)
    chart_trend(df)
    chart_hot(df)
    chart_wordcloud(df)
    print(f"[可视化] 已生成 5 张图表到 {cfg.CHART_DIR}")


if __name__ == "__main__":
    run()
