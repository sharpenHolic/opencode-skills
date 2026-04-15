#!/usr/bin/env python3
"""
爬取公众号文章内容
支持从链接提取文章标题和正文
"""

import re
import sys
import json
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import html2text

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def fetch_wechat_article(url):
    """爬取公众号文章"""
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.encoding = 'utf-8'

        if response.status_code != 200:
            return {"error": f"请求失败，状态码: {response.status_code}"}

        soup = BeautifulSoup(response.text, 'html.parser')

        title = extract_title(soup)
        content = extract_content(soup)
        publish_date = extract_date(soup)

        if not content:
            return {"error": "无法提取文章内容"}

        return {
            "title": title,
            "content": content,
            "publish_date": publish_date,
            "url": url
        }

    except requests.exceptions.Timeout:
        return {"error": "请求超时，请检查链接是否正确"}
    except requests.exceptions.RequestException as e:
        return {"error": f"网络请求错误: {str(e)}"}
    except Exception as e:
        return {"error": f"解析错误: {str(e)}"}

def extract_title(soup):
    """提取文章标题"""
    title_selectors = [
        ('h1', {'class': 'title'}),
        ('h1', {'id': 'activity-name'}),
        ('meta', {'property': 'og:title'}),
        ('meta', {'name': 'twitter:title'}),
    ]

    for tag, attrs in title_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            if elem.name == 'meta':
                return elem.get('content', '').strip()
            return elem.get_text().strip()

    h1_tags = soup.find_all('h1')
    for h1 in h1_tags:
        text = h1.get_text().strip()
        if text and len(text) > 5:
            return text

    return "未找到标题"

def extract_content(soup):
    """提取文章正文"""
    content_selectors = [
        ('div', {'id': 'js_content'}),
        ('div', {'class': 'rich_media_content'}),
        ('article', {}),
        ('div', {'class': 'article-content'}),
    ]

    content_html = None
    for tag, attrs in content_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            content_html = str(elem)
            break

    if not content_html:
        ps = soup.find_all('p')
        if ps:
            content_html = '<div>' + ''.join(str(p) for p in ps) + '</div>'

    if not content_html:
        return ""

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.body_width = 0

    text = converter.handle(content_html)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    return '\n'.join(lines)

def extract_date(soup):
    """提取发布日期"""
    date_selectors = [
        ('em', {'id': 'publish_time'}),
        ('span', {'class': 'publish_time'}),
        ('meta', {'property': 'article:published_time'}),
    ]

    for tag, attrs in date_selectors:
        elem = soup.find(tag, attrs)
        if elem:
            text = elem.get_text().strip() or elem.get('content', '').strip()
            if text:
                return text

    return ""

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "请提供文章链接作为参数"}, ensure_ascii=False))
        sys.exit(1)

    url = sys.argv[1]
    result = fetch_wechat_article(url)
    print(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    main()
