#!/usr/bin/env python3
"""
文章风格分析器
支持三档深度：light/standard/deep
"""

import sys
import json
import re
from collections import Counter

def analyze_style(content, depth='standard'):
    """
    分析文章风格
    depth: light/standard/deep
    """
    if not content or len(content) < 100:
        return {"error": "文章内容太短，无法分析"}
    
    analysis = {
        "depth": depth,
        "language_style": analyze_language_style(content),
        "structure": analyze_structure(content),
    }
    
    if depth in ['standard', 'deep']:
        analysis.update({
            "opening": analyze_opening(content),
            "ending": analyze_ending(content),
            "narrative": analyze_narrative(content),
        })
    
    if depth == 'deep':
        analysis.update({
            "rhetoric": analyze_rhetoric(content),
            "emotion": analyze_emotion(content),
            "argumentation": analyze_argumentation(content),
            "engagement": analyze_engagement(content),
            "vocabulary_pattern": analyze_vocabulary_pattern(content),
        })
    
    return analysis

def analyze_language_style(content):
    """分析语言风格"""
    sentences = split_sentences(content)
    
    # 口语化程度
    casual_markers = ['啊', '呢', '吧', '啦', '哦', '嗯', '嘛', '呗', '哈', '哇', '呀']
    casual_count = sum(content.count(m) for m in casual_markers)
    casual_ratio = casual_count / len(sentences) if sentences else 0
    
    # 正式程度
    formal_markers = ['因此', '然而', '综上所述', '由此可见', '由此可见', '综上所述']
    formal_count = sum(content.count(m) for m in formal_markers)
    formal_ratio = formal_count / len(sentences) if sentences else 0
    
    # 文艺程度
    literary_markers = ['仿佛', '宛如', '似', '若', '似的', '一般', '如同', '犹如']
    literary_count = sum(content.count(m) for m in literary_markers)
    literary_ratio = literary_count / len(sentences) if sentences else 0
    
    # 幽默程度（通过特定标点）
    humor_markers = content.count('！') + content.count('？') + content.count('哈哈')
    humor_ratio = humor_markers / len(sentences) if sentences else 0
    
    # 确定主要风格
    styles = []
    if casual_ratio > 0.05:
        styles.append("口语化")
    if formal_ratio > 0.03:
        styles.append("正式")
    if literary_ratio > 0.03:
        styles.append("文艺")
    if humor_ratio > 0.1:
        styles.append("幽默")
    
    if not styles:
        styles.append("平实")
    
    return {
        "primary_style": "、".join(styles[:2]),
        "casual_ratio": round(casual_ratio, 3),
        "formal_ratio": round(formal_ratio, 3),
        "literary_ratio": round(literary_ratio, 3),
        "sentence_length_avg": round(sum(len(s) for s in sentences) / len(sentences), 1) if sentences else 0,
        "description": f"文章整体呈现{'、'.join(styles[:2])}风格，平均句长约{round(sum(len(s) for s in sentences) / len(sentences), 0) if sentences else 0}字"
    }

def analyze_structure(content):
    """分析结构特征"""
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    
    if not paragraphs:
        return {"error": "无法分析段落结构"}
    
    # 段落长度分布
    para_lengths = [len(p) for p in paragraphs]
    avg_length = sum(para_lengths) / len(para_lengths)
    
    # 段落长度类型
    if avg_length < 100:
        length_type = "短段落为主"
    elif avg_length < 300:
        length_type = "中等段落"
    else:
        length_type = "长段落为主"
    
    # 小标题检测
    subtitle_pattern = re.compile(r'^[一二三四五六七八九十]+[、.．]|^\\d+[.．、]|^第[一二三四五六七八九十]+章|^【.+】|^\(.+\)|^（.+）', re.MULTILINE)
    subtitles = subtitle_pattern.findall(content)
    has_subtitles = len(subtitles) > 0
    
    # 列表检测
    has_list = bool(re.search(r'^[•·\-\*\\d][.．、\s]', content, re.MULTILINE))
    
    # 引用检测
    has_quotes = '「' in content or '"' in content or '"' in content or '“' in content
    
    return {
        "paragraph_count": len(paragraphs),
        "avg_paragraph_length": round(avg_length, 0),
        "length_type": length_type,
        "has_subtitles": has_subtitles,
        "subtitle_count": len(subtitles),
        "has_list": has_list,
        "has_quotes": has_quotes,
        "description": f"共{len(paragraphs)}段，{length_type}" + ("，使用小标题" if has_subtitles else "")
    }

