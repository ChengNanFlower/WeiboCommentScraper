"""工具函数：Cookie 加载、URL 解析、请求头构造"""

import json
import os
import re
import time
import random
import requests


def get_header():
    """从 weibo_cookie.json 读取认证信息，构造请求头"""
    cookie_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "weibo_cookie.json")
    if not os.path.exists(cookie_path):
        raise FileNotFoundError(
            f"未找到 {cookie_path}。请按 README 中的说明创建该文件。"
        )

    with open(cookie_path, "r", encoding="utf-8") as f:
        header = json.load(f)

    header["Referer"] = "https://weibo.com/"
    return header


def parse_url(url):
    """从微博短链接中提取 uid 和 mid"""
    if not url.startswith("http"):
        raise ValueError("URL 必须以 http 开头")

    response = requests.get(url, headers=get_header(), allow_redirects=True, timeout=30)
    final_url = response.url

    # 尝试从最终 URL 中提取 uid 和 mid
    # 典型格式：https://weibo.com/{uid}/{mid}
    pattern = r"weibo\.com/(\d+)/(\w+)"
    match = re.search(pattern, final_url)
    if match:
        uid, mid = match.group(1), match.group(2)
        return uid, mid

    # 备选：从路由历史中提取
    pattern2 = r"/detail/(\w+)"
    match2 = re.search(pattern2, final_url)
    if match2:
        mid = match2.group(1)
        # 尝试从 HTML 内容中提取 uid
        text = response.text
        uid_match = re.search(r'"id":(\d+).*?"screen_name"', text)
        if uid_match:
            return uid_match.group(1), mid

    raise ValueError(f"无法从 URL 中提取 uid 和 mid: {final_url}")


def random_sleep(min_sec=0.5, max_sec=1.5):
    """随机休眠，降低请求频率"""
    time.sleep(random.uniform(min_sec, max_sec))
