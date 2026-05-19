"""数据分析 & 可视化 —— 用户统计图 + 词云"""

import csv
import os
import re
from collections import Counter

import matplotlib
matplotlib.use("Agg")  # 非交互后端，避免 GUI 依赖
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from wordcloud import WordCloud
import jieba

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")

# 中文字体设置 —— 优先使用 WenQuanYi Micro Hei（中英文完整），其次 Droid Sans Fallback
_CJK_FONT_PATH = os.path.expanduser("~/.fonts/wqy-microhei.ttc")
_CJK_FALLBACK_PATH = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"

if os.path.exists(_CJK_FONT_PATH):
    fm.fontManager.addfont(_CJK_FONT_PATH)
    _cjk_name = fm.FontProperties(fname=_CJK_FONT_PATH).get_name()
    plt.rcParams["font.sans-serif"] = [_cjk_name, "DejaVu Sans"]
elif os.path.exists(_CJK_FALLBACK_PATH):
    fm.fontManager.addfont(_CJK_FALLBACK_PATH)
    _cjk_name = fm.FontProperties(fname=_CJK_FALLBACK_PATH).get_name()
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", _cjk_name]
else:
    _cjk_name = None
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "SimHei", "WenQuanYi Micro Hei",
                                       "Noto Sans CJK SC", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False


def load_data(csv_path):
    """从 CSV 加载数据"""
    rows = []
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def clean_text(text):
    """清洗一条文本：去 URL、去 @、去话题、去表情"""
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"@\S+", "", text)
    text = re.sub(r"#\S+#", "", text)
    text = re.sub(r"\[.*?\]", "", text)          # [表情]
    text = re.sub(r"\s+", "", text)              # 空白
    return text.strip()


# ---------- 用户数据统计图 ----------

def plot_nickname_top20(data, save_dir):
    """昵称出现频次 Top 20（用户发言数排行）"""
    names = [d["nickname"] for d in data if d["nickname"]]
    counter = Counter(names).most_common(20)

    labels, values = zip(*counter) if counter else ([], [])
    labels = [l if len(l) <= 8 else l[:7] + "…" for l in labels]

    plt.figure(figsize=(12, 6))
    plt.bar(range(len(labels)), values, color="steelblue")
    plt.xticks(range(len(labels)), labels, rotation=45, ha="right", fontsize=9)
    plt.title("评论用户发言次数 Top 20", fontsize=16, fontweight="bold")
    plt.xlabel("用户昵称")
    plt.ylabel("发言次数")
    plt.tight_layout()
    path = os.path.join(save_dir, "chart_nickname_top20.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  >> 用户发言排行图: {path}")
    return counter


def plot_location_distribution(data, save_dir):
    """发布地址分布"""
    locs = [d["location"] for d in data if d["location"] and d["location"] != "未知"]
    counter = Counter(locs).most_common(15)

    if not counter:
        print("  >> 发布地址数据不足，跳过")
        return []

    labels, values = zip(*counter)
    colors = plt.cm.Set3(range(len(labels)))

    plt.figure(figsize=(10, 10))
    wedges, texts, autotexts = plt.pie(
        values, labels=labels, autopct="%1.1f%%",
        colors=colors, startangle=90, pctdistance=0.85
    )
    for t in autotexts:
        t.set_fontsize(8)
    plt.title("评论发布地址分布", fontsize=16, fontweight="bold")
    plt.tight_layout()
    path = os.path.join(save_dir, "chart_location_dist.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  >> 地址分布图: {path}")
    return counter


