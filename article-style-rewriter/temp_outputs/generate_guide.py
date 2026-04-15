#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path
from datetime import datetime

def generate_rewrite_guide(content_file, analysis_json):
    """生成重写指南"""
    with open(content_file, 'r', encoding='utf-8') as f:
        content = f.read()

    with open(analysis_json, 'r', encoding='utf-8') as f:
        analysis = json.load(f)

    # 提取内容源文章的核心观点
    core_points = {
        'title': '过年：压力释放的问题',
        'main_theme': '过年变成"你好不好"的应答现场，本质是压力释放途径的问题',
        'key_points': [
            '过年从团圆变成"你好不好"的考核',
            '混得好不好、懂不懂人情世故、能不能装得下去、比较、回不去的故乡等多层压力',
            '压力无法有效释放，只会不断加压',
            '亲情表达笨拙但真诚',
            '真正的"好"是内心安宁，不是外在成功',
            '开心过年最重要'
        ]
    }

    # 生成重写指南
    guide = {
        'original_title': '过年：一场关于"你好不好"的大型应酬',
        'new_title': '如果你观察过过年回家',
        'style_features': analysis,
        'core_points': core_points,
        'structure_guide': [
            '开头：从观察过年现象引入（你有没有发现...）',
            '第一段：过年变成"你好不好"应答现场的事实',
            '第二段：对比分析（精神小伙式的压力释放 vs 过年加压）',
            '第三段：举例说明（工资、对象、房子等问题）',
            '第四段：压力来源分析（父母、亲戚、同学）',
            '第五段：憋久了会变态（无法释放压力的后果）',
            '结尾：总结式（为什么过年这么累，就很好理解了）'
        ],
        'tone_guide': '冷静、直接、不矫情、略带讽刺',
        'language_tips': [
            '使用口语化表达',
            '多用短句',
            '用"你"直接对话读者',
            '用简单例子说明复杂问题',
            '结尾用点睛之语总结'
        ]
    }

    output_file = Path(content_file).parent / 'rewrite_guide.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(guide, f, ensure_ascii=False, indent=2)

    return guide

if __name__ == '__main__':
    content_file = sys.argv[1]
    analysis_json = sys.argv[2]

    guide = generate_rewrite_guide(content_file, analysis_json)

    print(json.dumps(guide, ensure_ascii=False, indent=2))
