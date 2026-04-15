#!/usr/bin/env python3
"""
文章重写器
按照风格分析结果重写内容源文章
"""

import sys
import json
import re
from datetime import datetime

def rewrite_article(content_source, style_analysis, content_info, style_info):
    """
    重写文章
    提取内容源的核心观点，按照风格特征重新组织
    """
    # 提取核心观点
    core_ideas = extract_core_ideas(content_source)
    
    # 构建重写指南
    rewrite_guide = build_rewrite_guide(style_analysis)
    
    # 返回结构化的重写指南（供 Claude 使用）
    return {
        "core_ideas": core_ideas,
        "rewrite_guide": rewrite_guide,
        "metadata": {
            "style_reference": style_info.get('title', '未知'),
            "style_url": style_info.get('url', ''),
            "content_source": content_info.get('title', '未知'),
            "content_url": content_info.get('url', ''),
            "analysis_depth": style_analysis.get('depth', 'standard'),
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }

def extract_core_ideas(content):
    """提取核心观点"""
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    
    ideas = []
    for i, para in enumerate(paragraphs[:5]):  # 取前5段的核心内容
        # 提取每段的核心句子（通常是第一句或包含关键词的句子）
        sentences = re.split(r'[。！？]', para)
        if sentences:
            first_sentence = sentences[0].strip()
            if len(first_sentence) > 10:
                ideas.append({
                    "index": i + 1,
                    "content": first_sentence[:100] + "..." if len(first_sentence) > 100 else first_sentence,
                    "full_para": para[:200] + "..." if len(para) > 200 else para
                })
    
    return ideas

def build_rewrite_guide(style_analysis):
    """构建重写指南"""
    guide = {
        "language": {},
        "structure": {},
        "opening": {},
        "ending": {},
        "narrative": {},
    }
    
    # 语言风格
    if 'language_style' in style_analysis:
        lang = style_analysis['language_style']
        guide['language'] = {
            "style": lang.get('primary_style', '平实'),
            "sentence_length": lang.get('sentence_length_avg', 20),
            "description": lang.get('description', '')
        }
    
    # 结构
    if 'structure' in style_analysis:
        struct = style_analysis['structure']
        guide['structure'] = {
            "paragraph_count": struct.get('paragraph_count', 5),
            "avg_length": struct.get('avg_paragraph_length', 150),
            "use_subtitles": struct.get('has_subtitles', False),
            "use_list": struct.get('has_list', False),
            "use_quotes": struct.get('has_quotes', False),
        }
    
    # 开头方式
    if 'opening' in style_analysis:
        opening = style_analysis['opening']
        guide['opening'] = {
            "style": opening.get('opening_style', '直接论述'),
            "preview": opening.get('first_para_preview', '')
        }
    
    # 结尾方式
    if 'ending' in style_analysis:
        ending = style_analysis['ending']
        guide['ending'] = {
            "style": ending.get('ending_style', '自然收尾'),
            "preview": ending.get('last_para_preview', '')
        }
    
    # 叙事特征
    if 'narrative' in style_analysis:
        narrative = style_analysis['narrative']
        guide['narrative'] = {
            "perspective": narrative.get('perspective', '第一人称'),
            "tense": narrative.get('tense', '混合时态'),
        }
    
    # 深度分析（如果存在）
    if 'rhetoric' in style_analysis:
        guide['rhetoric'] = {
            "level": style_analysis['rhetoric'].get('rhetoric_level', '中等'),
            "use_parallelism": style_analysis['rhetoric'].get('parallelism', 0) > 0,
            "use_metaphor": style_analysis['rhetoric'].get('metaphor', 0) > 0,
            "use_rhetorical_questions": style_analysis['rhetoric'].get('rhetorical_questions', 0) > 0,
        }
    
    if 'emotion' in style_analysis:
        guide['emotion'] = {
            "tone": style_analysis['emotion'].get('tone', '温和中性'),
            "intensity": style_analysis['emotion'].get('intensity', '中等'),
        }
    
    if 'argumentation' in style_analysis:
        guide['argumentation'] = {
            "methods": style_analysis['argumentation'].get('primary_methods', ['直接论述']),
            "style": style_analysis['argumentation'].get('argumentation_style', '综合论证'),
        }
    
    if 'engagement' in style_analysis:
        guide['engagement'] = {
            "level": style_analysis['engagement'].get('engagement_level', '中'),
            "style": style_analysis['engagement'].get('interaction_style', '陈述式'),
        }
    
    if 'vocabulary_pattern' in style_analysis:
        vocab = style_analysis['vocabulary_pattern']
        guide['vocabulary'] = {
            "top_words": vocab.get('top_words', [])[:5],
            "richness": vocab.get('richness_level', '中等'),
        }
    
    return guide

def generate_markdown_output(rewritten_content, metadata):
    """生成 Markdown 输出文件内容"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"rewritten_{timestamp}.md"
    
    md_content = f"""---
title: "{metadata.get('generated_title', '重写后的文章')}"
style_reference: "{metadata.get('style_url', '')}"
content_source: "{metadata.get('content_url', '')}"
analysis_depth: "{metadata.get('analysis_depth', 'standard')}"
generated_at: "{metadata.get('generated_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}"
---

# {metadata.get('generated_title', '重写后的文章')}

{rewritten_content}

---

## 参考来源

- **风格参考**：[{metadata.get('style_reference', '未知')}]({metadata.get('style_url', '')})
- **内容来源**：[{metadata.get('content_source', '未知')}]({metadata.get('content_url', '')})

*本文使用 article-style-rewriter 技能生成*
"""
    
    return {
        "filename": filename,
        "content": md_content
    }

def main():
    if len(sys.argv) < 4:
        print(json.dumps({"error": "用法: rewrite_article.py <content_source> <style_analysis_json> <style_info_json> [<content_info_json>]"}, ensure_ascii=False))
        sys.exit(1)
    
    # 读取内容源
    content_source = sys.argv[1]
    try:
        with open(content_source, 'r', encoding='utf-8') as f:
            content_text = f.read()
    except:
        content_text = content_source
    
    # 读取风格分析结果
    style_analysis_file = sys.argv[2]
    try:
        with open(style_analysis_file, 'r', encoding='utf-8') as f:
            style_analysis = json.load(f)
    except:
        style_analysis = json.loads(style_analysis_file)
    
    # 读取风格文章信息
    style_info_file = sys.argv[3]
    try:
        with open(style_info_file, 'r', encoding='utf-8') as f:
            style_info = json.load(f)
    except:
        style_info = json.loads(style_info_file)
    
    # 读取内容源信息（可选）
    content_info = {}
    if len(sys.argv) > 4:
        content_info_file = sys.argv[4]
        try:
            with open(content_info_file, 'r', encoding='utf-8') as f:
                content_info = json.load(f)
        except:
            content_info = json.loads(content_info_file)
    
    result = rewrite_article(content_text, style_analysis, content_info, style_info)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