def plot_time_trend(data, save_dir):
    """发布时间趋势（按小时 / 按天）"""
    times = []
    for d in data:
        t = d.get("time", "")
        if t:
            times.append(t)

    if not times:
        print("  >> 时间数据不足，跳过")
        return

    # 解析时间
    from datetime import datetime
    hours = []
    dates = []
    for t in times:
        try:
            dt = datetime.strptime(t, "%a %b %d %H:%M:%S +0800 %Y")
            hours.append(dt.hour)
            dates.append(dt.strftime("%m-%d"))
        except Exception:
            try:
                dt = datetime.strptime(t, "%Y-%m-%d %H:%M:%S")
                hours.append(dt.hour)
                dates.append(dt.strftime("%m-%d"))
            except Exception:
                pass

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # 按小时分布
    if hours:
        hour_counter = Counter(hours)
        h_labels = sorted(hour_counter.keys())
        h_values = [hour_counter[h] for h in h_labels]
        ax1.bar(h_labels, h_values, color="coral", width=0.8)
        ax1.set_title("评论发布时间（小时）分布", fontsize=14, fontweight="bold")
        ax1.set_xlabel("小时")
        ax1.set_ylabel("评论数")
        ax1.set_xticks(range(0, 24, 2))

    # 按天分布
    if dates:
        date_counter = Counter(dates)
        d_sorted = sorted(date_counter.items())
        d_labels, d_values = zip(*d_sorted)
        ax2.plot(d_labels, d_values, marker="o", color="steelblue", linewidth=2)
        ax2.set_title("评论发布时间（按天）趋势", fontsize=14, fontweight="bold")
        ax2.set_xlabel("日期")
        ax2.set_ylabel("评论数")
        ax2.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    path = os.path.join(save_dir, "chart_time_trend.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  >> 时间趋势图: {path}")


# ---------- 词云 ----------

STOPWORDS = set([
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一",
    "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着",
    "没有", "看", "好", "自己", "这", "他", "她", "它", "们", "那", "些",
    "所以", "因为", "但是", "可以", "还是", "这个", "那个", "什么", "怎么",
    "如果", "虽然", "而且", "已经", "之后", "然后", "吧", "啊", "呢", "哦",
    "嗯", "哈", "呀", "吗", "觉得", "知道", "应该", "可能", "真的", "没",
    "被", "让", "把", "从", "与", "或", "过", "还", "又", "再", "更",
    "太", "非常", "比较", "最", "特别", "大家", "我们", "他们", "她们",
    "评论", "回复", "转发", "点赞", "微博", "图片", "视频", "网页", "链接",
    "网页链接", "查看", "展开", "全文", "转发微博",
])


def preprocess_text(data):
    """对评论文本做分词清洗，返回词频 Counter"""
    all_words = []
    for d in data:
        text = clean_text(d.get("text", ""))
        if not text or len(text) < 2:
            continue
        words = jieba.lcut(text)
        all_words.extend(w for w in words if len(w) >= 2 and w not in STOPWORDS)
    return Counter(all_words)


def generate_wordcloud(word_counter, save_dir):
    """生成词云图"""
    if not word_counter:
        print("  >> 词频数据为空，跳过词云")
        return

    # 选择一个可用的中文字体作为词云字体
    font_for_wc = None
    for fp in (_CJK_FONT_PATH, _CJK_FALLBACK_PATH):
        if os.path.exists(fp):
            font_for_wc = fp
            break

    wc = WordCloud(
        width=1200,
        height=800,
        background_color="white",
        font_path=font_for_wc,
        max_words=200,
        collocations=False,
        scale=2,
    ).generate_from_frequencies(word_counter)

    plt.figure(figsize=(12, 8))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.title("微博评论词云", fontsize=20, fontweight="bold", pad=20)
    plt.tight_layout()
    path = os.path.join(save_dir, "wordcloud.png")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  >> 词云图: {path}")


# ---------- 主入口 ----------

def analyze(csv_path):
    """执行全部分析：用户统计图 + 词云"""
    print("\n" + "=" * 60)
    print("  数据分析 & 可视化")
    print("=" * 60)

    if not os.path.exists(csv_path):
        print(f"  [ERROR] 找不到 CSV 文件: {csv_path}")
        return

    data = load_data(csv_path)
    print(f"\n  共加载 {len(data)} 条评论数据")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. 用户数据统计图
    print("\n--- 用户数据统计 ---")
    plot_nickname_top20(data, OUTPUT_DIR)
    plot_location_distribution(data, OUTPUT_DIR)
    plot_time_trend(data, OUTPUT_DIR)

    # 2. 词云
    print("\n--- 评论文本分析 ---")
    print("  正在分词 ...")
    word_counter = preprocess_text(data)
    print(f"  共提取 {len(word_counter)} 个不重复词")
    generate_wordcloud(word_counter, OUTPUT_DIR)

    print("\n" + "=" * 60)
    print(f"  分析完成！所有图表保存在: {OUTPUT_DIR}")
    print("=" * 60)