def analyze_opening(content):
    """分析开头方式"""
    first_para = content.split('\n\n')[0] if content else ""
    
    # 开头模式检测
    patterns = {
        "故事引入": any(word in first_para[:100] for word in ['故事', '曾经', '那天', '有一次', '记得']),
        "问题引入": first_para.startswith(('你', '为什么', '如何', '怎么', '什么', '是否')) or '？' in first_para[:50],
        "观点抛出": any(word in first_para[:100] for word in ['我认为', '我觉得', '其实', '真相', '本质']),
        "金句开头": '"' in first_para[:50] or '"' in first_para[:50] or '“' in first_para[:50],
        "数据开头": bool(re.search(r'\\d+[.%]', first_para[:100])),
        "场景描写": any(word in first_para[:100] for word in ['清晨', '夜晚', '阳光', '窗外', '街道', '房间里']),
        "直接论述": len(first_para) > 50 and not any(pattern in first_para[:100] for pattern in ['故事', '你', '记得', '"', '我认为']),
    }
    
    detected = [k for k, v in patterns.items() if v]
    opening_style = detected[0] if detected else "平铺直叙"
    
    return {
        "opening_style": opening_style,
        "first_para_preview": first_para[:100] + "..." if len(first_para) > 100 else first_para,
        "patterns_detected": detected,
    }

def analyze_ending(content):
    """分析结尾方式"""
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
    if not paragraphs:
        return {"error": "无法分析结尾"}
    
    last_para = paragraphs[-1]
    last_sentences = split_sentences(last_para)
    
    # 结尾模式检测
    patterns = {
        "升华主题": any(word in last_para for word in ['人生', '生活', '世界', '未来', '希望', '梦想', '意义']),
        "金句收尾": '"' in last_para or '"' in last_para or '“' in last_para or any(word in last_para for word in ['记住', '记住', '永远']),
        "行动号召": any(word in last_para for word in ['一起', '开始', '行动', '尝试', '改变', '加油']),
        "总结归纳": any(word in last_para for word in ['总之', '综上', '所以', '因此', '总的来说']),
        "开放式": last_para.endswith('？') or '...' in last_para[-10:] or '……' in last_para[-10:],
        "情感共鸣": any(word in last_para for word in ['感动', '温暖', '泪', '笑', '幸福', '爱']),
    }
    
    detected = [k for k, v in patterns.items() if v]
    ending_style = detected[0] if detected else "自然收尾"
    
    return {
        "ending_style": ending_style,
        "last_para_preview": last_para[:100] + "..." if len(last_para) > 100 else last_para,
        "patterns_detected": detected,
    }

def analyze_narrative(content):
    """分析叙事特征"""
    # 人称检测
    first_person = content.count('我') + content.count('我们')
    second_person = content.count('你') + content.count('你们')
    third_person = content.count('他') + content.count('她') + content.count('它') + content.count('他们')
    
    total = first_person + second_person + third_person
    if total == 0:
        perspective = "客观叙述"
    else:
        max_count = max(first_person, second_person, third_person)
        if max_count == first_person:
            perspective = "第一人称"
        elif max_count == second_person:
            perspective = "第二人称"
        else:
            perspective = "第三人称"
    
    # 叙事时间
    past_tense = sum(content.count(w) for w in ['了', '过', '曾经', '以前', '那时', '当年'])
    present_tense = sum(content.count(w) for w in ['现在', '目前', '今天', '如今', '正', '正在'])
    future_tense = sum(content.count(w) for w in ['将', '会', '未来', '明天', '以后', '即将'])
    
    if past_tense > present_tense and past_tense > future_tense:
        tense = "过去时"
    elif present_tense > past_tense and present_tense > future_tense:
        tense = "现在时"
    elif future_tense > past_tense and future_tense > present_tense:
        tense = "将来时"
    else:
        tense = "混合时态"
    
    return {
        "perspective": perspective,
        "tense": tense,
        "person_counts": {
            "first": first_person,
            "second": second_person,
            "third": third_person
        },
    }

