# 微博评论爬虫 & 数据分析

爬取指定微博下的评论，进行用户数据统计分析并输出图表，对评论文本进行分词后生成词云。

## 功能

| 模块 | 说明 |
|------|------|
| 微博评论爬取 | 最多 600 条一级评论，含昵称、头像、地址、时间、文本 |
| 数据持久化 | 自动保存为 `output/weibo_comments.csv` |
| 用户发言排行 | Top 20 柱状图 |
| 发布地址分布 | 饼图 |
| 时间趋势分析 | 按小时分布 + 按天趋势 |
| 评论文本词云 | jieba 分词 + WordCloud |

## 环境要求

- Python 3.8+
- 依赖见 `requirements.txt`

## 快速开始

### 1. 创建虚拟环境并安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# Linux / macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制json文件
cp weibo_cookie_example.json weibo_cookie.json
```

### 2. 配置 Cookie

登录网页版 [weibo.com](https://weibo.com)，按 `F12` 打开开发者工具：

1. 切换到 **Network（网络）** 标签
2. 刷新页面，点击任意一个请求
3. 在 **Request Headers** 中找到 `Cookie`、`User-Agent`、`X-XSRF-TOKEN`
4. 将它们填入项目根目录下的 `weibo_cookie.json` 文件：

```json
{
    "Cookie": "你的完整Cookie字符串",
    "User-Agent": "你的浏览器User-Agent",
    "X-XSRF-TOKEN": "你的XSRF-TOKEN值",
    "X-Requested-With": "你的X-Requested-With"
}
```

### 3. 运行

```bash
python main.py
```

终端会提示输入微博链接，例如：

```
请输入目标微博链接：
  示例: https://weibo.com/1234567890/AbCdEfGhIj

URL: https://weibo.com/6593199887/PjoY682IF
```

爬取完成后会询问是否立即进行数据分析，输入 `Y` 即可生成全部图表。

### 4. 输出

所有文件在 `output/` 目录下：

```
output/
├── weibo_comments.csv        # 爬取的评论数据
├── chart_nickname_top20.png  # 用户发言排行
├── chart_location_dist.png   # 地址分布饼图
├── chart_time_trend.png      # 时间趋势图
└── wordcloud.png             # 词云图
```

## 注意事项

- **Cookie 有效期**：微博 Cookie 通常有效期较长，但如果爬取失败提示需要登录，需重新获取 Cookie 并更新 `weibo_cookie.json`。
- **请求频率**：爬虫内置随机延时（每 100 条休息 3-6 秒），避免被封 IP。
- **字体问题**：如中文图表出现方框乱码，请安装中文字体，例如 Ubuntu 下运行：
  ```bash
  sudo apt install fonts-wqy-microhei
  ```
- **爬取上限**：默认最多爬取 600 条一级评论，如需修改请编辑 `weibo_crawler/crawler.py` 中的 `MAX_COUNT` 变量。
- **中断恢复**：爬取过程中可按 `Ctrl+C` 中断，已爬取的评论会保存到 CSV。

## 项目结构

```
crawler/
├── main.py                   # 入口脚本（终端交互）
├── weibo_cookie.json         # 认证信息（需自行填写）
├── requirements.txt          # Python 依赖
├── README.md                 # 本文档
├── output/                   # 输出目录（自动生成）
└── weibo_crawler/            # 核心包
    ├── __init__.py
    ├── utils.py              # 工具函数（URL解析、请求头）
    ├── crawler.py            # 爬虫核心逻辑
    └── analyzer.py           # 数据分析 & 可视化
```
