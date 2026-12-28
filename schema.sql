-- ============================================================
-- 实训 A1：分布式爬取动态新闻数据 —— MySQL 建库建表脚本
-- 字段对照工单：标题、来源、时间、正文摘要、热度
-- 执行方式：mysql -u root -p < schema.sql  或在 Navicat 中运行
-- ============================================================
CREATE DATABASE IF NOT EXISTS news_spider DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE news_spider;

DROP TABLE IF EXISTS news_articles;
CREATE TABLE news_articles (
    id        BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键',
    title     VARCHAR(500) NOT NULL             COMMENT '新闻标题',
    source    VARCHAR(100) DEFAULT ''           COMMENT '来源/媒体/作者',
    pub_time  DATETIME     DEFAULT NULL         COMMENT '发布时间(统一格式)',
    summary   TEXT                              COMMENT '正文摘要',
    hot       INT          DEFAULT 0            COMMENT '热度(阅读/点赞/评论近似值)',
    url       VARCHAR(1000) NOT NULL            COMMENT '原文链接',
    site      VARCHAR(50)  DEFAULT ''           COMMENT '采集站点',
    crawl_time DATETIME    DEFAULT CURRENT_TIMESTAMP COMMENT '采集时间',
    UNIQUE KEY uk_url (url(255))                COMMENT '按URL去重，配合 INSERT IGNORE'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='动态新闻采集结果表';
