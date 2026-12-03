"""Render short, accessible knowledge checks for every lecture page."""

import html
from typing import List

from .collect import Module


def render_quiz(module: Module, modules: List[Module], stem: str) -> str:
    """Build a three-question check with a stable per-notebook progress key."""
    distractors = [
        item.summary.strip()
        for item in modules
        if item.num != module.num and item.summary.strip()
    ]
    correct_summary = module.summary.strip() or module.zh_title
    choices = [correct_summary[:120]]
    for item in distractors:
        candidate = item[:120]
        if candidate not in choices:
            choices.append(candidate)
        if len(choices) == 4:
            break
    while len(choices) < 4:
        choices.append("只比较训练集分数并据此宣称模型可泛化")

    key = "quiz/%s/%s.html" % (module.slug, stem)
    questions = [
        {
            "prompt": "本模块的核心学习主线是什么？",
            "options": choices,
            "answer": 0,
            "explanation": "回到本模块的目标与内容摘要，确认方法、数据和材料问题之间的对应关系。",
        },
        {
            "prompt": "要估计模型对新材料的泛化能力，哪种评估方式更可靠？",
            "options": [
                "只报告训练集上的最高分数",
                "先在全数据上拟合预处理，再随机划分",
                "把相关配方/骨架/化学体系分组后留出，并只在训练折拟合预处理",
                "反复查看测试集并据此调参",
            ],
            "answer": 2,
            "explanation": "分组划分能减少近邻样本跨集合泄漏；预处理也必须在训练折内拟合。",
        },
        {
            "prompt": "模型提出一个高性能材料候选后，下一步应做什么？",
            "options": [
                "检查适用域与不确定性，再用独立计算或实验验证",
                "直接把预测值当成实验结果",
                "只保留预测最高的一条并忽略物理约束",
                "继续用同一批训练数据证明预测正确",
            ],
            "answer": 0,
            "explanation": "预测是用于排序和决策的证据，不是验证本身；需要评估适用域、不确定性与物理可行性。",
        },
    ]

    blocks = [
        '<section class="quiz-section" aria-labelledby="quiz-title" '
        'data-quiz-key="%s" data-progress-key="%s">'
        '<header class="quiz-head"><p class="sec-kicker">Knowledge Check</p>'
        '<h2 id="quiz-title">课后自测</h2>'
        '<p>完成 3 题并阅读解析；进度会保存在本机，并在登录时同步。</p></header>'
        % (html.escape(key, quote=True), html.escape(key, quote=True))
    ]
    for index, question in enumerate(questions):
        blocks.append(
            '<fieldset class="quiz-question" data-quiz-question="%d">'
            '<legend>%d. %s</legend><div class="quiz-options">'
            % (index, index + 1, html.escape(question["prompt"]))
        )
        for option_index, option in enumerate(question["options"]):
            correct = "true" if option_index == question["answer"] else "false"
            blocks.append(
                '<button type="button" class="quiz-option" data-quiz-option '
                'data-correct="%s">%s</button>'
                % (correct, html.escape(option))
            )
        blocks.append(
            '</div><p class="quiz-explanation" data-quiz-explanation hidden>%s</p></fieldset>'
            % html.escape(question["explanation"])
        )
    blocks.append(
        '<p class="quiz-complete" data-quiz-complete aria-live="polite" hidden>'
        "已完成本讲自测。</p></section>"
    )
    return "\n".join(blocks)
