# 剪片台教育口播 API（v1）

基地址：`https://xiansuoleida.top/jpt/api/v1`

无需私密 API Key；免费额度按**匿名设备 ID** 计，每人每周 3 次（周一 00:00 重置）。付费/次数码通过 `code` 字段传入，不占免费次数。

## 1. 查询本周免费额度

`GET /quota?device_id=<设备ID>&code=<可选次数码>`

响应示例：

```json
{
  "ok": true,
  "vertical": "education",
  "week_key": "2026-12-21",
  "reset_at": "2026-12-27T16:00:00.000Z",
  "free_weekly_limit": 3,
  "free_used": 1,
  "free_remaining": 2,
  "paid_code": null,
  "pay_url": "https://xiansuoleida.top/jpt/pay/",
  "skill_url": "https://github.com/bnnnjj/jianpiantai-edu-skill"
}
```

## 2. 提交渲染任务

`POST /render`

请求头：`Content-Type: application/json`，可带 `X-JPT-Device-Id: <设备ID>`。

请求体字段：

| 字段 | 必填 | 说明 |
|---|---|---|
| `script` | 是 | 口播文案，20–5000 字 |
| `title` | 否 | 片名/标题，留空自动取第一句 |
| `style` | 否 | `warm-edu`（默认）/ `family-teal` / `red-gold` / `comic` / `mono-data` |
| `brand` | 否 | 栏目名，默认「教育口播 · 我的栏目」 |
| `platforms` | 否 | 数组：`xiaohongshu` / `douyin` / `channels`，默认全选 |
| `device_id` | 免费必填 | 设备标识，8–80 位字母数字/下划线/短横线（脚本自动生成） |
| `code` | 否 | 次数码 `JPT-XXXX-XXXX`，填了优先扣次数码 |
| `audio_base64` | 否 | 一条完整配音的 base64（≤15MB），**不要分段拼接、不要加 BGM** |
| `audio_name` | 否 | 配音文件名（带后缀，如 `voice.mp3`） |

成功响应（HTTP 200）：

```json
{
  "ok": true,
  "id": "a1b2c3d4e5f6",
  "poll_token": "随机查询凭证",
  "code": null,
  "status": "queued",
  "queue_position": 1,
  "quota_mode": "free",
  "quota": { "free_remaining": 2, "free_weekly_limit": 3 }
}
```

免费次数用完（HTTP 402）：

```json
{
  "ok": false,
  "code": "free_quota_exhausted",
  "error": "本周免费次数已用完（每人每周 3 次），下周一 00:00 自动重置；也可以到网站购买次数码继续用。",
  "pay_url": "https://xiansuoleida.top/jpt/pay/",
  "reset_at": "2026-12-27T16:00:00.000Z",
  "quota": { "free_remaining": 0 }
}
```

## 3. 查询任务 / 拿成片

`GET /jobs/{job_id}?token=<poll_token>`（或者 `?code=<次数码>`）

进行中响应含 `status`（`queued` / `claimed` / `rendering` / `uploading`）、`progress`（0–1）、`phase`。

完成响应关键字段：

```json
{
  "ok": true,
  "id": "a1b2c3d4e5f6",
  "status": "done",
  "title": "初三数学提分，先抓这三件事",
  "duration": 46.2,
  "video_url": "https://xiansuoleida.top/jpt/media/a1b2c3d4e5f6.mp4",
  "share_url": "https://xiansuoleida.top/jpt/v/<share_token>",
  "publish": {
    "version": 1,
    "hook": "...",
    "topic": "...",
    "points": ["...", "..."],
    "platforms": [
      {
        "id": "xiaohongshu",
        "label": "小红书",
        "titles": ["...", "..."],
        "title": "...",
        "body": "...",
        "tags": ["#..."],
        "copy_body": "正文 + 话题",
        "copy_all": "标题 + 正文 + 话题",
        "cover_text": "...",
        "pinned_comment": "...",
        "checklist": ["..."],
        "note": "...",
        "spec": { "video": "1920×1080 · 30fps · MP4", "auto_publish": false }
      }
    ]
  }
}
```

渲染失败时 `status` 为 `error`，本次扣掉的免费次数/次数码会自动退回。

## 4. curl 示例

```bash
curl -s "https://xiansuoleida.top/jpt/api/v1/quota?device_id=skill-demo-0001"

curl -s -X POST "https://xiansuoleida.top/jpt/api/v1/render" \
  -H "Content-Type: application/json" \
  -H "X-JPT-Device-Id: skill-demo-0001" \
  -d '{"title":"初三数学提分，先抓这三件事","script":"……至少 20 字的口播文案……","device_id":"skill-demo-0001"}'

curl -s "https://xiansuoleida.top/jpt/api/v1/jobs/<job_id>?token=<poll_token>"
```

网页端入口：`https://xiansuoleida.top/jpt/`；次数包/兑换页：`https://xiansuoleida.top/jpt/pay/`。