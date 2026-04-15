#!/usr/bin/env python3
"""
GitHub Trending 快速抓取脚本（无需 LLM）
"""

import json
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup
from datetime import datetime


def get_stars_level(stars_str):
    try:
        stars_num = int(stars_str.replace(",", ""))
        if stars_num > 100000:
            return "顶级热门项目"
        elif stars_num > 10000:
            return "热门项目"
        elif stars_num > 1000:
            return "新兴项目"
        else:
            return "成长中项目"
    except:
        return "成长中项目"


def get_language_desc(language):
    lang_map = {
        "Python": "Python",
        "JavaScript": "JavaScript/TypeScript",
        "Go": "Go",
        "Rust": "Rust",
        "Java": "Java",
        "C++": "C++",
        "TypeScript": "TypeScript",
        "Shell": "Shell",
        "HTML": "HTML/CSS",
        "CSS": "CSS",
        "Jupyter Notebook": "Jupyter Notebook",
        "C": "C",
        "C#": "C#",
        "Ruby": "Ruby",
        "PHP": "PHP",
        "Swift": "Swift",
        "Kotlin": "Kotlin",
        "Dart": "Dart",
        "Scala": "Scala",
        "R": "R",
    }
    return lang_map.get(language, language)


def generate_intro(repo_info, stars_level):
    name = repo_info.get("name", "")
    author = repo_info.get("author", "")
    description = repo_info.get("description", "")
    language = repo_info.get("language", "")
    stars = repo_info.get("stars", "0")
    week_stars = repo_info.get("week_stars", "N/A")

    lang_desc = get_language_desc(language)
    core_features = description if description else f"这是一个基于 {lang_desc} 的开源项目，提供现代化的技术解决方案。"

    highlights = []
    if description:
        highlights.append(f"项目描述简洁有力，聚焦核心功能")
    highlights.append(f"使用 {lang_desc} 开发，具有良好的性能和可维护性")
    highlights.append("开源免费，社区活跃，欢迎开发者贡献")

    if int(stars.replace(",", "")) > 10000:
        use_cases = f"适用于需要{lang_desc}技术栈的开发者团队，是构建生产级应用的优秀选择。"
    else:
        use_cases = f"适合对{lang_desc}感兴趣的学习者和开发者探索使用。"

    return {
        "core_features": core_features,
        "highlights": "\n".join([f"- {h}" for h in highlights]),
        "use_cases": use_cases
    }


def fetch_github_trending(since="daily"):
    url = f"https://github.com/trending?since={since}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
    except requests.RequestException as e:
        return {"error": f"网络请求失败: {str(e)}"}

    soup = BeautifulSoup(response.text, 'html.parser')
    repos = []

    article_list = soup.select("article.Box-row")

    for article in article_list[:10]:
        try:
            repo_info = {}

            title_elem = article.select_one("h2 a")
            if title_elem:
                full_name = title_elem.get("href", "").strip("/")
                repo_info["full_name"] = full_name
                repo_info["author"] = full_name.split("/")[0] if "/" in full_name else ""
                repo_info["name"] = full_name.split("/")[1] if "/" in full_name else full_name

            desc_elem = article.select_one("p")
            repo_info["description"] = desc_elem.get_text().strip() if desc_elem else ""

            lang_elem = article.select_one('[itemprop="programmingLanguage"]')
            repo_info["language"] = lang_elem.get_text().strip() if lang_elem else "Unknown"

            stars_elem = article.select_one("a[href$='stargazers']")
            if stars_elem:
                stars_text = stars_elem.get_text().strip().replace(",", "")
                repo_info["stars"] = stars_text

            week_stars_elem = article.select_one("span.d-inline-block.float-sm-right")
            if week_stars_elem:
                week_text = week_stars_elem.get_text().strip()
                match = re.search(r'([\d,]+)\s*stars', week_text)
                if match:
                    repo_info["week_stars"] = match.group(1)

            repos.append(repo_info)
        except Exception:
            continue

    return repos


def save_to_desktop(content, since="daily"):
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

    date_str = datetime.now().strftime("%Y-%m-%d")
    period_map = {"daily": "日报", "weekly": "周刊", "monthly": "月刊"}
    period = period_map.get(since, "周刊")

    filename = f"GitHub_Trending_{period}_{date_str}.md"
    file_path = os.path.join(desktop_path, filename)

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return file_path, None
    except Exception as e:
        return None, str(e)


def main():
    if len(sys.argv) > 1:
        since = sys.argv[1]
    else:
        since = "daily"

    print(f"正在抓取 GitHub Trending ({since})...")

    repos = fetch_github_trending(since)

    if isinstance(repos, dict) and "error" in repos:
        print(f"错误: {repos['error']}")
        return

    if not repos:
        print("未找到仓库信息")
        return

    date_str = datetime.now().strftime("%Y-%m-%d")
    since_map = {"daily": "今日", "weekly": "本周", "monthly": "本月"}
    since_text = since_map.get(since, since)

    title_map = {"daily": "日报", "weekly": "周刊", "monthly": "月刊"}
    title = title_map.get(since, "周刊")

    content = f"""# GitHub 热门{title} ({date_str})

> 数据来源：GitHub Trending · 时间范围：{since_text} · 自动生成

---

"""

    for i, repo in enumerate(repos, 1):
        name = repo.get("name", "")
        author = repo.get("author", "")
        stars = repo.get("stars", "0")
        week_stars = repo.get("week_stars", "N/A")
        language = repo.get("language", "")
        stars_level = get_stars_level(stars)
        github_url = f"https://github.com/{author}/{name}"

        print(f"正在处理 [{i}/10]: {name}...")

        intro = generate_intro(repo, stars_level)

        content += f"""## {i}. {name}

**作者**: {author}  
**星标**: ⭐ {stars}（本周新增 {week_stars}）  
**语言**: {language}  
**热度**: {stars_level}

### 核心功能
{intro['core_features']}

### 技术亮点
{intro['highlights']}

### 使用场景
{intro['use_cases']}

### 相关链接
- GitHub: {github_url}

---

"""

    file_path, error = save_to_desktop(content, since)

    if error:
        print(f"\n保存失败: {error}")
    else:
        print(f"\n成功！文件已保存到: {file_path}")
        print(f"共收录 {len(repos)} 个项目")


if __name__ == "__main__":
    main()
