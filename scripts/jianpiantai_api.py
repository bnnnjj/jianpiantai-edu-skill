#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""剪片台教育口播 · 开源技能调用脚本（Python 3 标准库，零依赖）。

用法：
  python scripts/jianpiantai_api.py quota
  python scripts/jianpiantai_api.py render --title "标题" --script-file script.txt
  python scripts/jianpiantai_api.py status <job_id> --token <poll_token>

环境变量：
  JPT_API_BASE      默认 https://xiansuoleida.top/jpt/api/v1
  JPT_DEVICE_ID     不填会自动生成并保存到 ~/.jianpiantai/config.json
  JPT_CODE          可选，付费/次数码（也可用 --code 传入）
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

DEFAULT_BASE = "https://xiansuoleida.top/jpt/api/v1"
PLATFORMS = ("xiaohongshu", "douyin", "channels")
AUDIO_EXTS = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")
MAX_AUDIO_BYTES = 15 * 1024 * 1024
PLATFORM_LABEL = {"xiaohongshu": "小红书", "douyin": "抖音", "channels": "视频号"}


def _reconfigure_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def config_path() -> str:
    override = os.environ.get("JPT_CONFIG_PATH")
    if override:
        return override
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~")
    return os.path.join(base, ".jianpiantai", "config.json")


def load_config() -> dict:
    p = config_path()
    cfg = {}
    try:
        with open(p, "r", encoding="utf-8-sig") as f:
            cfg = json.load(f)
        if not isinstance(cfg, dict):
            cfg = {}
    except Exception:
        cfg = {}
    return cfg


def save_config(cfg: dict) -> None:
    p = config_path()
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        os.replace(tmp, p)
    except Exception as e:
        print(f"[警告] 无法保存配置 {p}: {e}", file=sys.stderr)


def get_device_id(cfg: dict) -> str:
    env_id = (os.environ.get("JPT_DEVICE_ID") or "").strip()
    if env_id:
        return env_id
    dev = str(cfg.get("device_id") or "").strip()
    if not dev:
        dev = "skill-" + uuid.uuid4().hex
        cfg["device_id"] = dev
        save_config(cfg)
    return dev


def api_base() -> str:
    return (os.environ.get("JPT_API_BASE") or DEFAULT_BASE).rstrip("/")


class ApiError(Exception):
    def __init__(self, status: int, data: dict, raw_text: str = ""):
        self.status = status
        self.data = data or {}
        self.raw_text = raw_text
        msg = self.data.get("error") or raw_text or f"HTTP {status}"
        super().__init__(msg)