def analyze_rhetoric(content):
    """分析修辞手法（深度分析）"""
    sentences = split_sentences(content)
    
    # 排比检测（连续相似结构）
    parallelism_count = 0
    for i in range(len(sentences) - 2):
        s1, s2, s3 = sentences[i], sentences[i+1], sentences[i+2]
        if len(s1) > 10 and len(s2) > 10 and len(s3) > 10:
            # 检测相似开头
            if s1[:3] == s2[:3] == s3[:3]:
                parallelism_count += 1
    
    # 对比检测
    contrast_markers = ['而', '但是', '然而', '却', '相反', '相比之下']
    contrast_count = sum(content.count(m) for m in contrast_markers)
    
    # 设问检测
    rhetorical_questions = len(re.findall(r'[^。！？]*[吗呢吧][？?]', content))
    
    # 比喻检测
    metaphor_markers = ['像', '如同', '仿佛', '宛如', '犹如', '似', '像是']
    metaphor_count = sum(content.count(m) for m in metaphor_markers)
    
    # 反复检测
    words = re.findall(r'[\\u4e00-\\u9fa5]{2,4}', content)
    word_freq = Counter(words)
    repetition_count = sum(1 for count in word_freq.values() if count >= 3)
    
    return {
        "parallelism": parallelism_count,
        "contrast": contrast_count,
        "rhetorical_questions": rhetorical_questions,
        "metaphor": metaphor_count,
        "repetition": repetition_count,
        "rhetoric_level": "丰富" if sum([parallelism_count, contrast_count, rhetorical_questions, metaphor_count]) > 10 else "中等" if sum([parallelism_count, contrast_count, rhetorical_questions, metaphor_count]) > 5 else "简单"
    }

def analyze_emotion(content):
    """分析情感基调（深度分析）"""
    # 积极词汇
    positive_words = ['好', '棒', '优秀', '成功', '幸福', '快乐', '美', '爱', '希望', '梦想', '努力', '坚持', '温暖', '感动', '惊喜']
    positive_count = sum(content.count(w) for w in positive_words)
    
    # 消极词汇
    negative_words = ['坏', '差', '失败', '痛苦', '悲伤', '丑', '恨', '失望', '绝望', '放弃', '困难', '问题', '焦虑', '压力', '担心']
    negative_count = sum(content.count(w) for w in negative_words)
    
    # 中性/理性词汇
    neutral_words = ['分析', '数据', '研究', '表明', '显示', '证明', '说明', '因此', '所以']
    neutral_count = sum(content.count(w) for w in neutral_words)
    
    total_emotion = positive_count + negative_count
    if total_emotion == 0:
        tone = "理性客观"
    else:
        positive_ratio = positive_count / total_emotion
        if positive_ratio > 0.7:
            tone = "积极正面"
        elif positive_ratio < 0.3:
            tone = "严肃沉重"
        elif neutral_count > total_emotion * 0.5:
            tone = "理性客观"
        else:
            tone = "温和中性"
    
    return {
        "tone": tone,
        "positive_count": positive_count,
        "negative_count": negative_count,
        "neutral_count": neutral_count,
        "intensity": "强烈" if total_emotion > 20 else "中等" if total_emotion > 10 else "平缓"
    }

