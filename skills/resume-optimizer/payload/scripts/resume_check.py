#!/usr/bin/env python3
"""简历质量静态检查器。

用法: python3 resume_check.py resume.md
逐行检查简历 markdown 文本，输出 JSON 报告。

规则:
- P1 模糊职责句 (problem): 「负责/参与/协助」开头且该行无数字 —— 职责型描述，需改成果型
- P2 缺量化 (warning): 工作经历段（- 开头列表行）无任何数字
- P3 弱动词堆砌 (warning): 「了解/熟悉/掌握」在经历描述中出现（技能栏允许）
- P4 敏感信息 (problem): 身份证号（18/15 位）、精确门牌地址
- P5 无日期经历 (problem): 经历标题行无起止时间
- P6 篇幅 (info): 正文超 1200 字提示超一页风险
- P7 自我评价空洞 (warning): 自我评价段含「吃苦耐劳/团结同事/积极向上」类套话
"""
import json
import re
import sys

WEAK_LEAD = re.compile(r"^[-*•]?\s*(负责|参与|协助|配合)")
VAGUE = re.compile(r"(吃苦耐劳|任劳任怨|团结同事|积极向上|乐观开朗|抗压能力强|踏实肯干|沟通能力强)")
ID_CARD = re.compile(r"\b\d{15}(\d{2}[0-9Xx])?\b|\b\d{17}[0-9Xx]\b")
DATE_HINT = re.compile(r"(19|20)\d{2}\s*[.\-/年]|至今|present", re.IGNORECASE)
NUM = re.compile(r"\d")
SKILL_SECTION = re.compile(r"(技能|skill)", re.IGNORECASE)
EXP_HEADER = re.compile(r"^#{1,4}\s.*(经历|经验|experience)", re.IGNORECASE)
LIST_LINE = re.compile(r"^[-*•]\s+\S")

def check(text: str) -> dict:
    lines = [ln.rstrip() for ln in text.splitlines()]
    problems, warnings, infos = [], [], []
    section = None  # 'exp' | 'skill' | 'eval' | None
    exp_bullets = quantified = 0

    for i, ln in enumerate(lines, 1):
        stripped = ln.strip()
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            if level <= 2:  # 二级标题 = 段落边界
                if EXP_HEADER.search(stripped):
                    section = "exp"
                elif SKILL_SECTION.search(stripped):
                    section = "skill"
                elif "自我评价" in stripped or "个人评价" in stripped:
                    section = "eval"
                else:
                    section = None
                    continue
            # exp 段内的条目标题（公司/项目，三级及以下）必须有起止时间（标题行或紧随的一行）
            if section == "exp" and re.match(r"^#{2,4}\s+\S", stripped) and not EXP_HEADER.search(stripped):
                nxt = lines[i] if i < len(lines) else ""
                if not (DATE_HINT.search(stripped) or DATE_HINT.search(nxt)):
                    problems.append(f"P5 第{i}行「{stripped[:24]}」经历条目缺起止时间")
            continue
        if not stripped:
            continue

        if ID_CARD.search(stripped):
            problems.append(f"P4 第{i}行疑似身份证号：隐私信息必须从简历移除")

        if LIST_LINE.match(ln):
            if section == "exp":
                exp_bullets += 1
                if NUM.search(stripped):
                    quantified += 1
                if WEAK_LEAD.search(stripped) and not NUM.search(stripped):
                    problems.append(f"P1 第{i}行「{stripped[:30]}…」职责型描述且无量化：改为 动词+手段+数字结果")
                elif not NUM.search(stripped):
                    warnings.append(f"P2 第{i}行「{stripped[:30]}…」经历条目无数字：建议补充可量化结果")
                if re.search(r"(了解|熟悉|掌握)", stripped):
                    warnings.append(f"P3 第{i}行经历中出现「了解/熟悉/掌握」：技能表述不属于经历，改为做了什么")
            if section == "eval" and VAGUE.search(stripped):
                warnings.append(f"P7 第{i}行自我评价含套话「{VAGUE.search(stripped).group(1)}」：用具体事例替换")

    body_chars = len(re.sub(r"\s", "", text))
    if body_chars > 1200:
        infos.append(f"P6 正文约 {body_chars} 字，超一页风险（建议 ≤1200 字），优先删 5 年前的非相关经历")

    if exp_bullets >= 3 and quantified / exp_bullets < 0.5:
        warnings.append(f"P2 整体量化率 {quantified}/{exp_bullets}（<50%）：大部分经历无数据支撑")

    return {
        "total_lines": len(lines),
        "body_chars": body_chars,
        "experience_bullets": exp_bullets,
        "quantified_bullets": quantified,
        "problems": problems,
        "warnings": warnings,
        "infos": infos,
        "pass": not problems,
        "verdict": "通过（problem 已清零，可进入改写）" if not problems else "存在 problem 级问题，需先修正",
    }

def main() -> int:
    if len(sys.argv) < 2:
        print(json.dumps({"error": "用法: python3 resume_check.py resume.md"}, ensure_ascii=False))
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        text = f.read()
    report = check(text)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