def request_json(method: str, path: str, payload: dict | None = None, headers: dict | None = None,
                 timeout: int = 40) -> dict:
    url = api_base() + path
    hdrs = {"Accept": "application/json", "User-Agent": "jianpiantai-edu-skill/1.1"}
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        hdrs["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw) if raw else {}
        except Exception:
            body = {}
        raise ApiError(e.code, body, raw)
    except urllib.error.URLError as e:
        raise ApiError(0, {}, f"连不上剪片台接口（{api_base()}）：{e.reason}")


def read_script(args: argparse.Namespace) -> str:
    if getattr(args, "script_stdin", False):
        return sys.stdin.read()
    if getattr(args, "script_file", None):
        with open(args.script_file, "r", encoding="utf-8-sig") as f:
            return f.read()
    if getattr(args, "script", None):
        return args.script
    raise SystemExit("缺少文案：请使用 --script、--script-file 或 --script-stdin")


def cmd_quota(args: argparse.Namespace) -> int:
    cfg = load_config()
    device = get_device_id(cfg)
    code = (args.code or os.environ.get("JPT_CODE") or cfg.get("code") or "").strip()
    qs = {"device_id": device}
    if code:
        qs["code"] = code
    try:
        q = request_json("GET", "/quota?" + urllib.parse.urlencode(qs), headers={"X-JPT-Device-Id": device})
    except ApiError as e:
        print(f"查询失败：{e}")
        return 1
    if args.json:
        print(json.dumps(q, ensure_ascii=False, indent=2))
        return 0
    print(f"本周免费剩余：{q.get('free_remaining')}/{q.get('free_weekly_limit')} 次（周一 00:00 重置）")
    reset_iso = q.get("reset_at") or ""
    try:
        reset_local = datetime.fromisoformat(reset_iso.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except Exception:
        reset_local = reset_iso
    print(f"重置时间：{reset_local}（本机时区）")
    paid = q.get("paid_code")
    if code and paid:
        print(f"次数码：{paid.get('code')} · 剩余 {paid.get('uses_left')} 次" + ("（已停用）" if paid.get("disabled") else ""))
    elif code and not paid:
        print("次数码：不存在或输入有误")
    if (q.get("free_remaining") or 0) <= 0 and not (paid and paid.get("uses_left", 0) > 0 and not paid.get("disabled")):
        print(f"本周免费次数已用完，可到网站购买次数码继续：{q.get('pay_url')}")
    print(f"付费/次数码入口：{q.get('pay_url')}")
    return 0


def _encode_audio(path: str) -> tuple[str, str]:
    if not os.path.isfile(path):
        raise SystemExit(f"找不到配音文件：{path}")
    size = os.path.getsize(path)
    if size > MAX_AUDIO_BYTES:
        raise SystemExit("配音文件超过 15MB，请压缩成 mp3 后再传")
    ext = os.path.splitext(path)[1].lower()
    if ext and ext not in AUDIO_EXTS:
        raise SystemExit("配音格式不支持，请用 mp3 / wav / m4a / aac / ogg / flac")
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return b64, os.path.basename(path)


def _print_job_detail(j: dict) -> None:
    print("成片状态：" + str(j.get("status") or ""))
    if j.get("status") != "done":
        print("当前阶段：" + str(j.get("phase") or ""))
        return
    print("标题：" + str(j.get("title") or ""))
    print("成片链接：" + str(j.get("video_url") or ""))
    print("分享页：" + str(j.get("share_url") or ""))
    if j.get("duration"):
        print(f"时长：约 {j.get('duration')} 秒")
    print("分平台发布包（JSON，直接整理给用户）：")
    print(json.dumps(j.get("publish") or {}, ensure_ascii=False, indent=2))


def _poll_job(job_id: str, token: str, code: str, device: str, interval: float, timeout: float,
              as_json: bool) -> int:
    deadline = time.time() + timeout
    last_line = ""
    while True:
        qs = {}
        if token:
            qs["token"] = token
        elif code:
            qs["code"] = code
        try:
            j = request_json("GET", f"/jobs/{urllib.parse.quote(job_id)}?" + urllib.parse.urlencode(qs),
                             headers={"X-JPT-Device-Id": device})
        except ApiError as e:
            print(f"查询任务失败：{e}")
            return 1
        status = j.get("status")
        if status == "done":
            if as_json:
                print(json.dumps(j, ensure_ascii=False, indent=2))
            else:
                print("成片已完成。")
                _print_job_detail(j)
            return 0
        if status == "error":
            if as_json:
                print(json.dumps(j, ensure_ascii=False, indent=2))
            else:
                print(f"渲染失败：{j.get('error') or '未知原因'}（本次次数已自动退回，可修改文案后重试）")
            return 1
        line = f"[{int(max(0, min(1, float(j.get('progress') or 0))) * 100):3d}%] {j.get('phase') or status}"
        if line != last_line:
            print(line, flush=True)
            last_line = line
        if time.time() >= deadline:
            if as_json:
                print(json.dumps({"ok": False, "error": "poll_timeout", "job_id": job_id, "token": token}, ensure_ascii=False))
            else:
                print(f"等了 {int(timeout)} 秒还没好，任务仍在云端排队/渲染。可稍后用 status 命令继续查：")
                print(f"python scripts/jianpiantai_api.py status {job_id} --token {token}")
            return 3
        time.sleep(interval)


def cmd_render(args: argparse.Namespace) -> int:
    cfg = load_config()
    device = get_device_id(cfg)
    code = (args.code or os.environ.get("JPT_CODE") or cfg.get("code") or "").strip()
    if args.code:
        cfg["code"] = args.code.strip()
        save_config(cfg)
    script = read_script(args)
    if len(script.strip()) < 20:
        raise SystemExit("文案太短，至少 20 字。")
    platforms = [p.strip().lower() for p in (args.platforms or ",".join(PLATFORMS)).split(",") if p.strip()]
    bad = [p for p in platforms if p not in PLATFORMS]
    if bad:
        raise SystemExit("不支持的平台：" + ", ".join(bad) + "（可选 xiaohongshu,douyin,channels）")
    payload = {
        "title": args.title or "",
        "script": script,
        "style": args.style or "warm-edu",
        "brand": args.brand or "教育口播 · 我的栏目",
        "platforms": platforms or list(PLATFORMS),
        "device_id": device,
    }
    if code:
        payload["code"] = code
    if args.audio:
        payload["audio_base64"], payload["audio_name"] = _encode_audio(args.audio)
    try:
        res = request_json("POST", "/render", payload, headers={"X-JPT-Device-Id": device}, timeout=120)
    except ApiError as e:
        if args.json:
            print(json.dumps({"ok": False, "status": e.status, "error": e.data.get("error") or str(e),
                              "code": e.data.get("code"), "pay_url": e.data.get("pay_url"),
                              "quota": e.data.get("quota")}, ensure_ascii=False, indent=2))
        else:
            print(f"提交失败：{e}")
            if e.data.get("pay_url"):
                print(f"解锁更多次数：{e.data.get('pay_url')}")
            if e.status == 402:
                print("本周免费 3 次已用完（每人每周 3 次，周一 00:00 重置）。")
        return 2 if e.status in (402, 429) else 1
    if args.json and args.no_wait:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    job_id = res.get("id")
    token = res.get("poll_token") or ""
    if not job_id:
        print("接口没有返回任务 id：" + json.dumps(res, ensure_ascii=False))
        return 1
    q = res.get("quota") or {}
    if not args.json:
        mode = "次数码" if res.get("quota_mode") == "code" else "本周免费"
        print(f"已提交任务 {job_id}（扣：{mode}）。")
        if res.get("quota_mode") == "free":
            print(f"本周免费剩余：{q.get('free_remaining')}/{q.get('free_weekly_limit')} 次")
        print(f"查询凭证 token：{token}")
    if args.no_wait:
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if not args.json:
        print("等待渲染机接单并出片（通常 2–5 分钟）…", flush=True)
    return _poll_job(job_id, token, code, device, args.poll_seconds, args.timeout, args.json)


def cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config()
    device = get_device_id(cfg)
    code = (args.code or os.environ.get("JPT_CODE") or cfg.get("code") or "").strip()
    token = args.token or ""
    if not token and not code:
        raise SystemExit("请提供 --token 或 --code 查询任务。")
    qs = {}
    if token:
        qs["token"] = token
    else:
        qs["code"] = code
    try:
        j = request_json("GET", f"/jobs/{urllib.parse.quote(args.job_id)}?" + urllib.parse.urlencode(qs),
                         headers={"X-JPT-Device-Id": device})
    except ApiError as e:
        print(f"查询失败：{e}")
        return 1
    if args.json:
        print(json.dumps(j, ensure_ascii=False, indent=2))
    else:
        _print_job_detail(j)
    return 0 if j.get("status") == "done" else (1 if j.get("status") == "error" else 0)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="剪片台教育口播 · 开源技能调用脚本")
    sub = p.add_subparsers(dest="cmd", required=True)

    pq = sub.add_parser("quota", help="查询本周免费次数与次数码剩余")
    pq.add_argument("--code", default="", help="可选，次数码 JPT-XXXX-XXXX")
    pq.add_argument("--json", action="store_true")
    pq.set_defaults(func=cmd_quota)

    pr = sub.add_parser("render", help="提交教育口播文案并等待成片")
    pr.add_argument("--title", default="", help="片名/标题，可留空自动取第一句")
    g = pr.add_mutually_exclusive_group(required=True)
    g.add_argument("--script", default=None, help="口播文案全文")
    g.add_argument("--script-file", default=None, help="口播文案 txt 文件路径")
    g.add_argument("--script-stdin", action="store_true", help="从标准输入读取文案")
    pr.add_argument("--style", default="warm-edu", help="画面风格：warm-edu/family-teal/red-gold/comic/mono-data")
    pr.add_argument("--brand", default="教育口播 · 我的栏目", help="栏目名，显示在画面角标")
    pr.add_argument("--platforms", default=",".join(PLATFORMS), help="发布平台，逗号分隔：xiaohongshu,douyin,channels")
    pr.add_argument("--audio", default="", help="可选，一条完整配音文件（mp3/wav/m4a…，≤15MB，不拆句）")
    pr.add_argument("--code", default="", help="可选，次数码 JPT-XXXX-XXXX（会用完免费 3 次后才需要）")
    pr.add_argument("--no-wait", action="store_true", help="只提交，不轮询等待完成")
    pr.add_argument("--poll-seconds", type=float, default=3.0, help="轮询间隔秒数，默认 3")
    pr.add_argument("--timeout", type=float, default=900.0, help="最长等待秒数，默认 900")
    pr.add_argument("--json", action="store_true", help="输出原始 JSON，便于程序处理")
    pr.set_defaults(func=cmd_render)

    ps = sub.add_parser("status", help="查询已有任务状态")
    ps.add_argument("job_id")
    ps.add_argument("--token", default="", help="提交时返回的 poll_token")
    ps.add_argument("--code", default="", help="或用次数码查询")
    ps.add_argument("--json", action="store_true")
    ps.set_defaults(func=cmd_status)
    return p


def main() -> int:
    _reconfigure_stdout()
    args = build_parser().parse_args()
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())