def analyze_argumentation(content):
    """分析论证方式（深度分析）"""
    # 举例论证
    example_markers = ['例如', '比如', '像', '案例', '故事', '有人说', '调查显示']
    example_count = sum(content.count(m) for m in example_markers)
    
    # 数据论证
    data_pattern = re.compile(r'\\d+[.%％]|百分之|增长了|减少了|达到|超过')
    data_count = len(data_pattern.findall(content))
    
    # 引用论证
    quote_markers = ['说过', '曾说', '古人云', '俗话说', '正如']
    quote_count = sum(content.count(m) for m in quote_markers)
    
    # 对比论证
    compare_markers = ['相比之下', '相比之下', '相反', '与...不同', '一方面...另一方面']
    compare_count = sum(content.count(m) for m in compare_markers)
    
    # 因果论证
    causal_markers = ['因为', '所以', '因此', '导致', '造成', '由于', '结果是']
    causal_count = sum(content.count(m) for m in causal_markers)
    
    methods = []
    if example_count > 2:
        methods.append("举例论证")
    if data_count > 2:
        methods.append("数据论证")
    if quote_count > 0:
        methods.append("引用论证")
    if compare_count > 1:
        methods.append("对比论证")
    if causal_count > 3:
        methods.append("因果论证")
    
    return {
        "primary_methods": methods if methods else ["直接论述"],
        "example_usage": example_count,
        "data_usage": data_count,
        "quote_usage": quote_count,
        "argumentation_style": "多元论证" if len(methods) >= 3 else "单一论证" if len(methods) <= 1 else "综合论证"
    }

def analyze_engagement(content):
    """分析读者互动方式（深度分析）"""
    # 直接对话
    direct_address = content.count('你') + content.count('你们')
    
    # 提问互动
    questions = content.count('？') + content.count('?')
    
    # 引导思考
    thinking_markers = ['想一想', '思考一下', '不妨', '试着', '假如', '如果']
    thinking_count = sum(content.count(m) for m in thinking_markers)
    
    # 号召行动
    call_to_action = any(word in content for word in ['关注', '点赞', '转发', '评论', '分享', '点击', '订阅'])
    
    # 情感共鸣词
    empathy_markers = ['我们', '一起', '共同', '每个人', '所有人']
    empathy_count = sum(content.count(m) for m in empathy_markers)
    
    engagement_level = "高" if (direct_address > 20 or questions > 10 or thinking_count > 5) else "中" if (direct_address > 10 or questions > 5) else "低"
    
    return {
        "engagement_level": engagement_level,
        "direct_address": direct_address,
        "questions": questions,
        "thinking_prompts": thinking_count,
        "call_to_action": call_to_action,
        "empathy_usage": empathy_count,
        "interaction_style": "对话式" if direct_address > 20 else "引导式" if thinking_count > 5 else "陈述式"
    }

def analyze_vocabulary_pattern(content):
    """分析词汇模式（深度分析）"""
    # 高频词提取（2-4字词）
    words = re.findall(r'[\\u4e00-\\u9fa5]{2,4}', content)
    word_freq = Counter(words)
    top_words = word_freq.most_common(10)
    
    # 连接词使用
    connectors = ['但是', '然而', '因此', '所以', '而且', '此外', '同时', '首先', '其次', '最后']
    connector_usage = {c: content.count(c) for c in connectors if content.count(c) > 0}
    
    # 专业术语检测（假设：较少见词汇）
    all_words = re.findall(r'[\\u4e00-\\u9fa5]+', content)
    unique_words = set(all_words)
    vocabulary_richness = len(unique_words) / len(all_words) if all_words else 0
    
    return {
        "top_words": [w[0] for w in top_words],
        "connector_usage": connector_usage,
        "vocabulary_richness": round(vocabulary_richness, 3),
        "richness_level": "丰富" if vocabulary_richness > 0.6 else "中等" if vocabulary_richness > 0.4 else "简单"
    }

def split_sentences(text):
    """分割句子"""
    # 中文句子分割
    sentences = re.split(r'[。！？\\n]+', text)
    return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 5]

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "请提供文章内容作为参数"}, ensure_ascii=False))
        sys.exit(1)
    
    # 读取内容（从文件或参数）
    content_arg = sys.argv[1]
    
    # 如果参数是文件路径，读取文件
    try:
        with open(content_arg, 'r', encoding='utf-8') as f:
            content = f.read()
    except:
        # 否则直接作为内容
        content = content_arg
    
    # 获取深度参数
    depth = sys.argv[2] if len(sys.argv) > 2 else 'standard'
    if depth not in ['light', 'standard', 'deep']:
        depth = 'standard'
    
    result = analyze_style(content, depth)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
