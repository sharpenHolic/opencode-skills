---
name: github-trending-weekly
description: GitHub Trending 每周榜单中文周刊生成器。功能：1) 当用户输入"github趋势"时自动触发；2) 抓取 GitHub Trending 本周热门项目前 10 名；3) 生成详细的中文介绍文档；4) 保存 Markdown 文件到桌面。用途：帮助用户了解每周 GitHub 热门开源项目动态，生成可读性强的中文周刊。
---

# GitHub Trending 每周榜单生成器

## 快速使用

当用户输入包含"github趋势"的指令时，直接调用此技能：

```bash
python scripts/fetch_trending.py [daily|weekly|monthly]
```

## 工作流程

1. **接收输入**：识别用户指令中的"timeframe"参数，默认为 weekly
2. **抓取数据**：调用 fetch_github_trending() 获取榜单前 10 名仓库
3. **生成介绍**：对每个仓库调用 generate_chinese_intro() 生成中文介绍
4. **保存文件**：调用 save_to_desktop() 保存到用户桌面

## 时间参数

| 参数 | 说明 | 示例 |
|------|------|------|
| daily | 今日热门 | `python scripts/fetch_trending.py daily` |
| weekly | 本周热门（默认） | `python scripts/fetch_trending.py weekly` |
| monthly | 本月热门 | `python scripts/fetch_trending.py monthly` |

## 输出格式

输出为 Markdown 文件，包含：
- 标题和日期
- 序号排列的 10 个项目
- 每个项目的完整中文介绍
- GitHub 原始链接

## 文件命名

保存到桌面时自动命名为：`GitHub_Trending_周刊_YYYY-MM-DD.md`

## 注意事项

- 依赖 requests 和 beautifulsoup4 库
- 需要网络连接访问 GitHub
- 脚本会自动处理编码和格式化
- 如抓取失败，返回错误信息供调试

## 参考资源

- [prompt_template.md](references/prompt_template.md) - 中文介绍生成模板
- [output_template.md](assets/output_template.md) - 输出文档模板
