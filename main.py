#!/usr/bin/env python3
"""微博评论爬虫 + 数据分析 — 入口脚本
    Author: 罗明珠
    Create_Time:2026.5.19
    编写程序：爬取微博XXX话题中用户昵称、头像、发布地址、
    发布时间、评论文本数据，并进行数据存储。
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from weibo_crawler.crawler import run as run_crawler
from weibo_crawler.analyzer import analyze

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
CSV_PATH = os.path.join(OUTPUT_DIR, "weibo_comments.csv")


def main():
    print("\n" + "=" * 60)
    print("  微博评论爬虫 & 分析工具")
    print("  目标：爬取微博评论，输出用户统计图 + 词云")
    print("=" * 60)

    # ---- 交互式输入 URL ----
    print("\n请输入目标微博链接：")
    print("  示例: https://weibo.com/1234567890/AbCdEfGhIj")
    url = input("\nURL: ").strip()

    if not url:
        print("[ERROR] 未输入 URL，退出。")
        sys.exit(1)

    # ---- Step 1: 爬取 ----
    results = run_crawler(url)

    if not results:
        print("\n没有爬到数据，请检查 Cookie 是否有效、链接是否正确。")
        sys.exit(1)

    # ---- Step 2: 分析 ----
    print("\n是否立即进行数据分析？")
    print("  [Y] 是")
    print("  [N] 否，仅爬取")
    choice = input("\n请输入 (Y/N，默认 Y): ").strip().upper()

    if choice in ("", "Y", "YES"):
        analyze(CSV_PATH)
    else:
        print(f"\n数据已保存至 {CSV_PATH}，可稍后手动分析。")

    print("\n" + "=" * 60)
    print("  全部完成！")
    print(f"  输出目录: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
