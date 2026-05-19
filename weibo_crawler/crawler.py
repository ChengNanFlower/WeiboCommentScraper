"""微博评论爬虫 —— 按作业要求爬取昵称、头像、地址、时间、评论文本"""

import csv
import os
import sys
from datetime import datetime

import requests

from .utils import get_header, parse_url, random_sleep

# ---------- 全局状态 ----------
COUNT = 0                  # 已爬取条数
MAX_COUNT = 600            # 最多爬 600 条
RESULTS = []               # 内存中保存结果，供分析模块使用

# 输出目录
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")

# 评论 API
API_URL = (
    "https://weibo.com/ajax/statuses/buildComments"
    "?is_reload=1&id={mid}&is_show_bulletin=2&is_mix=0"
    "&count=20&uid={uid}&fetch_level=0&max_id={max_id}&flow=0"
)


def extract_comment(data):
    """从 API 返回的单条评论 json 中提取所需字段"""
    user = data.get("user", {})

    screen_name = user.get("screen_name", "")                 # 昵称
    profile_image_url = user.get("profile_image_url", "")     # 头像
    created_at = data.get("created_at", "")                   # 发布时间
    text_raw = data.get("text_raw", "")                       # 评论文本（纯文本）

    # 发布地址：优先取 source，备选取 location 或 region_name
    source = data.get("source", "")
    if not source:
        geo = user.get("location", "")
        source = geo if geo else "未知"

    return {
        "nickname": screen_name,
        "avatar": profile_image_url,
        "location": source,
        "time": created_at,
        "text": text_raw,
    }


def fetch_comments(uid, mid, max_id=0):
    """调用微博 API，返回 (comment_list, next_max_id)"""
    url = API_URL.format(mid=mid, uid=uid, max_id=max_id)
    header = get_header()

    try:
        resp = requests.get(url, headers=header, timeout=30)
        data = resp.json()
    except Exception as e:
        print(f"  [ERROR] API 请求失败: {e}")
        return [], 0

    if data.get("ok") != 1:
        print(f"  [WARN] API 返回异常: {data}")
        return [], 0

    comments = data.get("data", [])
    next_max_id = data.get("max_id", 0)
    return comments, next_max_id


def get_information(uid, mid, max_id=0):
    """递归爬取评论（只爬一级评论，带 600 条上限）"""
    global COUNT

    if COUNT >= MAX_COUNT:
        return

    print(f"  >> 正在请求 max_id={max_id} ... 当前已爬 {COUNT} 条")

    comments, next_max_id = fetch_comments(uid, mid, max_id)

    if not comments:
        print("  -- 无更多数据，结束爬取")
        return

    for item in comments:
        if COUNT >= MAX_COUNT:
            break

        info = extract_comment(item)
        RESULTS.append(info)

        COUNT += 1
        print(f"  [{COUNT}] {info['nickname']:12s} | {info['location']:10s} | {info['text'][:30]}...")

        # 每 100 条休息 3-6 秒
        if COUNT % 100 == 0:
            print(f"  == 已爬 {COUNT} 条，暂停 5 秒 ==")
            random_sleep(3, 6)
        else:
            random_sleep(0.3, 0.8)

    # 继续翻页
    if COUNT < MAX_COUNT and next_max_id and next_max_id != 0:
        get_information(uid, mid, next_max_id)


def save_to_csv():
    """将 RESULTS 写入 CSV"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, "weibo_comments.csv")

    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["nickname", "avatar", "location", "time", "text"])
        writer.writeheader()
        writer.writerows(RESULTS)

    print(f"\n  >> CSV 已保存至: {filepath}")
    return filepath


def run(url):
    """主入口：给定微博链接，执行完整爬取流程"""
    global COUNT, RESULTS
    COUNT = 0
    RESULTS = []

    print("=" * 60)
    print("  微博评论爬虫")
    print("=" * 60)

    # 1. 解析 URL
    print("\n[1/3] 解析微博链接...")
    try:
        uid, mid = parse_url(url)
        print(f"  uid={uid}  mid={mid}")
    except Exception as e:
        print(f"  [ERROR] 链接解析失败: {e}")
        print("  请确认链接格式正确，且 weibo_cookie.json 已正确配置。")
        sys.exit(1)

    # 2. 爬取评论
    print("\n[2/3] 开始爬取评论（最多 600 条）...")
    try:
        get_information(uid, mid)
    except KeyboardInterrupt:
        print("\n  -- 用户中断，保存当前数据 --")
    except Exception as e:
        print(f"\n  [ERROR] 爬取出错: {e}")
        import traceback
        traceback.print_exc()

    # 3. 保存 CSV
    print(f"\n[3/3] 共爬取 {COUNT} 条评论，写入 CSV ...")
    csv_path = save_to_csv() if RESULTS else None

    print("\n" + "=" * 60)
    print(f"  爬取完成！共 {COUNT} 条评论")
    if csv_path:
        print(f"  CSV: {csv_path}")
    print("=" * 60)

    return RESULTS
