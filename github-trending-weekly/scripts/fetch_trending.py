#!/usr/bin/env python3
"""
GitHub Trending 抓取脚本（LLM 增强版）
功能：抓取 GitHub Trending 榜单，调用 LLM 生成中文介绍
"""

import json
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup
from datetime import datetime


def load_config(config_path=None):
    """加载配置文件"""
    if config_path is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(script_dir, "..", "config.json")
    
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"警告: 无法加载配置文件，使用默认配置 - {str(e)}")
        return {
            "llm": {
                "provider": "ollama",
                "base_url": "http://localhost:11434/v1",
                "model": "gpt-oss:120b-cloud",
                "temperature": 0.3,
                "max_tokens": 600
            },
            "trending": {
                "max_repos": 10,
                "request_timeout": 60
            }
        }


def get_stars_level(stars_str):
    """根据 stars 数量返回分级描述"""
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


def build_prompts(repo_info, stars_level):
    """构建 LLM Prompt"""
    name = repo_info.get("name", "")
    author = repo_info.get("author", "")
    description = repo_info.get("description", "")
    language = repo_info.get("language", "")
    stars = repo_info.get("stars", "0")
    week_stars = repo_info.get("week_stars", "N/A")
    github_url = f"https://github.com/{author}/{name}" if author else ""
    
    prompts = {}
    
    prompts["core_features"] = f"""你是一位专业的技术编辑。请为以下 GitHub 项目用中文写 3-4 句话的核心功能介绍，要求语言自然流畅、突出项目核心价值：

项目名：{name}
作者：{author}
描述：{description}
语言：{language}
GitHub：{github_url}

直接输出内容，不要加标题。"""
    
    prompts["highlights"] = f"""根据以下信息，用中文列出 3 个技术亮点（不要重复stars数量）：

星标数：{stars}（{stars_level}）
本周新增：{week_stars}
语言：{language}
描述：{description}

格式示例：
- 亮点1（一句话）
- 亮点2（一句话）
- 亮点3（一句话）"""
    
    prompts["use_cases"] = f"""基于以下 GitHub 项目，用中文写 1-2 句话描述适用场景：

项目名：{name}
功能：{description}
社区热度：{stars_level}

要求：简洁明了，指出目标用户和典型使用场景。"""
    
    return prompts


def call_ollama_api(prompt, config):
    """调用 Ollama API"""
    url = f"{config['llm']['base_url']}/chat/completions"
    
    payload = {
        "model": config['llm']['model'],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": config['llm'].get("temperature", 0.3),
        "max_tokens": config['llm'].get("max_tokens", 600)
    }
    
    timeout = config['trending'].get("request_timeout", 60)
    response = requests.post(url, json=payload, timeout=timeout, proxies=None)
    response.raise_for_status()
    
    return response.json()["choices"][0]["message"]["content"]


def call_ollama_with_retry(prompt, config, max_retries=2):
    """带重试的 API 调用"""
    for attempt in range(max_retries):
        try:
            return call_ollama_api(prompt, config)
        except Exception as e:
            if attempt == max_retries - 1:
                return None
            time.sleep(2)
    return None


def generate_intro_with_llm(repo_info, config):
    """调用 LLM 生成中文介绍"""
    stars_level = get_stars_level(repo_info.get("stars", "0"))
    prompts = build_prompts(repo_info, stars_level)
    
    results = {}
    
    for key, prompt in prompts.items():
        result = call_ollama_with_retry(prompt, config)
        if result:
            results[key] = result.strip()
        else:
            results[key] = None
    
    return results


def fallback_intro(repo_info, stars_level):
    """回退到模板生成"""
    description = repo_info.get("description", "")
    language = repo_info.get("language", "")
    
    func_desc = f"这是一个基于 {language} 的项目，专注于提供高质量的技术解决方案。"
    
    highlights = [
        f"使用 {language} 编写，具有良好的性能和可维护性",
        f"社区认可度高，持续活跃更新",
        "开源免费，欢迎贡献代码"
    ]
    
    use_cases = "适用于需要相关技术支持的开发者和团队。"
    
    return {
        "core_features": description if description else func_desc,
        "highlights": "\n".join([f"- {h}" for h in highlights]),
        "use_cases": use_cases
    }


def fetch_github_trending(since="weekly"):
    """抓取 GitHub Trending 榜单"""
    url = f"https://github.com/trending?since={since}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30, proxies=None)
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


def save_to_desktop(content, since="weekly"):
    """保存内容到桌面"""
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
        since = "weekly"
    
    config = load_config()
    
    print(f"正在抓取 GitHub Trending ({since})...")
    print(f"使用模型: {config['llm']['model']}")
    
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

> 数据来源：GitHub Trending · 时间范围：{since_text} · AI 生成内容

---

"""
    
    success_count = 0
    fallback_count = 0
    
    for i, repo in enumerate(repos, 1):
        name = repo.get("name", "")
        author = repo.get("author", "")
        stars = repo.get("stars", "0")
        week_stars = repo.get("week_stars", "N/A")
        language = repo.get("language", "")
        stars_level = get_stars_level(stars)
        github_url = f"https://github.com/{author}/{name}"
        
        print(f"正在处理 [{i}/10]: {name}...")
        
        intro = generate_intro_with_llm(repo, config)
        
        if intro["core_features"] is None:
            fallback_count += 1
            intro = fallback_intro(repo, stars_level)
            print(f"  -> 使用模板回退")
        else:
            success_count += 1
            print(f"  -> LLM 生成成功")
        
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
        print(f"共收录 {len(repos)} 个项目 (LLM: {success_count}, 回退: {fallback_count})")


if __name__ == "__main__":
    main()
