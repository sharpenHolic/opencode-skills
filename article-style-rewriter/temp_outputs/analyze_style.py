#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

def analyze_style(file_path, depth='standard'):
    """分析文章风格"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    analysis = {
        'depth': depth,
        'language_style': None,
        'sentence_length': None,
        'paragraph_structure': None,
        'opening_type': None,
        'ending_type': None,
        'narrative_perspective': None,
        'tense': None,
        'rhetoric': [],
        'emotional_tone': None,
        'argumentation': [],
        'reader_interaction': None,
        'vocabulary_patterns': []
    }

    # 分析语言风格
    informal_markers = ['呢', '吧', '啊', '嘛', '呗', '喽']
    informal_count = sum(1 for c in informal_markers if c in content)
    total_chars = len(content)
    if informal_count / total_chars > 0.01:
        analysis['language_style'] = '口语化'
        analysis['emotional_tone'] = '接地气'
    else:
        analysis['language_style'] = '正式'

    # 分析句子长度
    sentences = content.split('。')
    avg_sentence_length = sum(len(s.strip()) for s in sentences if s.strip()) / len([s for s in sentences if s.strip()])
    if avg_sentence_length < 20:
        analysis['sentence_length'] = '短句为主（简洁有力）'
    elif avg_sentence_length < 40:
        analysis['sentence_length'] = '中等长度'
    else:
        analysis['sentence_length'] = '长句为主'

    # 分析段落结构
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    analysis['paragraph_structure'] = f'{len(paragraphs)}个段落，平均长度{avg_sentence_length:.1f}字'

    # 分析开头方式
    first_para = paragraphs[0][:100] if paragraphs else ''
    if '发现' in first_para or '现象' in first_para:
        analysis['opening_type'] = '观察现象引入'
    elif '问题' in first_para or '为什么' in first_para:
        analysis['opening_type'] = '设问引入'
    elif '如果' in first_para:
        analysis['opening_type'] = '假设引入'

    # 分析结尾方式
    last_para = paragraphs[-1] if paragraphs else ''
    if '就很好理解了' in last_para or '就' in last_para:
        analysis['ending_type'] = '总结式结尾'
    elif '?' in last_para:
        analysis['ending_type'] = '开放式结尾'
    elif '所以' in last_para or '因此' in last_para:
        analysis['ending_type'] = '推论式结尾'

    # 分析叙事视角
    if '你' in content:
        analysis['narrative_perspective'] = '第二人称（对话式）'
    elif '我' in content:
        analysis['narrative_perspective'] = '第一人称'
    else:
        analysis['narrative_perspective'] = '第三人称'

    # 分析时态
    if '了' in content and '会' in content:
        analysis['tense'] = '过去和现在混合'
    elif '了' in content:
        analysis['tense'] = '过去时为主'
    elif '会' in content:
        analysis['tense'] = '将来时为主'
    else:
        analysis['tense'] = '现在时'

    # 修辞手法
    if content.count('，') > 10:
        analysis['rhetoric'].append('排比/列举')
    if '比' in content and '就' in content:
        analysis['rhetoric'].append('对比')
    if '比如' in content:
        analysis['rhetoric'].append('举例')
    if '你会发现' in content or '你会发现一个' in content:
        analysis['rhetoric'].append('设问/反问')

    # 论证方式
    if '比如' in content or '例如' in content:
        analysis['argumentation'].append('举例论证')
    if '比' in content and '就' in content:
        analysis['argumentation'].append('对比论证')

    # 读者互动
    if '你' in content and '发现' in content:
        analysis['reader_interaction'] = '引导式（引导读者思考）'
    else:
        analysis['reader_interaction'] = '陈述式'

    # 词汇模式
    common_words = ['发现', '就会', '其实', '因为', '所以', '但是', '比如', '就像']
    analysis['vocabulary_patterns'] = common_words

    return analysis

if __name__ == '__main__':
    file_path = sys.argv[1]
    depth = sys.argv[2] if len(sys.argv) > 2 else 'standard'

    analysis = analyze_style(file_path, depth)

    output_file = Path(file_path).parent / 'style_analysis.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)

    print(f"风格分析完成，结果已保存到 {output_file}")
    print(json.dumps(analysis, ensure_ascii=False, indent=2))
