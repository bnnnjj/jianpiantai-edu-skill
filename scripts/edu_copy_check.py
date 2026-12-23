#!/usr/bin/env python3
"""教培文案合规与质量自检（教培专项写作技能，Python 3 标准库）。

用法:
    python edu_copy_check.py script.txt

检查项:
- 广告法绝对化 / 结果承诺词（保过、保分、保录、100% 等）
- 教培身份暗示（命题人、阅卷人、内部指标、官方指定等）
- 焦虑 / 贬低 / 恐吓表达
- 疑似手机号 / 身份证号
- 政策 / 升学内容是否标注来源与官方口径
- 占位符数量（提醒发布前替换）
- 口播字数与时长估算
退出码恒为 0（只做提示，不阻断写作流程）。
"""

import argparse
import re
import sys
from pathlib import Path

CJK = re.compile(r"[\u4e00-\u9fff]")
ALNUM = re.compile(r"[A-Za-z0-9][A-Za-z0-9.%]*")
SKIP_PREFIX = ("#", "【", ">", "-", "|", "**")

# 绝对化 / 结果承诺
PROMISE_PHRASES = [
    "全网第一", "行业第一", "第一品牌", "最好的", "最强", "最低价", "最高级",
    "国家级", "世界级", "顶级", "绝对", "100%", "百分百", "唯一选择", "史上最",
    "全网最", "万能", "永久有效", "零风险", "稳赚", "稳赚不赔", "根治", "包治",
    "保过", "包过", "保分", "保提分", "保证提分", "保证上", "保上名校", "保录",
    "签约保录", "提分保证", "稳上", "包上", "不过退费", "保证录取", "保录取",
]
# 教培身份 / 内部暗示
IDENTITY_PHRASES = [
    "命题人", "阅卷人", "出题老师", "内部指标", "内部名额", "内部消息", "官方指定",
    "教育局合作", "押题王", "押题命中", "原题命中", "必考原题", "认识招生官",
]
# 焦虑 / 贬低 / 恐吓
ANXIETY_PHRASES = [
    "毁一生", "毁掉一生", "阶层滑落", "再不补就完了", "考不上就完了", "淘汰一半",
    "差生", "笨孩子", "没救了", "不学就完了", "这辈子就完了",
]
# 需确认真实性的营销词
REVIEW_PHRASES = ["名师", "最后3个名额", "最后 3 个名额", "仅剩最后", "最后一天", "名额仅剩", "全城家长"]
OPENING_BAD = ["大家好", "今天给大家", "最近很多", "你知道吗", "众所周知", "很多家长问我"]
POLICY_HINTS = ["政策", "小升初", "幼升小", "摇号", "划片", "中考", "高考", "志愿", "录取", "升学率", "指标到校", "选科", "艺考"]
AUTHORITY_HINTS = ["官方", "教育局", "考试院", "教育厅", "以.*为准", "来源"]
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
ID_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
PLACEHOLDER_RE = re.compile(r"【(?:替换为|待核实|城市|年份|XX|某某)[^】]*】")


def spoken_units(text: str) -> int:
    cjk = len(CJK.findall(text))
    alnum = len(ALNUM.findall(CJK.sub(" ", text)))
    return cjk + alnum


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"无法识别文件编码: {path}")


def main() -> int:
    ap = argparse.ArgumentParser(description="教培文案合规与质量自检")
    ap.add_argument("file", help="含文案正文的文本文件")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.is_file():
        raise SystemExit(f"找不到文件: {path}")

    text = read_text(path)
    body_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(SKIP_PREFIX):
            continue
        body_lines.append(stripped)
    body = "\n".join(body_lines)
    units = spoken_units(body)
    warnings = []

    for phrase in PROMISE_PHRASES:
        if phrase in body:
            warnings.append(f"疑似绝对化 / 结果承诺：「{phrase}」——请改成可验证的具体表述（见 compliance-playbook.md 替换表）")

    for phrase in IDENTITY_PHRASES:
        if phrase in body:
            warnings.append(f"疑似身份 / 内部暗示：「{phrase}」——不得冒充官方、命题人或承诺内部渠道")

    for phrase in ANXIETY_PHRASES:
        if phrase in body:
            warnings.append(f"疑似焦虑 / 贬低表达：「{phrase}」——改为描述具体问题 + 可执行动作")

    for phrase in REVIEW_PHRASES:
        if phrase in body:
            warnings.append(f"请核实营销词「{phrase}」是否真实、可证明；虚假稀缺 / 无法证明的师资头衔不要用")

    first_line = body_lines[0] if body_lines else ""
    head = first_line[:30]
    for phrase in OPENING_BAD:
        if phrase in head:
            warnings.append(f"开头出现「{phrase}」——建议直接写具体年级 / 家长身份 + 冲突或利益")

    phones = PHONE_RE.findall(body)
    if phones:
        warnings.append(f"检测到疑似手机号 {len(phones)} 处——交付前请脱敏")
    ids = ID_RE.findall(body)
    if ids:
        warnings.append(f"检测到疑似身份证号 {len(ids)} 处——交付前请脱敏")

    placeholders = PLACEHOLDER_RE.findall(body)
    if placeholders:
        warnings.append(f"还有 {len(placeholders)} 处占位符待替换或核实：{', '.join(placeholders[:5])}")

    if any(k in body for k in POLICY_HINTS) and not any(re.search(k, body) for k in AUTHORITY_HINTS):
        warnings.append("内容涉及政策 / 升学 / 录取：请标注官方来源、年份，并写明「以官方最新文件为准」")

    print(f"文件: {path}")
    print(f"口播单位: {units}")
    print(f"按 4.0 字/秒: {units / 4.0:.1f}s | 按 4.5 字/秒: {units / 4.5:.1f}s | 按 4.8 字/秒: {units / 4.8:.1f}s")
    if units < 60:
        warnings.append("正文偏短（不足 60 个口播单位），确认是否符合预期时长")
    if units > 800:
        warnings.append("正文偏长（超过 800 个口播单位），建议拆条或压缩")

    if warnings:
        print("\n需复核:")
        for w in warnings:
            print(f"- {w}")
    else:
        print("\n自动检查通过：未发现明显绝对化 / 结果承诺、身份暗示、焦虑表达、未脱敏号码或待核实占位符。")
    print("\n提醒：自动检查只是第一道筛；政策、数据、案例授权、活动价格与平台规则仍需人工确认。")
    return 0


if __name__ == "__main__":
    sys.exit(main())