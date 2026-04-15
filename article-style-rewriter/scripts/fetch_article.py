#!/usr/bin/env python3
"""
通用文章爬虫
支持任意网页文章提取
"""

import sys
import json
import re
import requests
from bs4 import BeautifulSoup
import html2text
from trafilatura import extract

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def fetch_article(url):
    """通用文章爬取"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.encoding = 'utf-8'

        if response.status_code != 200:
            return {"error": f"请求失败，状态码: {response.status_code}"}

        # 尝试使用 trafilatura（更准确的正文提取）
        trafilatura_result = extract_with_trafilatura(response.text, url)
        if trafilatura_result and len(trafilatura_result['content']) > 200:
            return trafilatura_result

        # 回退到 BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        bs_result = extract_with_bs4(soup, url)
        
        if bs_result and len(bs_result['content']) > 200:
            return bs_result

        return {"error": "无法提取有效文章内容，请检查链接"}

    except requests.exceptions.Timeout:
        return {"error": "请求超时，请检查链接是否正确"}
    except requests.exceptions.RequestException as e:
        return {"error": f"网络请求错误: {str(e)}"}
    except Exception as e:
        return {"error": f"解析错误: {str(e)}"}

def extract_with_trafilatura(html, url):
    """使用 trafilatura 提取"""
    try:
        result = extract(html, 
                        output_format='json',
                        with_metadata=True,
                        include_comments=False)
        
        if result:
            data = json.loads(result)
            return {
                "title": data.get('title', '未找到标题'),
                "content": data.get('text', ''),
                "author": data.get('author', ''),
                "date": data.get('date', ''),
                "url": url,
                "site_name": data.get('sitename', '')
            }
    except:
        pass
    return None

def extract_with_bs4(soup, url):
    """使用 BeautifulSoup 提取"""
    title = extract_title(soup)
    content = extract_content(soup)
    author = extract_author(soup)
    date = extract_date(soup)
    site_name = extract_site_name(soup, url)

    return {
        "title": title,
        "content": content,
        "author": author,
        "date": date,
        "url": url,
        "site_name": site_name
    }

def extract_title(soup):
    """提取文章标题"""
    title_selectors = [
        ('h1', {'class': 'title'}),
        ('h1', {'id': 'activity-name'}),
        ('h1', {'class': 'article-title'}),
        ('meta', {'property': 'og:title'}),
        ('meta', {'name': 'twitter:title'}),
        ('meta', {'property': 'article:title'}),
        ('h1', {}),
        ('h2', {'class': 'title'}),
    ]

    for tag, attrs in title_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            if elem.name == 'meta':
                content = elem.get('content', '').strip()
                if content:
                    return content
            else:
                text = elem.get_text().strip()
                if text and len(text) > 3:
                    return text

    # 尝试 title 标签
    title_tag = soup.find('title')
    if title_tag:
        title = title_tag.get_text().strip()
        # 移除网站后缀
        title = re.sub(r'[\s_-]*[-|–].*$', '', title)
        if title and len(title) > 3:
            return title

    return "未找到标题"

def extract_content(soup):
    """提取文章正文"""
    # 微信公众号
    content_selectors = [
        ('div', {'id': 'js_content'}),
        ('div', {'class': 'rich_media_content'}),
    ]
    
    # 通用网站
    content_selectors.extend([
        ('article', {}),
        ('div', {'class': re.compile(r'(content|article|post|entry|main)', re.I)}),
        ('div', {'id': re.compile(r'(content|article|post|entry|main)', re.I)}),
        ('section', {'class': re.compile(r'content', re.I)}),
    ])

    content_html = None
    for tag, attrs in content_selectors:
        if isinstance(attrs, dict) and any(isinstance(v, str) and '*' in v for v in attrs.values()):
            continue
        elem = soup.find(tag, attrs)
        if elem:
            content_html = str(elem)
            break

    # 如果没找到，尝试找最长的段落集合
    if not content_html:
        divs = soup.find_all('div')
        best_div = None
        best_length = 0
        
        for div in divs:
            text = div.get_text().strip()
            if len(text) > best_length and len(text) > 200:
                # 排除导航栏、侧边栏等
                parent_classes = ' '.join(div.get('class', [])).lower()
                if not any(x in parent_classes for x in ['nav', 'menu', 'sidebar', 'footer', 'header']):
                    best_length = len(text)
                    best_div = div
        
        if best_div:
            content_html = str(best_div)

    if not content_html:
        return ""

    # 转换为 Markdown
    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.body_width = 0
    converter.ignore_images = False
    converter.ignore_tables = False

    text = converter.handle(content_html)
    
    # 清理文本
    lines = []
    for line in text.split('\n'):
        line = line.strip()
        if line and not line.startswith('![') and len(line) > 1:
            lines.append(line)
    
    return '\n\n'.join(lines)

def extract_author(soup):
    """提取作者信息"""
    author_selectors = [
        ('span', {'class': re.compile(r'(author|byline|writer)', re.I)}),
        ('a', {'class': re.compile(r'(author)', re.I)}),
        ('meta', {'name': 'author'}),
        ('meta', {'property': 'article:author'}),
        ('span', {'id': 'js_name'}),
        ('span', {'class': 'profile_nickname'}),
    ]

    for tag, attrs in author_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            if elem.name == 'meta':
                author = elem.get('content', '').strip()
            else:
                author = elem.get_text().strip()
            if author and len(author) < 50:
                return author
    
    return ""

def extract_date(soup):
    """提取发布日期"""
    date_selectors = [
        ('em', {'id': 'publish_time'}),
        ('span', {'class': re.compile(r'(date|time|publish)', re.I)}),
        ('time', {}),
        ('meta', {'property': 'article:published_time'}),
        ('meta', {'name': 'publish-date'}),
    ]

    for tag, attrs in date_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            if elem.name == 'meta':
                date = elem.get('content', '').strip()
            elif elem.name == 'time':
                date = elem.get('datetime', '') or elem.get_text().strip()
            else:
                date = elem.get_text().strip()
            if date:
                return date
    
    return ""

def extract_site_name(soup, url):
    """提取网站名称"""
    # 从 meta 标签提取
    site_selectors = [
        ('meta', {'property': 'og:site_name'}),
        ('meta', {'name': 'application-name'}),
    ]
    
    for tag, attrs in site_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            site = elem.get('content', '').strip()
            if site:
                return site
    
    # 从域名提取
    try:
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        domain = domain.replace('www.', '').split('.')[0]
        return domain.capitalize()
    except:
        return ""

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "请提供文章链接作为参数"}, ensure_ascii=False))
        sys.exit(1)

    url = sys.argv[1]
    result = fetch_article(url)
    print(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    main()
