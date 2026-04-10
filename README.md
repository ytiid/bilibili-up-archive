# Bilibili 爬虫工具

一个用于抓取 Bilibili UP主动态和视频字幕的 Python 工具。

## 功能特性

- **动态抓取**：获取指定 UP 主的全部动态内容并保存为 CSV
- **字幕下载**：下载 UP 主所有视频的字幕（支持增量更新）
- **智能合并**：将字幕文件按批次合并，方便导入 AI 工具分析

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置方法

1. 复制配置文件模板：
```bash
cp config.example.py config.py
```

2. 编辑 `config.py`，填入你的 Bilibili Cookie 信息：

| 配置项 | 说明 | 获取方法 |
|--------|------|----------|
| `UP_UID` | 目标 UP 主的 UID | 访问 UP 主主页，URL 中的数字 |
| `YOUR_SESSDATA` | 登录凭证 | 浏览器开发者工具 -> Application -> Cookies |
| `YOUR_BILI_JCT` | CSRF 令牌 | 同上 |
| `YOUR_BUVID3` | 设备标识 | 同上 |

### 获取 Cookie 的详细步骤

1. 登录 [Bilibili](https://www.bilibili.com)
2. 按 `F12` 打开浏览器开发者工具
3. 切换到 `Application`（应用程序）标签
4. 左侧选择 `Storage` -> `Cookies` -> `https://www.bilibili.com`
5. 找到 `SESSDATA`、`bili_jct`、`buvid3` 三个值，复制到 `config.py`

## 使用方法

### 1. 运行主爬虫程序

```bash
python bili_spider.py
```

程序会自动：
- 抓取 UP 主所有动态，保存到 `UP主动态汇总.csv`
- 下载 UP 主所有视频的字幕，保存到 `UP主视频字幕/` 目录
- 支持增量更新：已下载的字幕会自动跳过

### 2. 合并字幕文件

```bash
python merge_subtitles.py
```

合并后的文件将保存到 `合并后的字幕_供AI读取/` 目录，每 100 个视频合并为一个文件，方便导入 NotebookLM 等 AI 工具进行分析。

## 文件结构

```
.
├── bili_spider.py          # 主爬虫程序
├── merge_subtitles.py      # 字幕合并工具
├── config.example.py       # 配置模板（首次使用请复制为 config.py）
├── requirements.txt        # 依赖列表
├── .gitignore             # Git 忽略规则
├── UP主动态/               # 动态数据存放目录
├── UP主视频字幕/           # 字幕文件存放目录
├── 合并后的字幕_供AI读取/   # 合并后的字幕存放目录
└── UP主动态汇总.csv        # 生成的动态汇总表格
```

## 注意事项

1. **Cookie 安全**：`config.py` 包含敏感信息，已添加到 `.gitignore`，请勿上传到公共仓库
2. **访问频率**：程序已内置随机延时（3-6秒），请遵守 Bilibili 的使用规范
3. **数据隐私**：仅供个人学习研究使用，请尊重 UP 主的知识产权

## 许可证

MIT License
