---
name: article-style-rewriter
description: 文章风格重写器。上传两个文章链接，提取第一篇文章的风格特征（支持 light/standard/deep 三档深度分析），按照该风格完全重写第二篇文章的内容，自动生成包含参考来源的 Markdown 文件。支持任意网页文章，包括微信公众号和各类网站。适用于需要模仿特定文风重写内容的场景。
---

# 文章风格重写器

## 使用方式

用户提供两个文章链接：
1. **风格参考文章链接** - 用于提取文风特征
2. **内容源文章链接** - 用于提取核心观点并重新组织

可选参数：
- `--depth`：风格分析深度（light/standard/deep），默认为 standard

### 输入格式

```
风格参考链接: https://example.com/style-article
内容源链接: https://example.com/content-article
分析深度: standard
```

或简化格式：
```
请按 https://example.com/style-article 的风格重写 https://example.com/content-article 的内容
```

## 工作流程

### 第一步：爬取两篇文章

使用 `scripts/fetch_article.py` 爬取两篇文章的内容：

```bash
python scripts/fetch_article.py <style_url>
python scripts/fetch_article.py <content_url>
```

脚本支持：
- 微信公众号文章
- 任意网站文章（通过通用选择器）
- 自动识别文章正文
- 提取标题、作者、日期等元数据

### 第二步：分析风格

使用 `scripts/analyze_style.py` 分析风格参考文章：

```bash
python scripts/analyze_style.py <style_content_file> <depth>
```

分析深度选项：
- **light（轻度）**：语言风格、句子长度、段落结构
- **standard（标准）**：+ 开头/结尾方式、叙事视角、人称使用
- **deep（深度）**：+ 修辞手法、情感基调、论证方式、读者互动、词汇模式

### 第三步：重写内容

使用 `scripts/rewrite_article.py` 生成重写指南：

```bash
python scripts/rewrite_article.py <content_file> <analysis_json> <style_info_json> [<content_info_json>]
```

Claude 根据指南：
1. 提取内容源文章的核心观点
2. 按照风格参考的文章结构重新组织
3. 应用语言风格、叙事视角等特征
4. 生成新标题和正文

### 第四步：输出 Markdown

自动生成 `.md` 文件，包含：
- YAML 前置元数据（标题、参考来源、生成时间等）
- 重写后的完整文章
- 参考来源说明

文件名格式：`rewritten_YYYYMMDD_HHMMSS.md`

## 风格分析维度

### Light（轻度）
- 语言风格（口语化/正式/文艺/幽默/平实）
- 句子平均长度
- 段落数量和长度
- 是否有小标题、列表、引用

### Standard（标准）
- Light 的所有维度
- 开头方式（故事/问题/观点/金句/数据/场景）
- 结尾方式（升华/金句/行动号召/总结/开放式）
- 叙事视角（第一/第二/第三人称）
- 时态使用（过去/现在/将来/混合）

### Deep（深度）
- Standard 的所有维度
- 修辞手法（排比、对比、设问、比喻、反复）
- 情感基调（积极/中性/严肃/共鸣）
- 论证方式（举例、数据、引用、对比、因果）
- 读者互动（对话式/引导式/陈述式）
- 词汇模式（高频词、连接词、词汇丰富度）

## 输出要求

### 文章结构
- **新标题**：根据内容源主题和风格特征生成
- **开头**：按照风格参考的开头方式
- **正文**：提取内容源的核心观点，按风格结构重新组织
- **结尾**：按照风格参考的结尾方式

### 风格一致性
- 语言风格与参考文章一致
- 句子长度和段落结构匹配
- 叙事人称和时态统一
- 情感基调协调

### 内容准确性
- 保留内容源的核心观点
- 不偏离原意
- 逻辑连贯，论证充分

## 参考来源格式

在生成的 Markdown 文件末尾自动添加：

```markdown
---

## 参考来源

- **风格参考**：[文章标题](链接)
- **内容来源**：[文章标题](链接)

*本文使用 article-style-rewriter 技能生成*
```

## 注意事项

1. **使用官方脚本**：必须使用 `scripts/` 目录下的脚本（`fetch_article.py`、`analyze_style.py`、`rewrite_article.py`），不要自行编写处理脚本，避免重复造轮子
2. **链接可访问性**：确保两个链接都能正常访问
3. **文章内容**：建议文章长度不少于 300 字，否则可能无法准确分析风格
4. **风格学习**：仿写是学习风格，不是抄袭内容
5. **版权问题**：生成的内容仅供学习和参考，商用需注意版权
6. **深度选择**：
   - Light：适合快速重写，保留基本风格
   - Standard：适合大多数场景，平衡效果和效率
   - Deep：适合需要精细模仿的场景，分析更全面
7. **获取失败处理**：
   - 如果链接返回 403 或无法直接抓取（如知乎反爬虫机制）
   - 不应自行重写脚本或临时创建简化版本
   - 正确做法：将用户手动提供的内容保存到文件（如 `style_manual.txt`），然后使用 `scripts/analyze_style.py` 分析该文件

