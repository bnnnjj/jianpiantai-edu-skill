#!/usr/bin/env python3
"""通用文案合规与质量自检（Python 3 标准库）。

用法:
    python copy_check.py script.txt

检查项:
- 绝对化 / 承诺类词句（需人工复核）
- 开头禁忌（大家好 / 今天给大家 / 你知道吗 等）
- 可疑手机号 / 身份证号（交付前需脱敏）
- 占位符数量（提醒用户替换真实数据）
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

BAD_PHRASES = [
    "全网第一", "行业第一", "第一品牌", "最好的", "最强", "最低价", "最高级",
    "国家级", "世界级", "顶级", "绝对", "100%", "百分百", "保过", "包过",
    "稳赚", "稳赚不赔", "零风险", "根治", "包治", "万能", "永久有效",
    "永不反弹", "史上最", "全网最", "唯一选择", "保证", "必定", "肯定有效",
]
OPENING_BAD = ["大家好", "今天给大家", "最近很多", "你知道吗", "众所周知"]
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
ID_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
PLACEHOLDER_RE = re.compile(r"【替换为[^】]*】|【待核实[^】]*】")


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
    ap = argparse.ArgumentParser(description="通用文案合规与质量自检")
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

    for phrase in BAD_PHRASES:
        if phrase in body:
            warnings.append(f"疑似绝对化 / 承诺用语：「{phrase}」——请改成可验证的具体表述")

    first_line = body_lines[0] if body_lines else ""
    head = first_line[:30]
    for phrase in OPENING_BAD:
        if phrase in head:
            warnings.append(f"开头出现「{phrase}」——建议直接写具体人群 + 冲突 / 利益")

    phones = PHONE_RE.findall(body)
    if phones:
        warnings.append(f"检测到疑似手机号 {len(phones)} 处——交付前请脱敏")
    ids = ID_RE.findall(body)
    if ids:
        warnings.append(f"检测到疑似身份证号 {len(ids)} 处——交付前请脱敏")

    placeholders = PLACEHOLDER_RE.findall(body)
    if placeholders:
        warnings.append(f"还有 {len(placeholders)} 处占位符待替换为真实数据")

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
        print("\n自动检查通过：未发现明显绝对化用语、开头禁忌或未脱敏号码。")
    print("\n提醒：自动检查只是第一道筛，事实、数据、平台规则仍需人工确认。")
    return 0


if __name__ == "__main__":
    sys.exit(main())