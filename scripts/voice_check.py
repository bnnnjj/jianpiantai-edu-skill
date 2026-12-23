#!/usr/bin/env python3
"""教培口播配音文件自检（教培专项写作技能，Python 3 标准库，零依赖）。

用法:
    python voice_check.py voice.mp3
    python voice_check.py voice.mp3 --script-file script.txt

检查:
- 是否为单条完整配音文件（扩展名 mp3/wav/m4a/aac/ogg/flac）
- 文件大小是否 ≤ 15MB（剪片台上传上限）
- 若本机有 ffprobe，检查时长并与文案估算时长对比
- 提醒：必须整条一次生成，禁止分段拼接；不要加 BGM
退出码恒为 0（只做提示，不阻断流程）。
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")
MAX_BYTES = 15 * 1024 * 1024
CJK = re.compile(r"[\u4e00-\u9fff]")
ALNUM = re.compile(r"[A-Za-z0-9][A-Za-z0-9.%]*")
SKIP_PREFIX = ("#", "【", ">", "-", "|", "**")


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return ""


def spoken_units(text: str) -> int:
    cjk = len(CJK.findall(text))
    alnum = len(ALNUM.findall(CJK.sub(" ", text)))
    return cjk + alnum


def script_units(path: Path) -> int:
    total = 0
    for line in read_text(path).splitlines():
        s = line.strip()
        if not s or s.startswith(SKIP_PREFIX):
            continue
        total += spoken_units(s)
    return total


def probe_duration(path: Path):
    ff = shutil.which("ffprobe")
    if not ff:
        return None
    try:
        out = subprocess.run(
            [ff, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
            capture_output=True, text=True, timeout=15,
        )
        if out.returncode != 0:
            return None
        data = json.loads(out.stdout or "{}")
        return float((data.get("format") or {}).get("duration") or 0) or None
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="教培口播配音文件自检")
    ap.add_argument("audio", help="单条完整配音文件")
    ap.add_argument("--script-file", default="", help="可选，对应口播文案，用于对比时长")
    args = ap.parse_args()

    p = Path(args.audio)
    if not p.is_file():
        print(f"[错误] 找不到配音文件：{p}")
        return 1

    size = p.stat().st_size
    ext = p.suffix.lower()
    warnings = []
    if ext not in AUDIO_EXTS:
        warnings.append(f"扩展名 {ext or '无'} 不在支持列表：{', '.join(AUDIO_EXTS)}")
    if size > MAX_BYTES:
        warnings.append(f"文件 {size / 1024 / 1024:.1f}MB 超过 15MB 上限，请压缩后再上传")
    if size < 1024:
        warnings.append("文件太小（<1KB），可能不是有效配音")

    dur = probe_duration(p)
    print(f"文件: {p}")
    print(f"格式: {ext or '未知'} | 大小: {size / 1024 / 1024:.2f} MB")
    if dur:
        print(f"配音时长: {dur:.1f}s")
    else:
        print("配音时长: 未检测到 ffprobe，跳过时长解析（不影响上传，上传前请自己听一遍完整性）")

    if args.script_file:
        sp = Path(args.script_file)
        if sp.is_file():
            units = script_units(sp)
            est = units / 4.0 if units else 0
            print(f"文案口播单位: {units}（按 4.0 字/秒约 {est:.1f}s）")
            if dur and est:
                ratio = dur / est
                if ratio < 0.6:
                    warnings.append(f"配音时长 {dur:.1f}s 明显短于文案估算 {est:.1f}s，可能有漏读/截断")
                elif ratio > 1.45:
                    warnings.append(f"配音时长 {dur:.1f}s 明显长于文案估算 {est:.1f}s，语速过慢或尾部有空白")
                else:
                    print("时长对比: 正常")
        else:
            warnings.append(f"找不到文案文件：{sp}")

    if warnings:
        print("\n需复核:")
        for w in warnings:
            print(f"- {w}")
    else:
        print("\n自动检查通过：单文件、格式与大小正常。")
    print("\n提醒：配音必须整条一次生成，禁止分段拼接；不要加背景音乐 BGM；上传前完整听一遍。")
    return 0


if __name__ == "__main__":
    sys.exit(main())