## 依赖安装

首次使用前，安装必要的依赖：

```bash
cd scripts
pip install -r requirements.txt
```

依赖包括：
- requests：HTTP 请求
- beautifulsoup4：HTML 解析
- html2text：HTML 转 Markdown
- lxml：XML/HTML 处理
- trafilatura：高级正文提取

## 故障排除

### 无法提取文章内容
- 检查链接是否可访问
- 确认文章不是图片或视频为主
- 尝试刷新页面后再获取链接

### 风格分析不准确
- 尝试使用更深的分析深度（standard/deep）
- 确保风格参考文章风格鲜明
- 文章长度建议超过 500 字

### 重写文章偏离原意
- 提供内容源文章时，简要说明核心观点
- 在重写过程中，检查是否保留了关键信息


## 常见问题与踩坑记录

### 1. Windows 路径问题
**现象**：在 bash 中使用 Windows 路径格式 `C:\Users\...` 会导致路径解析失败，提示 "No such file or directory"
**原因**：Bash 不识别 Windows 反斜杠路径格式
**解决**：
- 使用 Unix 格式：`~/.opencode/skills/article-style-rewriter`
- 或使用 Cygwin/Git Bash 格式：`/c/Users/...`
- 避免使用 `cd C:\Users\...` 这类 Windows 风格命令

### 2. 中文编码乱码问题
**现象**：抓取微信文章后，JSON 文件中的中文显示为乱码（如：`�����β�����װ��·`）
**原因**：脚本输出或文件保存时编码不正确
**解决**：
- 优先使用 `webfetch` 工具直接获取文章内容，确保 UTF-8 编码
- 若使用 Python 脚本处理中文，必须指定 `encoding='utf-8'`
- Python 输出 JSON 时添加参数：`json.dump(..., ensure_ascii=False)`

### 3. Python 终端输出编码
**现象**：Python 脚本输出中文时显示为 Unicode 转义序列（如：`\u4e2d\u6587`）
**原因**：Python 默认将非 ASCII 字符转义为 Unicode
**解决**：
```python
import json
# 写入文件时
with open('file.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# 或者重新配置标准输出
import sys
sys.stdout.reconfigure(encoding='utf-8')
```

### 4. 临时文件管理
**现象**：生成过程中产生大量中间文件（.json, .txt），占用空间且难以追踪
**解决**：
- 所有临时文件保存在技能目录下：`~/.opencode/skills/article-style-rewriter/`
- 及时清理不需要的中间文件
- 只有最终的 `.md` 文件需要保留

### 5. 脚本依赖检查
**现象**：运行脚本时提示缺少依赖或编码错误
**原因**：环境未正确配置或终端不支持 UTF-8
**解决**：
- 首次使用前运行：`pip install -r requirements.txt`
- 确保终端支持 UTF-8 编码
- 如遇编码问题，优先使用 `webfetch` 替代脚本抓取

### 6. 文章提取失败
**现象**：脚本返回 "无法提取有效文章内容" 或内容为空
**原因**：某些网站有反爬虫机制或文章结构复杂
**解决**：
- 检查链接是否可以直接访问
- 对于微信公众号，尝试使用 `webfetch` 工具
- 确保文章不是纯图片或视频内容

### 7. 链接403错误处理（禁止重复造轮子）
**现象**：使用 `fetch_article.py` 时返回 403 错误（常见于知乎等有反爬虫的网站）
**错误做法**：
- 在临时目录自行编写简化脚本（如 `temp_outputs/analyze_style.py`）
- 绕过 `scripts/` 目录，临时重写逻辑
**正确做法**：
1. 让用户手动复制文章内容
2. 将内容保存为文本文件（如 `style_reference.txt`）
3. 直接使用 `scripts/analyze_style.py` 分析该文件：
   ```bash
   python scripts/analyze_style.py style_reference.txt standard
   ```
4. 继续使用 `scripts/rewrite_article.py` 完成后续流程
**原因**：
- `scripts/` 下的脚本是经过完善的版本，已有错误处理和完整逻辑
- 临时脚本可能有 bug 或功能缺失
- 保持与技能文档的一致性

## 进阶使用

### 自定义输出
可以通过修改 `scripts/rewrite_article.py` 中的 `generate_markdown_output` 函数来自定义输出格式。

### 批量处理
如需批量处理多组文章，可以编写简单的脚本循环调用本技能。

### 风格模式参考
详细风格模式说明请参见 `references/style_patterns.md`，包含各种风格的特征和示例。

## 最佳实践

1. **选择合适的风格参考**：选择风格鲜明、质量高的文章作为参考
2. **明确内容需求**：确保内容源文章包含你想要表达的核心观点
3. **适度调整**：根据实际效果调整分析深度，找到最佳平衡点
4. **人工校对**：自动生成的内容建议进行人工校对和润色
5. **尊重原创**：使用生成的内容时注意版权声明和引用规范
