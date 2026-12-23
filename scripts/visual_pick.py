#!/usr/bin/env python3
"""教培口播选图/背景风格推荐（教培专项写作技能，Python 3 标准库，零依赖）。

用法:
    python visual_pick.py --topic "成都初三数学提分"
    python visual_pick.py --script-file script.txt
    python visual_pick.py --script-file script.txt --json
    python visual_pick.py --list

输出:
- 推荐的剪片台背景风格（--style 参数）
- 推荐理由
- 3:4 封面图生成提示词（无水印、无大段文字）
"""

import argparse
import json
import re
import sys
from pathlib import Path

STYLES = [
    {
        "id": "warm-edu",
        "name": "暖米教育（默认）",
        "desc": "暖米色纸张、书桌、教室窗边，温和可信，适合绝大多数 K12 学科与学习方法内容。",
        "keywords": ["数学", "语文", "英语", "物理", "化学", "复习", "提分", "错题", "学习方法",
                     "作业", "基础", "一轮", "期中", "期末", "中考", "高考", "课堂", "老师", "学科"],
        "cover": "3:4 竖版封面，暖米色纸张质感书桌，打开的书本与错题本、铅笔、热茶，窗边清晨柔光，暖色水彩手绘插画，主体位于画面下半部，上方留白，无文字，无人物正脸，无校徽，无水印，高分辨率",
    },
    {
        "id": "family-teal",
        "name": "青绿家庭",
        "desc": "青绿与米白配色、家庭客厅、亲子共读氛围，适合家庭教育、亲子沟通、低龄习惯养成。",
        "keywords": ["家长", "妈妈", "爸爸", "亲子", "沟通", "青春期", "手机", "拖拉", "习惯",
                     "专注力", "阅读", "陪伴", "情绪", "家庭", "小学低年级", "幼小衔接"],
        "cover": "3:4 竖版封面，青绿色与米白配色的家庭客厅，母子或父子在餐桌旁一起看书交流的温暖场景，柔和自然光，扁平手绘插画，人物不露正脸，主体位于画面下半部，上方留白，无文字，无水印，高分辨率",
    },
    {
        "id": "red-gold",
        "name": "红金升学",
        "desc": "红金与宣纸质感、证书/日历/灯笼元素，适合升学政策、中考高考节点、志愿填报、择校类内容。",
        "keywords": ["政策", "升学", "小升初", "幼升小", "摇号", "划片", "指标到校", "志愿",
                     "填报", "录取", "分数线", "择校", "中考报名", "高考", "艺考", "节点", "公告"],
        "cover": "3:4 竖版封面，红金配色与米白宣纸质感，日历、文件夹、书桌与柔和灯笼光影，庄重喜庆但不夸张，国风扁平插画，主体位于画面下半部，上方留白，无文字，无人物，无水印，高分辨率",
    },
    {
        "id": "comic",
        "name": "卡通描边",
        "desc": "明亮卡通描边、笔记本/闹钟/小图标，适合低龄段、学习习惯、轻松科普、家长自测类内容。",
        "keywords": ["小学生", "一年级", "二年级", "三年级", "四年级", "五年级", "六年级", "幼小衔接",
                     "习惯", "自测", "清单", "趣味", "故事", "卡通", "写作业", "错题本"],
        "cover": "3:4 竖版封面，明亮卡通描边风格，彩色笔记本、闹钟、铅笔与星星小图标，浅米色背景，活泼清爽，主体位于画面下半部，上方留白，无文字，无水印，高分辨率",
    },
    {
        "id": "mono-data",
        "name": "黑白数据",
        "desc": "黑白灰极简排版、图表与纸张，适合志愿数据、分数位次、理性分析、政策对比类内容。",
        "keywords": ["位次", "一分一段", "数据", "对比", "表格", "排名", "统计", "概率", "折算",
                     "赋分", "批次", "志愿梯度", "理性", "分析", "清单表", "选科"],
        "cover": "3:4 竖版封面，黑白灰极简纸张与数据图表元素，打印表格、尺子、铅笔与折线图，干净克制的编辑设计风，主体位于画面下半部，上方留白，无文字，无人物，无水印，高分辨率",
    },
]

DEFAULT_ID = "warm-edu"


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return ""


def pick(text: str) -> dict:
    scores = {s["id"]: 0 for s in STYLES}
    hits = {s["id"]: [] for s in STYLES}
    for s in STYLES:
        for kw in s["keywords"]:
            n = text.count(kw)
            if n:
                scores[s["id"]] += n
                hits[s["id"]].append(kw)
    # 若全是 0，默认 warm-edu；若并列，优先 warm-edu 再按 STYLES 顺序
    best = max(STYLES, key=lambda s: (scores[s["id"]], 1 if s["id"] == DEFAULT_ID else 0, -STYLES.index(s)))
    top_score = scores[best["id"]]
    if top_score == 0:
        reason = "未命中明显主题词，默认使用暖米教育风格（最稳、最通用）。"
    else:
        reason = "命中关键词：" + "、".join(hits[best["id"]][:6]) + f"（共 {top_score} 次），与「{best['name']}」最匹配。"
    return {
        "style": best["id"],
        "style_name": best["name"],
        "reason": reason,
        "cover_prompt": best["cover"],
        "render_arg": f"--style {best['id']}",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="教培口播选图/背景风格推荐")
    ap.add_argument("--topic", default="", help="选题 / 标题")
    ap.add_argument("--script-file", default="", help="口播文案 txt 文件，可选")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--list", action="store_true", help="列出全部背景风格")
    args = ap.parse_args()

    if args.list:
        for s in STYLES:
            print(f"{s['id']:<12} {s['name']}：{s['desc']}")
        return 0

    text = args.topic or ""
    if args.script_file:
        p = Path(args.script_file)
        if p.is_file():
            text += "\n" + read_text(p)
    if not text.strip():
        print("请提供 --topic 或 --script-file；查看全部风格用 --list", file=sys.stderr)
        return 2

    result = pick(text)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"推荐背景风格：{result['style']}（{result['style_name']}）")
        print(f"理由：{result['reason']}")
        print(f"渲染参数：{result['render_arg']}")
        print("封面图提示词（3:4，仅供豆包生图参考，不要在图里生成大段文字）：")
        print(result["cover_prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())