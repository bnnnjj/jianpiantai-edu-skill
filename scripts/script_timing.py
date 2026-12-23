#!/usr/bin/env python3
"""统计教培口播文案字数并估算时长（教培专项写作技能，Python 3 标准库）。

用法:
    python script_timing.py script.txt
    python script_timing.py script.txt --cps 4.0
    python script_timing.py script.txt --target 60

规则:
- 只统计汉字数；连续字母或数字串（如 "65%"）整体记 1 个口播单位；标点、空格不计。
- 以 # / 【 / > / - / | / ** 开头的行视为标题或排版行，跳过。
- 时长 = 口播单位 / cps（默认 4.0 字/秒，口播含停顿）。
"""

import argparse
import re
import sys
from pathlib import Path

CJK = re.compile(r"[\u4e00-\u9fff]")
ALNUM = re.compile(r"[A-Za-z0-9][A-Za-z0-9.%]*")
SKIP_PREFIX = ("#", "【", ">", "-", "|", "**")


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


def fmt(sec: float) -> str:
    return f"{sec:.1f}s"


def main() -> int:
    ap = argparse.ArgumentParser(description="教培口播文案字数与时长核对")
    ap.add_argument("file", help="含文案正文的文本文件")
    ap.add_argument("--cps", type=float, default=4.0, help="每秒口播字数，默认 4.0（含停顿）")
    ap.add_argument("--target", type=float, default=None, help="目标时长（秒），用于判定是否超时")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.is_file():
        raise SystemExit(f"找不到文件: {path}")

    total_units = 0
    total_sec = 0.0
    rows = []

    for lineno, line in enumerate(read_text(path).splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith(SKIP_PREFIX):
            continue
        units = spoken_units(stripped)
        if units == 0:
            continue
        sec = units / args.cps
        total_units += units
        total_sec += sec
        rows.append((lineno, units, sec, total_units, total_sec, stripped[:24]))

    if not rows:
        raise SystemExit("没有可统计的口播正文（全部行被跳过或为空）")

    for lineno, units, sec, cum_units, cum_sec, preview in rows:
        print(f"L{lineno:<4} {units:>4}字 {fmt(sec):>7}  累计 {cum_units:>4}字 {fmt(cum_sec):>7}  {preview}")

    print("-" * 60)
    print(f"口播单位总数: {total_units}")
    for cps in (4.0, 4.5, 4.8):
        print(f"按 {cps} 字/秒估算: {fmt(total_units / cps)}")

    if args.target:
        diff = total_sec - args.target
        if diff > 2:
            verdict = f"超时 {diff:.1f}s"
        elif diff < -2:
            verdict = f"偏短 {-diff:.1f}s"
        else:
            verdict = "达标"
        print(f"目标 {fmt(args.target)}（按 {args.cps} 字/秒）: {verdict}")
        if diff > 2:
            print(f"建议删减约 {int(diff * args.cps)} 字，优先删形容词与背景铺垫。")
        elif diff < -2:
            print(f"建议补充约 {int(-diff * args.cps)} 字，优先补具体场景、例子或动作。")

    return 0


if __name__ == "__main__":
    sys.exit(main())